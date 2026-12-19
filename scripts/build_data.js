#!/usr/bin/env node
/*
 * Generates derived data artifacts from the canonical dataset:
 *   data/verified_dataset.json  ->  data/verified_dataset.js  (browser global)
 *                                ->  data/dashen.csv, data/wegagen.csv, data/boa.csv
 *                                ->  data/sources.csv (citation registry)
 *
 * The JSON file is the single source of truth. Never edit the generated
 * files by hand; edit the JSON and re-run: node scripts/build_data.js
 */
const fs = require('fs');
const path = require('path');

const ROOT = path.join(__dirname, '..');
const DATA = path.join(ROOT, 'data');
const dataset = JSON.parse(fs.readFileSync(path.join(DATA, 'verified_dataset.json'), 'utf8'));

const WIDE_COLS = [
  'name', 'sector', 'tier', 'year', 'assets', 'deposits', 'loans', 'equity',
  'nii', 'nonii', 'opex', 'net_profit', 'branches', 'employees', 'customers_k',
  'digital_users_k', 'source_title', 'source_page', 'source_url', 'status',
  'liabilities', 'total_operating_income', 'fee_commission_income',
  'fx_trading_income', 'other_income', 'gross_loans', 'net_loans'
];

const REG_COLS = [
  'name', 'sector', 'tier', 'year', 'assets', 'deposits', 'loans', 'equity',
  'nii', 'nonii', 'opex', 'net_profit', 'branches', 'employees', 'customers_k',
  'digital_users_k', 'source_title', 'source_page', 'source_url', 'status'
];

function csvCell(v) {
  if (v === null || v === undefined) return '';
  const s = String(v);
  return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
}

function toCSV(cols, rows) {
  return [cols.join(','), ...rows.map(r => cols.map(c => csvCell(r[c])).join(','))].join('\n') + '\n';
}

const institutions = Object.fromEntries(dataset.institutions.map(i => [i.id, i]));
const docs = Object.fromEntries(dataset.source_documents.map(d => [d.id, d]));

function rowsFor(instId) {
  const keys = [...new Set(dataset.observations
    .filter(o => o.institution_id === instId)
    .map(o => o.fiscal_year))];
  return keys.map(fy => {
    const allObs = dataset.observations.filter(o => o.institution_id === instId && o.fiscal_year === fy);
    const ownObs = allObs.filter(o => !o.is_comparative);
    const obs = ownObs.length ? ownObs : allObs;
    const val = m => {
      // Prefer the institution's own report; fall back to comparative columns
      // from other reports when the own report does not carry the metric.
      const o = allObs.find(x => x.metric === m && !x.is_comparative) || allObs.find(x => x.metric === m);
      return o ? o.value : null;
    };
    const doc = docs[obs[0].source_document_id];
    const inst = institutions[instId];
    const nii = val('nii');
    const totalOI = val('total_operating_income');
    const reportedNonii = val('nonii');
    const nonii = reportedNonii !== null ? reportedNonii
      : (totalOI !== null && nii !== null)
      ? Math.round((totalOI - nii) * 1000) / 1000
      : (val('fee_commission_income') !== null && val('other_income') !== null
          ? Math.round((val('fee_commission_income') + val('other_income')) * 1000) / 1000
          : null);
    const statuses = new Set(obs.map(o => o.verification_status));
    const status = statuses.size === 1 && statuses.has('verified_audited') ? 'verified_audited' : 'mixed';
    const netLoans = val('net_loans');
    const pages = [...new Set(obs.map(o => `${o.statement_or_section} p.${o.printed_page} (PDF p.${o.pdf_page})`))];
    return {
      name: inst.name, sector: inst.sector, tier: inst.tier, year: fy,
      assets: val('assets'), deposits: val('deposits'), loans: netLoans, equity: val('equity'),
      nii, nonii, opex: val('opex'), net_profit: val('net_profit'),
      branches: val('branches'), employees: val('employees'),
      customers_k: val('customers_k'), digital_users_k: val('digital_users_k'),
      source_title: doc.title,
      source_page: pages.join('; '),
      source_url: doc.url,
      status,
      liabilities: val('liabilities'),
      total_operating_income: totalOI,
      fee_commission_income: val('fee_commission_income'),
      fx_trading_income: val('fx_trading_income'),
      other_income: val('other_income'),
      gross_loans: val('gross_loans'),
      net_loans: netLoans
    };
  }).sort((a, b) => a.year.localeCompare(b.year));
}

// Browser global wrapper
fs.writeFileSync(
  path.join(DATA, 'verified_dataset.js'),
  '/* Generated from data/verified_dataset.json by scripts/build_data.js. Do not edit. */\n' +
  'globalThis.FINSIGHT_VERIFIED_DATASET = ' + JSON.stringify(dataset) + ';\n'
);

// Per-institution wide CSVs (app-import compatible + component columns)
const institutionsWithData = [...new Set(dataset.observations.map(o => o.institution_id))];
for (const instId of institutionsWithData) {
  fs.writeFileSync(path.join(DATA, `${instId}.csv`), toCSV(WIDE_COLS, rowsFor(instId)));
}

// Citation registry CSV: one row per source document, financials null
const registryRows = dataset.source_documents.map(d => ({
  name: institutions[d.institution_id].name,
  sector: institutions[d.institution_id].sector,
  tier: institutions[d.institution_id].tier,
  year: d.fiscal_year,
  assets: null, deposits: null, loans: null, equity: null,
  nii: null, nonii: null, opex: null, net_profit: null,
  branches: null, employees: null, customers_k: null, digital_users_k: null,
  source_title: d.title, source_page: '', source_url: d.url,
  status: 'Pending Review'
}));
fs.writeFileSync(path.join(DATA, 'sources.csv'), toCSV(REG_COLS, registryRows));

console.log('Generated data/verified_dataset.js, data/{dashen,wegagen,boa}.csv, data/sources.csv');
