/*
 * FinSight Validator — automated trust & accounting checks (M2).
 * Works in the browser (globalThis.FinSightValidator) and in Node
 * (module.exports + CLI: node js/validator.js data/verified_dataset.json).
 */
(function (root) {
  'use strict';

  const STATUSES = ['verified_audited', 'verified_narrative', 'derived_estimated', 'extracted_pending_review', 'synthetic_demo'];
  const MONETARY_METRICS = ['assets', 'liabilities', 'equity', 'deposits', 'loans', 'net_loans', 'gross_loans',
    'nii', 'nonii', 'opex', 'net_profit', 'total_operating_income', 'fee_commission_income', 'fx_trading_income', 'other_income'];

  function isNull(v) { return v === null || v === undefined || v === ''; }
  function num(v) { return isNull(v) ? null : Number(v); }

  function yearStart(year) {
    const m = String(year || '').match(/(\d{4})/);
    return m ? parseInt(m[1], 10) : null;
  }

  function validateObservation(o, ctx) {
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
    if (!isNull(o.value) && isNull(o.raw_value) && o.raw_unit !== 'not_applicable') {
      warnings.push(`${where}: value present but raw_value missing`);
    }
    // Unit-scale sanity: raw Birr'000 -> normalized ETB millions (divide by 1000)
    if (MONETARY_METRICS.includes(o.metric) && !isNull(o.value) && !isNull(o.raw_value)) {
      if (o.raw_unit === "Birr'000") {
        const expected = Number(o.raw_value) / 1000;
        if (Math.abs(expected - Number(o.value)) > 0.01) {
          errors.push(`${where}: unit-scale mismatch raw ${o.raw_value} ${o.raw_unit} -> expected ${expected} ETB M, got ${o.value}`);
        }
      } else if (o.raw_unit !== 'ETB millions') {
        warnings.push(`${where}: unrecognised raw_unit "${o.raw_unit}"`);
      }
    }
    if (isNull(o.value) && o.verification_status === 'verified_audited') {
      warnings.push(`${where}: verified_audited observation has null value`);
    }
    return { errors, warnings };
  }

  function validateDataset(dataset) {
    const errors = [];
    const warnings = [];
    const checks = { observations: 0, balance_sheet: 0, profit_vs_income: 0, unit_scale: 0 };

    if (!dataset || !Array.isArray(dataset.institutions) || !Array.isArray(dataset.source_documents) || !Array.isArray(dataset.observations)) {
      return { ok: false, errors: ['dataset must contain institutions, source_documents and observations arrays'], warnings, checks };
    }

    const docIds = new Set(dataset.source_documents.map(d => d.id));
    const instIds = new Set(dataset.institutions.map(i => i.id));

    for (const o of dataset.observations) {
      checks.observations++;
      const r = validateObservation(o, dataset);
      errors.push(...r.errors);
      warnings.push(...r.warnings);
      if (!docIds.has(o.source_document_id)) errors.push(`${o.id}: unknown source_document_id ${o.source_document_id}`);
      if (!instIds.has(o.institution_id)) errors.push(`${o.id}: unknown institution_id ${o.institution_id}`);
      if (o.raw_unit === "Birr'000" && !isNull(o.raw_value) && !isNull(o.value)) checks.unit_scale++;
    }

    // Accounting identities per institution-year (null-safe: skip when inputs missing)
    const groups = {};
    for (const o of dataset.observations) {
      const k = `${o.institution_id}|${o.fiscal_year}`;
      (groups[k] = groups[k] || {})[o.metric] = o.value;
    }
    for (const [k, g] of Object.entries(groups)) {
      const [inst, fy] = k.split('|');
      const A = num(g.assets), L = num(g.liabilities), E = num(g.equity);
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
      const P = num(g.net_profit), TOI = num(g.total_operating_income);
      if (P !== null && TOI !== null) {
        checks.profit_vs_income++;
        if (P > TOI) {
          warnings.push(`${inst}/${fy}: net profit (${P}) > total operating income (${TOI}); verify extraordinary items`);
        }
      }
      const gross = num(g.gross_loans), net = num(g.net_loans);
      if (gross !== null && net !== null && gross < net) {
        errors.push(`${inst}/${fy}: gross_loans (${gross}) < net_loans (${net})`);
      }
    }

    return { ok: errors.length === 0, errors, warnings, checks };
  }

  const api = { validateDataset, validateObservation, yearStart, isNull, num, STATUSES };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.FinSightValidator = api;

  // CLI
  if (typeof require !== 'undefined' && typeof module !== 'undefined' && require.main === module) {
    const fs = require('fs');
    const file = process.argv[2] || 'data/verified_dataset.json';
    const dataset = JSON.parse(fs.readFileSync(file, 'utf8'));
    const result = validateDataset(dataset);
    console.log(`FinSight Validator — ${file}`);
    console.log(`Observations checked: ${result.checks.observations} | balance-sheet identities: ${result.checks.balance_sheet} | unit-scale checks: ${result.checks.unit_scale} | profit<=income: ${result.checks.profit_vs_income}`);
    for (const w of result.warnings) console.log(`WARNING: ${w}`);
    for (const e of result.errors) console.log(`ERROR: ${e}`);
    console.log(result.ok ? 'RESULT: PASS (0 errors)' : `RESULT: FAIL (${result.errors.length} errors)`);
    process.exit(result.ok ? 0 : 1);
  }
})(typeof globalThis !== 'undefined' ? globalThis : this);
