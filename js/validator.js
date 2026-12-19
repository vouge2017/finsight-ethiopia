/*
 * FinSight Validator — automated trust & accounting checks (M2 + M3 enhancements).
 * Works in the browser (globalThis.FinSightValidator) and in Node
 * (module.exports + CLI: node js/validator.js data/verified_dataset.json).
 *
 * M3 additions:
 *  - unit-scale checks for raw_unit "Birr" and "Birr'000"
 *  - growth-rate sanity check (>200% YoY flagged unless a restatement is noted)
 *  - coverage completeness report per institution-year
 *  - cross-year consistency: same institution/year/metric with differing values
 *    across source documents (potential restatement)
 *  - duplicate detection: same institution/year reported by >1 source document
 */
(function (root) {
  'use strict';

  const STATUSES = ['verified_audited', 'verified_narrative', 'derived_estimated', 'extracted_pending_review', 'synthetic_demo'];
  const MONETARY_METRICS = ['assets', 'liabilities', 'equity', 'deposits', 'loans', 'net_loans', 'gross_loans',
    'nii', 'nonii', 'opex', 'net_profit', 'total_operating_income', 'fee_commission_income', 'fx_trading_income', 'other_income'];
  const STANDARD_METRICS = ['assets', 'liabilities', 'equity', 'deposits', 'net_loans', 'nii', 'opex', 'net_profit'];
  const GROWTH_METRICS = ['assets', 'deposits', 'net_loans', 'net_profit', 'nii'];

  function isNull(v) { return v === null || v === undefined || v === ''; }
  function num(v) { return isNull(v) ? null : Number(v); }

  function yearStart(year) {
    const m = String(year || '').match(/(\d{4})/);
    return m ? parseInt(m[1], 10) : null;
  }

  function validateObservation(o) {
    const errors = [];
    const warnings = [];
    const where = `${o.institution_id}/${o.fiscal_year}/${o.metric}`;

    if (!STATUSES.includes(o.verification_status)) {
      errors.push(`${where}: invalid verification_status "${o.verification_status}"`);
    }
    if (o.verification_status === 'derived_estimated' && !o.derivation_note) {
      errors.push(`${where}: derived_estimated requires derivation_note`);
    }
    if (o.verification_status === 'verified_audited' || o.verification_status === 'verified_narrative') {
      if (isNull(o.source_document_id) || isNull(o.pdf_page) || isNull(o.printed_page) || isNull(o.statement_or_section) || isNull(o.verbatim_line_item)) {
        errors.push(`${where}: verified_* record missing citation fields (document_id/pdf_page/printed_page/section/verbatim_line_item)`);
      }
    }
    if (!isNull(o.value) && isNull(o.raw_value)) {
      warnings.push(`${where}: value present but raw_value missing`);
    }
    // Unit-scale sanity: raw -> normalized ETB millions
    if (MONETARY_METRICS.includes(o.metric) && !isNull(o.value) && !isNull(o.raw_value)) {
      let expected = null;
      if (o.raw_unit === "Birr'000") expected = Number(o.raw_value) / 1000;
      else if (o.raw_unit === 'Birr') expected = Number(o.raw_value) / 1000000;
      else if (o.raw_unit === 'ETB millions') expected = Number(o.raw_value);
      if (expected !== null && Math.abs(expected - Number(o.value)) > 0.01) {
        errors.push(`${where}: unit-scale mismatch raw ${o.raw_value} ${o.raw_unit} -> expected ${expected} ETB M, got ${o.value}`);
      } else if (expected === null) {
        warnings.push(`${where}: unrecognised raw_unit "${o.raw_unit}"`);
      }
    }
    if (isNull(o.value) && o.verification_status === 'verified_audited') {
      warnings.push(`${where}: verified_audited observation has null value`);
    }
    return { errors, warnings };
  }

  // Group observations into institution-year metric maps, preferring own-report
  // (non-comparative) values and falling back to comparative columns when the
  // own report does not carry the metric.
  function groupObservations(observations) {
    const groups = {};
    for (const o of observations) {
      const k = `${o.institution_id}|${o.fiscal_year}`;
      if (!groups[k]) groups[k] = { values: {}, docs: new Set(), notes: [] };
      const g = groups[k];
      g.docs.add(o.source_document_id);
      if (o.notes) g.notes.push(o.notes);
      const existing = g.values[o.metric];
      if (!existing || (existing.is_comparative && !o.is_comparative)) {
        g.values[o.metric] = { value: o.value, is_comparative: !!o.is_comparative, doc: o.source_document_id };
      }
    }
    return groups;
  }

  function validateDataset(dataset) {
    const errors = [];
    const warnings = [];
    const coverage = [];
    const checks = { observations: 0, balance_sheet: 0, profit_vs_income: 0, unit_scale: 0, growth_checks: 0, restatement_flags: 0, duplicate_flags: 0 };

    if (!dataset || !Array.isArray(dataset.institutions) || !Array.isArray(dataset.source_documents) || !Array.isArray(dataset.observations)) {
      return { ok: false, errors: ['dataset must contain institutions, source_documents and observations arrays'], warnings, coverage, checks };
    }

    const docIds = new Set(dataset.source_documents.map(d => d.id));
    const instIds = new Set(dataset.institutions.map(i => i.id));

    for (const o of dataset.observations) {
      checks.observations++;
      const r = validateObservation(o);
      errors.push(...r.errors);
      warnings.push(...r.warnings);
      if (!docIds.has(o.source_document_id)) errors.push(`${o.id}: unknown source_document_id ${o.source_document_id}`);
      if (!instIds.has(o.institution_id)) errors.push(`${o.id}: unknown institution_id ${o.institution_id}`);
      if ((o.raw_unit === "Birr'000" || o.raw_unit === 'Birr') && !isNull(o.raw_value) && !isNull(o.value)) checks.unit_scale++;
    }

    const groups = groupObservations(dataset.observations);

    for (const [k, g] of Object.entries(groups)) {
      const [inst, fy] = k.split('|');
      const V = m => { const e = g.values[m]; return e ? num(e.value) : null; };

      // Coverage completeness report (missing standard indicators -> null)
      const missing = STANDARD_METRICS.filter(m => V(m) === null);
      coverage.push({ institution: inst, fiscal_year: fy, missing_indicators: missing });

      // Accounting identities (null-safe)
      const A = V('assets'), L = V('liabilities'), E = V('equity');
      if (A !== null && L !== null && E !== null) {
        checks.balance_sheet++;
        const diff = Math.abs(A - L - E);
        if (diff > Math.max(1, A * 0.001)) {
          errors.push(`${inst}/${fy}: balance sheet identity fails |Assets - (Liabilities + Equity)| = ${diff.toFixed(3)} ETB M`);
        } else if (diff > 0.01) {
          warnings.push(`${inst}/${fy}: balance sheet identity rounding diff ${diff.toFixed(3)} ETB M (within tolerance)`);
        }
      } else if (A !== null && E !== null && E >= A) {
        errors.push(`${inst}/${fy}: equity (${E}) >= assets (${A})`);
      }
      const P = V('net_profit'), TOI = V('total_operating_income');
      if (P !== null && TOI !== null) {
        checks.profit_vs_income++;
        if (P > TOI) {
          warnings.push(`${inst}/${fy}: net profit (${P}) > total operating income (${TOI}); verify extraordinary items`);
        }
      }
      const gross = V('gross_loans'), net = V('net_loans');
      if (gross !== null && net !== null && gross < net) {
        errors.push(`${inst}/${fy}: gross_loans (${gross}) < net_loans (${net})`);
      }

      // Duplicate detection: same institution/year reported by >1 source document
      if (g.docs.size > 1) {
        checks.duplicate_flags++;
        warnings.push(`${inst}/${fy}: reported by ${g.docs.size} source documents (${[...g.docs].join(', ')}); review for duplicates/restatements`);
      }
    }

    // Cross-year consistency: differing values for same institution/year/metric across documents
    const byKey = {};
    for (const o of dataset.observations) {
      const k = `${o.institution_id}|${o.fiscal_year}|${o.metric}`;
      (byKey[k] = byKey[k] || []).push(o);
    }
    for (const [k, list] of Object.entries(byKey)) {
      const docs = new Set(list.map(o => o.source_document_id));
      const vals = new Set(list.map(o => o.value));
      if (docs.size > 1 && vals.size > 1) {
        checks.restatement_flags++;
        warnings.push(`${k}: differing values across source documents (${[...vals].join(' vs ')} ETB M); potential restatement - review`);
      }
    }

    // Growth-rate sanity: flag >200% YoY moves on consecutive fiscal years
    const byInst = {};
    for (const [k, g] of Object.entries(groups)) {
      const [inst, fy] = k.split('|');
      (byInst[inst] = byInst[inst] || []).push({ fy, g });
    }
    for (const [inst, years] of Object.entries(byInst)) {
      years.sort((a, b) => yearStart(a.fy) - yearStart(b.fy));
      for (let i = 1; i < years.length; i++) {
        const prev = years[i - 1], cur = years[i];
        const gap = yearStart(cur.fy) - yearStart(prev.fy);
        if (gap !== 1) continue; // multi-year spans are handled by CAGR, not YoY
        for (const m of GROWTH_METRICS) {
          const p = num(prev.g.values[m] && prev.g.values[m].value);
          const c = num(cur.g.values[m] && cur.g.values[m].value);
          if (p === null || c === null || p === 0) continue;
          checks.growth_checks++;
          const change = ((c - p) / p) * 100;
          if (Math.abs(change) > 200) {
            const noted = (cur.g.notes || []).some(n => /restat/i.test(n));
            if (!noted) {
              warnings.push(`${inst}/${cur.fy}: ${m} changed ${change.toFixed(1)}% YoY (>200%); verify for restatement or error`);
            }
          }
        }
      }
    }

    return { ok: errors.length === 0, errors, warnings, coverage, checks };
  }

  const api = { validateDataset, validateObservation, groupObservations, yearStart, isNull, num, STATUSES, STANDARD_METRICS };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.FinSightValidator = api;

  // CLI
  if (typeof require !== 'undefined' && typeof module !== 'undefined' && require.main === module) {
    const fs = require('fs');
    const file = process.argv[2] || 'data/verified_dataset.json';
    const dataset = JSON.parse(fs.readFileSync(file, 'utf8'));
    const result = validateDataset(dataset);
    console.log(`FinSight Validator — ${file}`);
    console.log(`Observations: ${result.checks.observations} | balance-sheet identities: ${result.checks.balance_sheet} | unit-scale: ${result.checks.unit_scale} | profit<=income: ${result.checks.profit_vs_income} | growth checks: ${result.checks.growth_checks} | restatement flags: ${result.checks.restatement_flags} | duplicate flags: ${result.checks.duplicate_flags}`);
    console.log('Coverage gaps (institution/year: missing standard indicators):');
    for (const c of result.coverage) {
      if (c.missing_indicators.length) console.log(`  ${c.institution}/${c.fiscal_year}: ${c.missing_indicators.join(', ')}`);
    }
    for (const w of result.warnings) console.log(`WARNING: ${w}`);
    for (const e of result.errors) console.log(`ERROR: ${e}`);
    console.log(result.ok ? 'RESULT: PASS (0 errors)' : `RESULT: FAIL (${result.errors.length} errors)`);
    process.exit(result.ok ? 0 : 1);
  }
})(typeof globalThis !== 'undefined' ? globalThis : this);
