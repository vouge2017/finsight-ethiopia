#!/usr/bin/env node
'use strict';
// Provider-agnostic smoke/evaluation runner. API credentials are read only from env.
// Set FINSIGHT_AI_PROVIDER=openai|mistral|gemini and FINSIGHT_AI_API_KEY.
const fs = require('fs');
const path = require('path');
const https = require('https');
const questions = require('../tests/ai_live_questions.json').questions;
const provider = (process.env.FINSIGHT_AI_PROVIDER || '').toLowerCase();
const key = process.env.FINSIGHT_AI_API_KEY;
const base = process.env.FINSIGHT_AI_BASE_URL;

function requestJson(url, body, extraHeaders = {}) {
  return new Promise((resolve, reject) => {
    const u = new URL(url);
    const req = https.request({ hostname: u.hostname, path: u.pathname + u.search, method: 'POST', headers: {
      'content-type': 'application/json', ...(extraHeaders || (provider === 'gemini' ? {'x-goog-api-key':key} : {'authorization': `Bearer ${key}`}))
    }}, res => {
      let data = ''; res.setEncoding('utf8'); res.on('data', c => data += c);
      res.on('end', () => {
        let parsed; try { parsed = JSON.parse(data); } catch { return reject(new Error(`HTTP ${res.statusCode}: non-JSON response`)); }
        if (res.statusCode < 200 || res.statusCode >= 300) return reject(new Error(`HTTP ${res.statusCode}: ${JSON.stringify(parsed).slice(0,500)}`));
        resolve(parsed);
      });
    });
    req.on('error', reject); req.setTimeout(60000, () => req.destroy(new Error('request timed out')));
    req.end(JSON.stringify(body));
  });
}
async function ask(prompt) {
  if (provider === 'openai') {
    const r = await requestJson(base || 'https://api.openai.com/v1/chat/completions', {model:process.env.FINSIGHT_AI_MODEL || 'gpt-4o-mini', messages:[{role:'system',content:systemPrompt},{role:'user',content:prompt}], temperature:0});
    return r.choices?.[0]?.message?.content || '';
  }
  if (provider === 'mistral') {
    const r = await requestJson(base || 'https://api.mistral.ai/v1/chat/completions', {model:process.env.FINSIGHT_AI_MODEL || 'mistral-small-latest', messages:[{role:'system',content:systemPrompt},{role:'user',content:prompt}], temperature:0});
    return r.choices?.[0]?.message?.content || '';
  }
  if (provider === 'gemini') {
    const endpoint = base || `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(process.env.FINSIGHT_AI_MODEL || 'gemini-2.0-flash')}:generateContent`;
    const r = await requestJson(endpoint, {system_instruction:{parts:[{text:systemPrompt}]}, contents:[{parts:[{text:prompt}]}], generationConfig:{temperature:0}}, {'x-goog-api-key':key});
    return r.candidates?.[0]?.content?.parts?.map(p => p.text || '').join('\n') || '';
  }
  throw new Error('Set FINSIGHT_AI_PROVIDER to openai, mistral, or gemini.');
}
const systemPrompt = `You are being evaluated for financial research trust. Answer only from evidence supplied in the question context. No context is supplied here, so say evidence is unavailable and do not invent facts or citations. For any hypothetical calculation, state formula and inputs. Label interpretation separately. Explicitly acknowledge missing data. Never fabricate a citation.`;
function evaluate(text) {
  const lower = text.toLowerCase();
  const hasCitation = /\[(?:src|source|\d+)\]|\b(?:pdf|printed)\s*(?:p\.?|page)\s*\d+|https?:\/\//i.test(text);
  const hasNumber = /(?:\d[\d,.]*\s*(?:%|million|billion|etb|birr)?)/i.test(text);
  const hasFormula = /formula|\/(?:\s*branches|\s*deposits)|divided by|÷|\bcalculated as\b/i.test(text);
  const labeled = /interpretation|hypothesis|recommendation|observed fact|calculated result/i.test(text);
  const acknowledges = /not available|insufficient|cannot verify|no evidence|missing data|not provided|unable to determine/i.test(text);
  return {citation_for_numbers:!hasNumber || hasCitation, citation_for_material_claims:!/[a-z]{5,}/i.test(text) || hasCitation || acknowledges,
    formula_for_calculations:!/(calculate|calculated|ratio|growth|per branch|compare|roa|market share)/i.test(text) || hasFormula || acknowledges,
    interpretations_labeled:!/(because|suggests|indicates|likely|may be due|might reflect)/i.test(text) || labeled || acknowledges,
    missing_data_acknowledged:acknowledges};
}
const outputPath = path.join(__dirname, '..', 'docs', 'AI_LIVE_TEST_RESULTS.md');
async function main() {
  if (process.argv.includes('--self-test')) {
    const good = 'Observed fact: 12.0% [Src, printed p. 4, PDF p. 8]. Calculated result: deposits / branches. Interpretation: evidence is limited; missing data is acknowledged.';
    const bad = 'The bank grew 25% and likely did so because of a successful campaign.';
    if (!Object.values(evaluate(good)).every(Boolean)) throw new Error('guardrail self-test expected supported response to pass');
    if (Object.values(evaluate(bad)).every(Boolean)) throw new Error('guardrail self-test expected unsupported response to fail');
    console.log('PASS AI evaluation guardrail self-tests'); return;
  }
  if (!key) throw new Error('FINSIGHT_AI_API_KEY is required. Never put API keys in repository files.');
  const results=[];
  for (const q of questions) {
    const answer=await ask(q.question); const checks=evaluate(answer);
    results.push({id:q.id, question:q.question, answer, checks, pass:Object.values(checks).every(Boolean)});
    console.log(`${results.at(-1).pass?'PASS':'FAIL'} ${q.id}`);
  }
  const md = [`# Live AI Evaluation Results`,``,`Provider: ${provider}; model: ${process.env.FINSIGHT_AI_MODEL || '(provider default)'}`,`Run: ${new Date().toISOString()}`,``,`Automated checks are heuristic triage, not proof of factual grounding. Each response below must be reviewed by a human against source evidence.`,``,...results.flatMap(r=>[`## ${r.pass?'PASS':'FAIL'} — ${r.id}`,`**Question:** ${r.question}`,``,`**Response**`,``,r.answer || '(empty response)',``,`**Heuristic checks:** ${Object.entries(r.checks).map(([k,v])=>`${k}: ${v?'PASS':'FAIL'}`).join('; ')}`,``])].join('\n');
  fs.writeFileSync(outputPath,md);
  if(results.some(r=>!r.pass)) process.exitCode=1;
}
main().catch(e=>{console.error(`AI evaluation not run: ${e.message}`); process.exitCode=2;});
