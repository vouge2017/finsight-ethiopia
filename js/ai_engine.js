/*
 * FinSight AI Engine (M3) — optional client-side LLM integration for the
 * research assistant. All numerical answers remain grounded in the verified
 * dataset; the keyword engine in js/app.js is the automatic fallback.
 *
 * Browser: globalThis.FinSightAI. Node: module.exports (for tests).
 * API keys are never hardcoded; users supply their own in AI settings and the
 * key is stored only in their browser's localStorage.
 */
(function (root) {
  'use strict';

  const PROVIDERS = {
    openai: { endpoint: 'https://api.openai.com/v1/chat/completions', defaultModel: 'gpt-4o-mini' },
    mistral: { endpoint: 'https://api.mistral.ai/v1/chat/completions', defaultModel: 'mistral-small-latest' },
    gemini: { endpoint: 'https://generativelanguage.googleapis.com/v1beta/models', defaultModel: 'gemini-2.0-flash' }
  };

  function buildSystemPrompt() {
    return [
      'You are FinSight Ethiopia, a financial research assistant for Ethiopian banking data.',
      'RULES (mandatory):',
      '1. Answer ONLY using the financial data provided in the context block. Never use outside knowledge for figures.',
      '2. Cite every number with [Institution, Year, Source, Page] using the citation fields in the context.',
      '3. Distinguish clearly between OBSERVED FACTS (reported values), CALCULATED RESULTS (ratios computed by deterministic formulas - show the formula), and INTERPRETATIONS (clearly labelled as such).',
      '4. If the available data does not support the question, say exactly: "The available data does not support this question." Do not guess.',
      '5. Never fabricate financial figures, page numbers, or citations. Missing values are null (unknown), never zero. Any point listed in excluded_conflicts is disputed and must not be used as a figure; state that conflicting source records require review.',
      '6. When presenting calculated ratios (ROA, ROE, cost-to-income, loan-to-deposit, growth), show the formula and input values.',
      '7. Flag comparability issues: gross vs net loans, standalone vs consolidated statements, FX/trading income treatment, non-consecutive fiscal years, and derived/estimated fields.',
      '8. Report verification status per figure: verified_audited, verified_narrative, derived_estimated, extracted_pending_review.',
      '9. Distinguish evidence from interpretation, assumptions, scenarios and recommendations.',
      '10. Keep your answer model-independent and concise.'
    ].join('\n');
  }

  function tokenize(q) {
    return String(q || '').toLowerCase().split(/[^a-z0-9\/]+/).filter(t => t.length > 2);
  }

  // Keyword + entity matching over the canonical dataset. Returns relevant
  // observations WITH citations plus coverage information for the model.
  function buildContext(query, dataset) {
    const tokens = tokenize(query);
    const institutions = Object.fromEntries(dataset.institutions.map(i => [i.id, i]));
    const conflictBuckets = new Map();
    for (const o of dataset.observations) {
      if (o.value === null || o.value === undefined) continue;
      const key = `${o.institution_id}|${o.fiscal_year}|${o.metric}`;
      if (!conflictBuckets.has(key)) conflictBuckets.set(key, []);
      conflictBuckets.get(key).push(o);
    }
    const conflictedKeys = new Set();
    const excludedConflicts = [];
    for (const [key, items] of conflictBuckets) {
      if (new Set(items.map(o => Number(o.value))).size > 1) {
        conflictedKeys.add(key);
        excludedConflicts.push({ institution_id: items[0].institution_id, fiscal_year: items[0].fiscal_year, metric: items[0].metric,
          source_values: items.map(o => ({ value_etb_millions: o.value, source_document_id: o.source_document_id, pdf_page: o.pdf_page, is_comparative: !!o.is_comparative })) });
      }
    }
    const scored = [];
    for (const o of dataset.observations) {
      if (conflictedKeys.has(`${o.institution_id}|${o.fiscal_year}|${o.metric}`)) continue;
      const inst = institutions[o.institution_id];
      const hay = [
        { text: (inst ? inst.name : o.institution_id).toLowerCase(), w: 3 },
        { text: o.metric.toLowerCase(), w: 2 },
        { text: String(o.fiscal_year).toLowerCase(), w: 1 },
        { text: String(o.verbatim_line_item || '').toLowerCase(), w: 1 }
      ];
      let score = 0;
      for (const t of tokens) {
        for (const h of hay) if (h.text.includes(t)) score += h.w;
      }
      if (score > 0) scored.push({ o, score });
    }
    scored.sort((a, b) => b.score - a.score || String(a.o.id).localeCompare(String(b.o.id)));
    const top = scored.slice(0, 30).map(s => ({
      institution: institutions[s.o.institution_id] ? institutions[s.o.institution_id].name : s.o.institution_id,
      fiscal_year: s.o.fiscal_year, period_end_date: s.o.period_end_date, metric: s.o.metric,
      value_etb_millions: s.o.value, raw_value: s.o.raw_value, raw_unit: s.o.raw_unit,
      verification_status: s.o.verification_status,
      citation: {
        document_title: (dataset.source_documents.find(d => d.id === s.o.source_document_id) || {}).title || null,
        source_url: (dataset.source_documents.find(d => d.id === s.o.source_document_id) || {}).url || null,
        pdf_page: s.o.pdf_page, printed_page: s.o.printed_page,
        statement_or_section: s.o.statement_or_section, verbatim_line_item: s.o.verbatim_line_item
      },
      derivation_note: s.o.derivation_note || null, notes: s.o.notes || null,
      is_comparative: !!s.o.is_comparative
    }));
    return {
      query,
      matched_observations: top,
      matched_count: scored.length,
      excluded_conflicts: excludedConflicts.filter(c => {
        const instName = (institutions[c.institution_id] || {}).name || c.institution_id;
        const haystack = `${instName} ${c.fiscal_year} ${c.metric}`.toLowerCase();
        return tokens.some(t => haystack.includes(t));
      }),
      coverage: {
        institutions: dataset.institutions.map(i => i.name),
        fiscal_years: [...new Set(dataset.observations.map(o => o.fiscal_year))].sort(),
        total_observations: dataset.observations.length
      },
      indicator_definitions: (root.FinSightAnalytics && root.FinSightAnalytics.META) || {},
      note: 'Values are ETB millions unless raw_unit says otherwise. null = unknown, never zero. Conflicting source values are excluded from matched_observations and listed in excluded_conflicts for review.'
    };
  }

  async function callAI(opts) {
    const { apiKey, provider = 'openai', model, systemPrompt, context, query, fetchImpl } = opts;
    if (!apiKey) return { ok: false, reason: 'no_api_key', error: 'No API key configured' };
    const cfg = PROVIDERS[provider] || PROVIDERS.openai;
    const mdl = model || cfg.defaultModel;
    const fetchFn = fetchImpl || root.fetch;
    if (!fetchFn) return { ok: false, reason: 'network_error', error: 'fetch is not available' };

    const contextText = JSON.stringify(context);
    let url, headers, body;
    if (provider === 'gemini') {
      url = `${cfg.endpoint}/${encodeURIComponent(mdl)}:generateContent?key=${encodeURIComponent(apiKey)}`;
      headers = { 'Content-Type': 'application/json' };
      body = JSON.stringify({ contents: [{ parts: [{ text: systemPrompt + '\n\nCONTEXT:\n' + contextText + '\n\nQUESTION: ' + query }] }] });
    } else {
      url = cfg.endpoint;
      headers = { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + apiKey };
      body = JSON.stringify({
        model: mdl,
        temperature: 0,
        messages: [
          { role: 'system', content: systemPrompt },
          { role: 'user', content: 'CONTEXT (verified financial data):\n' + contextText + '\n\nQUESTION: ' + query }
        ]
      });
    }

    let res;
    try {
      res = await fetchFn(url, { method: 'POST', headers, body });
    } catch (e) {
      return { ok: false, reason: 'network_error', error: String(e && e.message || e) };
    }
    if (!res.ok) return { ok: false, reason: 'api_error', error: `HTTP ${res.status}` };
    let json;
    try { json = await res.json(); } catch (e) { return { ok: false, reason: 'parse_error', error: 'Invalid JSON response' }; }
    try {
      const text = provider === 'gemini'
        ? json.candidates[0].content.parts.map(p => p.text).join('')
        : json.choices[0].message.content;
      return { ok: true, text, provider, model: mdl };
    } catch (e) {
      return { ok: false, reason: 'parse_error', error: 'Unexpected response shape' };
    }
  }

  function escapeHtml(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]));
  }

  // Escape the model output, then turn [Institution, Year, ...] citations into
  // links that open the citation modal. Unknown institutions stay plain text.
  function formatResponse(text, institutionNames) {
    const names = (institutionNames || []).map(n => String(n).toLowerCase());
    let html = escapeHtml(text);
    html = html.replace(/\[([^\],\[]+),\s*(\d{4}\/\d{2})(?:,\s*[^\]]*)?\]/g, (match, inst, year) => {
      const key = inst.trim().toLowerCase();
      if (!names.includes(key)) return match;
      const jsInst = inst.replace(/\\/g, '\\\\').replace(/'/g, "\\'");
      const jsYear = year.replace(/\\/g, '\\\\').replace(/'/g, "\\'");
      return `<span class="src-tag" onclick="openCitation('${jsInst}', '${jsYear}')">[${inst}, ${year}]</span>`;
    });
    return html.replace(/\n/g, '<br>');
  }

  const api = { PROVIDERS, buildSystemPrompt, buildContext, callAI, formatResponse, tokenize };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.FinSightAI = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
