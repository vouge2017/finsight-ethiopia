const fs = require('fs');
const path = require('path');
const assert = require('assert');

const elements = {};
function makeEl(id) {
  return {
    id, innerHTML: '', textContent: '', value: '', style: {},
    classList: { add() {}, remove() {}, toggle() {} },
    dataset: {},
    addEventListener() {}, click() {}, select() {}, setAttribute() {},
  };
}
const document = {
  getElementById(id) { if (!elements[id]) elements[id] = makeEl(id); return elements[id]; },
  querySelectorAll() { return []; },
  querySelector() { return null; },
  createElement() { return makeEl('tmp'); },
  addEventListener() {},
  body: makeEl('body'),
  documentElement: { setAttribute() {}, getAttribute() { return 'dark'; } },
  execCommand() { return true; },
};
const localStorage = { getItem() { return null; }, setItem() {}, removeItem() {} };
const navigator = {};
const window = { innerWidth: 1200 };
const alert = () => {};
const confirm = () => true;
const Event = function () {};
let lastBlob = null;
const Blob = function (parts) { lastBlob = parts.join(''); };
const URL = { createObjectURL() { return 'blob:fake'; } };
const FileReader = function () {
  this.readAsText = function (file) {
    this.onload({ target: { result: file.content } });
  };
};

const code = fs.readFileSync(path.join(__dirname, '..', 'js', 'app.js'), 'utf8');
globalThis.document = document;
const DepositCampaignModel = require('../js/deposit_campaign.js');
globalThis.FinSightDepositCampaign = DepositCampaignModel;
const DepositCampaignUI = require('../js/deposit_campaign_ui.js');
Object.assign(globalThis, DepositCampaignUI);

const FinSightAnalytics = require('../js/analytics.js');
const FinSightValidator = require('../js/validator.js');
const DatasetRegression = require('../scripts/check_dataset_regression.js');
const AdvisoryEvidence = require('../scripts/build_advisory_evidence.js');
const AdvisoryEvidenceValidator = require('../scripts/validate_advisory_evidence.js');
globalThis.FinSightAnalytics = FinSightAnalytics;
globalThis.FinSightValidator = FinSightValidator;
const FinSightAI = require('../js/ai_engine.js');
globalThis.FinSightAI = FinSightAI;
const verifiedData = require('../data/verified_dataset.json');

let passed = 0;
const pendingTests = [];
function test(name, fn) {
  const r = fn();
  if (r && typeof r.then === 'function') {
    pendingTests.push(r.then(() => { passed++; console.log('PASS ' + name); }));
  } else {
    passed++;
    console.log('PASS ' + name);
  }
}

function decodeEntities(s) {
  return s.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"').replace(/&#39;/g, "'");
}

document.getElementById('globalSector').value = 'ALL';
eval(code);

test('app boots dashboard with a compact brief and explicit data coverage', () => {
  assert.ok(elements['dashTable'].innerHTML.includes('Apex State Bank'));
  assert.ok(elements['dashTrendChart'].innerHTML.includes('<svg'));
  assert.ok(elements['executiveBrief'].innerHTML.includes('What merits attention'));
  assert.ok(elements['executiveBrief'].innerHTML.includes('Directional, not advice'));
  assert.ok(elements['coverageConfidence'].innerHTML.includes('Synthetic demo'));
  assert.ok(elements['coverageConfidence'].innerHTML.includes('not real institution performance'));
});

test('inlineArg round-trips quotes, payloads, entities, backslashes, newlines', () => {
  const names = [
    "O'Brien Bank",
    "x');alert(1);//",
    'A & B "Quoted" <Bank>',
    'Back\\slash',
    'Line\nBreak',
    'Plain Bank'
  ];
  for (const n of names) {
    const decoded = decodeEntities(inlineArg(n));
    const fn = new Function("return '" + decoded + "'");
    assert.strictEqual(fn(), n, 'round-trip failed for: ' + n);
  }
});

test('safeUrl blocks javascript:/data: and allows http(s)', () => {
  assert.strictEqual(safeUrl('javascript:alert(1)'), '');
  assert.strictEqual(safeUrl('JavaScript:alert(1)'), '');
  assert.strictEqual(safeUrl('data:text/html,<script>alert(1)</script>'), '');
  assert.strictEqual(safeUrl(''), '');
  assert.strictEqual(safeUrl('https://example.com/report.pdf'), 'https://example.com/report.pdf');
  assert.strictEqual(safeUrl('  http://example.com/a  '), 'http://example.com/a');
});

test('parseCSV handles quoted newlines, escaped quotes, CRLF', () => {
  assert.deepStrictEqual(parseCSV('a,b\n1,2\n'), [['a', 'b'], ['1', '2']]);
  assert.deepStrictEqual(parseCSV('a,b\n"line1\nline2",2\n'), [['a', 'b'], ['line1\nline2', '2']]);
  assert.deepStrictEqual(parseCSV('a\n"say ""hi"""\n'), [['a'], ['say "hi"']]);
  assert.deepStrictEqual(parseCSV('a,b\r\n1,2\r\n'), [['a', 'b'], ['1', '2']]);
  assert.deepStrictEqual(parseCSV('a,b'), [['a', 'b']]);
});

test('downloadCSV prefixes formula cells, leaves numbers untouched', () => {
  downloadCSV('t.csv', ['name', 'deposits', 'source_title'], [
    { name: '=cmd|calc', deposits: -5, source_title: '+evil' },
    { name: '@SUM(A1)', deposits: 10, source_title: 'normal' }
  ]);
  assert.ok(lastBlob.includes("'=cmd|calc"));
  assert.ok(lastBlob.includes("'+evil"));
  assert.ok(lastBlob.includes("'@SUM(A1)"));
  assert.ok(lastBlob.includes(',-5,'));
});

test('renderHBarChart draws negative bars from a zero axis', () => {
  renderHBarChart('testNeg', [{ label: 'Pos', value: 100 }, { label: 'Neg', value: -50 }], v => String(v));
  const svg = elements['testNeg'].innerHTML;
  assert.ok(svg.includes('<svg'));
  assert.ok(svg.includes('zero-axis'));
  assert.ok(!svg.includes('NaN'));
});

test('renderHBarChart keeps all-positive bars left-aligned', () => {
  renderHBarChart('testPos', [{ label: 'A', value: 100 }, { label: 'B', value: 50 }], v => String(v));
  const svg = elements['testPos'].innerHTML;
  assert.ok(!svg.includes('zero-axis'));
  assert.ok(!svg.includes('NaN'));
});

test('search answers render charts into the chat log', () => {
  document.getElementById('chatInput').value = 'Which institution had the highest deposit growth?';
  handleAsk({ preventDefault() {} });
  assert.ok(elements['chatLog'].innerHTML.includes('chatChart-'));
  const chartKey = Object.keys(elements).find(k => k.startsWith('chatChart-'));
  assert.ok(chartKey, 'chart container id found');
  assert.ok(elements[chartKey].innerHTML.includes('<svg'), 'chart svg rendered');
});

test('getYears sorts mixed year formats numerically', () => {
  eval(code + '\nRAW_DATA = [{ year: "2024" }, { year: "2023/24" }, { year: "2020/21" }];globalThis.__ys = getYears();');
  assert.deepStrictEqual(globalThis.__ys, ['2020/21', '2023/24', '2024']);
  delete globalThis.__ys;
});

test('ratio engine computes ROA/ROE/CTI/LDR and growth correctly', () => {
  eval(code + `
    RAW_DATA = [
      { name: 'Test Bank', sector: 'Commercial Bank', year: '2023/24', assets: 1000, deposits: 800, loans: 600, equity: 200, nii: 100, nonii: 20, opex: 60, net_profit: 50, branches: 10, employees: 100, customers_k: 50, digital_users_k: 25 },
      { name: 'Test Bank', sector: 'Commercial Bank', year: '2024/25', assets: 1200, deposits: 1000, loans: 800, equity: 300, nii: 140, nonii: 30, opex: 80, net_profit: 70, branches: 20, employees: 200, customers_k: 100, digital_users_k: 50 }
    ];
    globalThis.__enriched = enrich(RAW_DATA[1]);
    globalThis.__base = enrich(RAW_DATA[0]);
  `);
  const near = (a, b) => assert.ok(Math.abs(a - b) < 1e-9, a + ' != ' + b);
  const r = globalThis.__enriched;
  near(r.roa, 70 / 1100 * 100);
  near(r.roe, 28);
  near(r.cti, 80 / 170 * 100);
  near(r.ldr, 80);
  near(r.dep_per_branch, 50);
  near(r.dep_per_emp, 5);
  near(r.dep_per_cust, 10000);
  near(r.digital_pen, 50);
  near(r.dep_growth, 25);
  near(r.asset_growth, 20);
  near(r.loan_growth, (800 - 600) / 600 * 100);
  near(r.profit_growth, 40);
  near(r.cust_growth, 100);
  assert.strictEqual(r.prev_deposits, 800);
  const b = globalThis.__base;
  assert.strictEqual(b.roa, null);
  assert.strictEqual(b.roe, null);
  assert.ok(b.roa_roe_warnings[0].includes('MISSING_ADJACENT_OPENING_BALANCE'));
  assert.strictEqual(b.dep_growth, null);
  assert.strictEqual(b.prev_deposits, null);
  delete globalThis.__enriched;
  delete globalThis.__base;
});

test('simulator computes retained deposits and net contribution correctly', () => {
  const setVal = (id, v) => { document.getElementById(id).value = v; };
  setVal('simBase', '100');
  setVal('simGrowth', '20');
  setVal('simRet', '80');
  setVal('simCost', '5');
  setVal('simYield', '10');
  setVal('simRes', '10');
  setVal('simCamp', '50');
  renderSimulator();
  const kpis = elements['simKpis'].innerHTML;
  assert.ok(kpis.includes('ETB 16.0B'), 'retained deposits');
  assert.ok(kpis.includes('ETB 14.4B'), 'deployable funds');
  assert.ok(kpis.includes('ETB 590M'), 'net contribution');
  assert.ok(kpis.includes('5.90%'), 'break-even yield');
});

test('CSV import loads rows and updates the registry', () => {
  const csv = 'name,year,assets,deposits\nTest Bank,2024/25,1000,800\n';
  handleCSVUpload({ target: { files: [{ name: 'test.csv', content: csv }] } }, 'replace');
  assert.ok(elements['importMsg'].innerHTML.includes('Loaded 1 rows'));
  assert.strictEqual(elements['registryCount'].textContent, '1 records');
});

test('CSV import flags non-numeric values', () => {
  const csv = 'name,year,assets\nBad Bank,2024/25,abc\n';
  handleCSVUpload({ target: { files: [{ name: 'bad.csv', content: csv }] } }, 'replace');
  assert.ok(elements['importMsg'].innerHTML.includes('Non-numeric values in assets'));
});

function testBankCsv(file, expectedYears) {
  const rows = parseCSV(fs.readFileSync(path.join(__dirname, '..', 'data', file), 'utf8'));
  assert.strictEqual(rows.length, expectedYears.length + 1);
  const headers = rows[0];
  const years = [];
  for (const r of rows.slice(1)) {
    assert.strictEqual(r.length, headers.length, file + ': column count mismatch (RFC-4180 quoting)');
    const o = Object.fromEntries(headers.map((h, i) => [h, r[i]]));
    years.push(o.year);
    assert.ok(/^https?:\/\//.test(o.source_url), file + ': source_url shifted or invalid: ' + o.source_url);
    for (const f of ['assets', 'deposits', 'loans', 'equity', 'nii', 'nonii', 'opex', 'net_profit']) {
      assert.ok(Number.isFinite(Number(o[f])) && Number(o[f]) > 0, file + ' ' + f + ' must be positive');
    }
    assert.ok(Number(o.deposits) < Number(o.assets));
    assert.ok(Number(o.loans) < Number(o.assets));
    assert.strictEqual(o.status, 'mixed', 'row-level status must not mask field-level verification');
  }
  assert.deepStrictEqual(years, expectedYears);
}
test('data/dashen.csv has valid schema and sane audited values', () => testBankCsv('dashen.csv', ['2024/25', '2025/26']));
test('data/wegagen.csv has valid schema and sane audited values', () => testBankCsv('wegagen.csv', ['2021/22', '2024/25', '2025/26']));
test('data/boa.csv has valid schema and sane audited values', () => testBankCsv('boa.csv', ['2024/25', '2025/26']));

// ---- M2 defect & governance tests ----
test('M2: RFC-4180 quoted commas never shift columns', () => {
  const parsed = parseCSV('name,source_page,source_url\nDashen Bank,"Directors\' Report pp.19-21,32",https://x.example/r.pdf\n');
  assert.strictEqual(parsed[1].length, 3);
  assert.strictEqual(parsed[1][1], "Directors' Report pp.19-21,32");
  assert.strictEqual(parsed[1][2], 'https://x.example/r.pdf');
  for (const f of ['dashen.csv', 'wegagen.csv', 'boa.csv', 'sources.csv']) {
    const rows = parseCSV(fs.readFileSync(path.join(__dirname, '..', 'data', f), 'utf8'));
    const headers = rows[0];
    for (const r of rows.slice(1)) {
      assert.strictEqual(r.length, headers.length, f + ': column shift');
      const o = Object.fromEntries(headers.map((h, i) => [h, r[i]]));
      assert.ok(o.source_url === '' || /^https?:\/\//.test(o.source_url), f + ': source_url must be a URL or empty (user-provided document)');
    }
  }
});

test('M2: NULL vs 0 — averages skip null and ratios suppress on missing inputs', () => {
  assert.strictEqual(avgOf([{ v: 1 }, { v: null }, { v: 3 }], 'v'), 2);
  eval(code + `
    RAW_DATA = [
      { name: 'Null Bank', sector: 'Commercial Bank', year: '2023/24', assets: 1000, deposits: 800, loans: 600, equity: 200, nii: 100, nonii: 20, opex: 60, net_profit: 50, branches: 10, employees: 100, customers_k: 50, digital_users_k: 25 },
      { name: 'Null Bank', sector: 'Commercial Bank', year: '2024/25', assets: 1200, deposits: null, loans: 800, equity: 300, nii: 140, nonii: 30, opex: 80, net_profit: 70, branches: null, employees: null, customers_k: null, digital_users_k: null }
    ];
    globalThis.__n = enrich(RAW_DATA[1]);
  `);
  const n = globalThis.__n;
  assert.strictEqual(n.dep_growth, null, 'null current deposits must not produce -100% growth');
  assert.strictEqual(n.dep_per_branch, null);
  assert.strictEqual(n.digital_pen, null, 'null digital users must not become 0%');
  assert.strictEqual(n.ldr, null);
  delete globalThis.__n;
});

test('M2: CSV import converts blank numerics to null, not 0', () => {
  eval(code + `
    handleCSVUpload({ target: { files: [{ name: 'null.csv', content: 'name,year,assets,deposits,branches\\nNull Import,2024/25,1000,,\\n' }] } }, 'replace');
    globalThis.__row = RAW_DATA.find(r => r.name === 'Null Import');
  `);
  assert.strictEqual(globalThis.__row.deposits, null);
  assert.strictEqual(globalThis.__row.branches, null);
  assert.strictEqual(globalThis.__row.assets, 1000);
  delete globalThis.__row;
});

test('M2: renderHBarChart never plots null as a zero bar', () => {
  renderHBarChart('testNull', [{ label: 'HasData', value: 100 }, { label: 'Missing', value: null }], v => String(v));
  const svg = elements['testNull'].innerHTML;
  assert.ok(svg.includes('HasData'));
  assert.ok(!svg.includes('Missing'), 'null-valued item must be skipped');
});

test('M2: non-consecutive fiscal years suppress YoY and expose CAGR with years_span', () => {
  const A = globalThis.FinSightAnalytics;
  const g = A.growth('deposits', 61651.819, 31791.632, '2024/25', '2021/22');
  assert.strictEqual(g.value, null);
  assert.strictEqual(g.years_span, 3);
  assert.ok(Math.abs(g.cagr - 24.7032) < 0.001, 'CAGR over 3 years');
  assert.ok(g.comparability_warnings.some(w => w.includes('Non-consecutive')));
  const g2 = A.growth('deposits', 73517.597, 61651.819, '2025/26', '2024/25');
  assert.ok(Math.abs(g2.value - 19.2464) < 0.001);
  assert.strictEqual(g2.cagr, null);
  eval(code + `
    RAW_DATA = [
      { name: 'Gap Bank', sector: 'Commercial Bank', year: '2021/22', assets: 43121.669, deposits: 31791.632, loans: 28911.161, equity: 5614.064, nii: 2246.188, nonii: 938.018, opex: 2618.268, net_profit: 551.399, branches: 400, employees: 4824, customers_k: 2268.448, digital_users_k: 1443.566 },
      { name: 'Gap Bank', sector: 'Commercial Bank', year: '2024/25', assets: 84621.011, deposits: 61651.819, loans: 51260.502, equity: 12764.113, nii: 5303.361, nonii: 4913.037, opex: 5889.871, net_profit: 2784.4, branches: 455, employees: 5553, customers_k: 4376.641, digital_users_k: 3377.554 }
    ];
    globalThis.__g = enrich(RAW_DATA[1]);
  `);
  assert.strictEqual(globalThis.__g.dep_growth, null, '3-year jump must not be shown as 1-year YoY');
  assert.ok(globalThis.__g.dep_cagr > 24 && globalThis.__g.dep_cagr < 25);
  assert.strictEqual(globalThis.__g.years_span, 3);
  delete globalThis.__g;
});

test('FIN-002: suppresses ROA/ROE when previous available balance is non-adjacent', () => {
  eval(code + `
    RAW_DATA = [
      { name: 'Gap Bank', year: '2021/22', assets: 100, equity: 20, net_profit: 5 },
      { name: 'Gap Bank', year: '2023/24', assets: 160, equity: 30, net_profit: 8 }
    ];
    globalThis.__gapRatio = enrich(RAW_DATA[1]);
  `);
  assert.strictEqual(globalThis.__gapRatio.roa, null);
  assert.strictEqual(globalThis.__gapRatio.roe, null);
  assert.ok(globalThis.__gapRatio.roa_roe_warnings[0].includes('MISSING_ADJACENT_OPENING_BALANCE'));
  delete globalThis.__gapRatio;
});

test('FIN-002: suppresses first-year and missing adjacent openings with diagnostic code', () => {
  eval(code + `
    globalThis.__firstYearBalance = annualAverageBalance(100, null, '2024/25', null, false);
    globalThis.__missingOpeningBalance = annualAverageBalance(100, null, '2024/25', '2023/24', true);
  `);
  assert.strictEqual(globalThis.__firstYearBalance.value, null);
  assert.strictEqual(globalThis.__firstYearBalance.diagnostic_code, 'MISSING_ADJACENT_OPENING_BALANCE');
  assert.strictEqual(globalThis.__missingOpeningBalance.value, null);
  assert.strictEqual(globalThis.__missingOpeningBalance.diagnostic_code, 'MISSING_ADJACENT_OPENING_BALANCE');
  delete globalThis.__firstYearBalance;
  delete globalThis.__missingOpeningBalance;
});

test('FIN-002: uses adjacent balance average and preserves formula output', () => {
  eval(code + `
    RAW_DATA = [
      { name: 'Adjacent Bank', year: '2022/23', assets: 100, equity: 20, net_profit: 5 },
      { name: 'Adjacent Bank', year: '2023/24', assets: 200, equity: 40, net_profit: 12 }
    ];
    globalThis.__adjacentRatio = enrich(RAW_DATA[1]);
  `);
  assert.ok(Math.abs(globalThis.__adjacentRatio.roa - 8) < 1e-9);
  assert.ok(Math.abs(globalThis.__adjacentRatio.roe - 40) < 1e-9);
  assert.deepStrictEqual(globalThis.__adjacentRatio.roa_roe_warnings, []);
  delete globalThis.__adjacentRatio;
});

test('M2: per-metric verification_status exposes derived estimates', () => {
  const ds = verifiedData;
  const obs = (inst, fy, metric) => ds.observations.find(o => o.institution_id === inst && o.fiscal_year === fy && o.metric === metric);
  const cust = obs('boa', '2025/26', 'customers_k');
  assert.strictEqual(cust.verification_status, 'derived_estimated');
  assert.ok(cust.derivation_note, 'derived values require derivation_note');
  assert.strictEqual(obs('boa', '2025/26', 'digital_users_k').verification_status, 'derived_estimated');
  assert.strictEqual(obs('boa', '2025/26', 'branches').verification_status, 'verified_narrative');
  assert.strictEqual(obs('boa', '2025/26', 'assets').verification_status, 'verified_audited');
  assert.strictEqual(obs('boa', '2024/25', 'branches'), undefined, 'undisclosed operational fields stay absent (null), not zero');
  assert.ok(ds.meta.verification_statuses.includes('synthetic_demo'));
});

test('M2: explainable ratio engine returns formula, inputs and warnings', () => {
  const A = globalThis.FinSightAnalytics;
  const r = A.ratio('roa', 70, 1100, { period_span: '2024/25' });
  assert.ok(Math.abs(r.value - 70 / 1100 * 100) < 1e-9);
  for (const k of ['value', 'formatted', 'formula', 'inputs', 'period_span', 'comparability_warnings']) {
    assert.ok(k in r, 'missing key ' + k);
  }
  assert.ok(r.formula.includes('Average Assets'));
  assert.deepStrictEqual(r.inputs, { numerator: 70, denominator: 1100 });
  const missing = A.ratio('ldr', null, 800);
  assert.strictEqual(missing.value, null);
  assert.ok(missing.comparability_warnings.length > 0);
});

test('M2: validator passes canonical dataset and rejects broken records', () => {
  const V = globalThis.FinSightValidator;
  const res = V.validateDataset(verifiedData);
  assert.strictEqual(res.ok, true, res.errors.join('; '));
  assert.strictEqual(res.checks.balance_sheet, 20);
  const broken = JSON.parse(JSON.stringify(verifiedData));
  const target = broken.observations.find(o => o.verification_status === 'verified_audited');
  delete target.pdf_page;
  assert.strictEqual(V.validateDataset(broken).ok, false, 'verified_* record without citation must fail');
  const broken2 = JSON.parse(JSON.stringify(verifiedData));
  const t2 = broken2.observations.find(o => o.verification_status === 'derived_estimated');
  delete t2.derivation_note;
  assert.strictEqual(V.validateDataset(broken2).ok, false, 'derived_estimated without derivation_note must fail');
});

test('REP-003: current canonical dataset matches measured regression baseline', () => {
  const baseline = require('../data/dataset_regression_baseline.json');
  assert.strictEqual(baseline.baseline_status, 'initial_measured_snapshot_review_required');
  assert.strictEqual(baseline.baseline_owner_approval, null, 'owner approval must not be invented');
  assert.deepStrictEqual(DatasetRegression.compareBaseline(verifiedData, baseline).errors, []);
});

test('REP-003: detects deleted and silently changed observations while allowing additions', () => {
  const baseline = DatasetRegression.createBaseline({
    institutions: [{ id: 'i1', name: 'Alpha' }],
    source_documents: [{ id: 'd1', title: 'Report' }],
    observations: [{ id: 'o1', institution_id: 'i1', fiscal_year: '2024/25', metric: 'assets', value: 100, verification_status: 'verified_audited' }],
  }, 'Synthetic regression fixture baseline for unit test');
  const changed = { institutions: [{ id: 'i1', name: 'Alpha' }], source_documents: [{ id: 'd1', title: 'Report' }], observations: [
    { id: 'o1', institution_id: 'alpha', fiscal_year: '2024/25', metric: 'assets', value: 99, verification_status: 'verified_audited' },
  ] };
  const errors = DatasetRegression.compareBaseline(changed, baseline).errors;
  assert.ok(errors.some(e => e.includes('Changed observation fingerprint: o1')));
  const removed = { institutions: [], source_documents: [], observations: [] };
  const removedErrors = DatasetRegression.compareBaseline(removed, baseline).errors;
  assert.ok(removedErrors.some(e => e.includes('Removed observation: o1')));
  const added = { institutions: [{ id: 'i1', name: 'Alpha' }, { id: 'i2', name: 'Beta' }], source_documents: [{ id: 'd1', title: 'Report' }], observations: [
    { id: 'o1', institution_id: 'i1', fiscal_year: '2024/25', metric: 'assets', value: 100, verification_status: 'verified_audited' },
    { id: 'o2', institution_id: 'i2', fiscal_year: '2024/25', metric: 'assets', value: 200, verification_status: 'verified_audited' },
  ] };
  assert.deepStrictEqual(DatasetRegression.compareBaseline(added, baseline).errors, []);
  const metadataBaseline = DatasetRegression.createBaseline({ meta: { units: { monetary: 'ETB M' } }, institutions: [], source_documents: [], observations: [] }, 'Metadata fingerprint regression fixture');
  const metadataChanged = DatasetRegression.compareBaseline({ meta: { units: { monetary: 'Birr' } }, institutions: [], source_documents: [], observations: [] }, metadataBaseline);
  assert.ok(metadataChanged.errors.some(e => e.includes('Dataset metadata changed')));
});

test('REP-003 baseline updates require an explicit reason', () => {
  assert.throws(() => DatasetRegression.createBaseline({ institutions: [], source_documents: [], observations: [] }, 'short'), /at least 12 characters/);
});

test('ADV-002: deterministic evidence packet preserves citations and excludes unresolved conflicts', () => {
  const packet = AdvisoryEvidence.buildAdvisoryEvidence(verifiedData, { fiscalYear: '2023/24', institutionIds: ['cbo'] });
  assert.strictEqual(packet.artifact_status, 'candidate_evidence_not_a_publication');
  assert.strictEqual(packet.guardrails.industry_market_share_computed, false);
  const cbo = packet.records[0];
  const otherIncome = cbo.metrics.find(m => m.metric === 'other_income');
  assert.strictEqual(otherIncome.value, null);
  assert.strictEqual(otherIncome.evidence_state, 'conflict_excluded');
  assert.strictEqual(otherIncome.alternatives.length, 2);
  assert.ok(otherIncome.alternatives.every(a => a.source_document_id && a.pdf_page));
  const loans = cbo.metrics.find(m => m.metric === 'net_loans');
  assert.notStrictEqual(loans.value, null);
  assert.ok(loans.citation.source_document_id && loans.citation.pdf_page);
  const zemen = AdvisoryEvidence.buildAdvisoryEvidence(verifiedData, { fiscalYear: '2024/25', institutionIds: ['zemen'] }).records[0];
  for (const metric of ['assets', 'liabilities', 'deposits']) {
    assert.strictEqual(zemen.metrics.find(m => m.metric === metric).value, null, `${metric} conflict must not be selected`);
  }
  assert.throws(() => AdvisoryEvidence.buildAdvisoryEvidence(verifiedData, { fiscalYear: '24/25' }), /YYYY\/YY/);
});

test('ADV-005: evidence packet validator reconciles sources, conflicts and coverage', () => {
  const packet = AdvisoryEvidence.buildAdvisoryEvidence(verifiedData, { fiscalYear: '2023/24', institutionIds: ['cbo'] });
  const valid = AdvisoryEvidenceValidator.validatePacket(packet);
  assert.deepStrictEqual(valid, { ok: true, errors: [] });
  const corruptCitation = JSON.parse(JSON.stringify(packet));
  const chosen = corruptCitation.records[0].metrics.find(m => m.value !== null);
  chosen.citation.source_document_id = 'missing-source';
  assert.ok(AdvisoryEvidenceValidator.validatePacket(corruptCitation).errors.some(e => e.includes('citation source')));
  const exposedConflict = JSON.parse(JSON.stringify(packet));
  exposedConflict.records[0].metrics.find(m => m.evidence_state === 'conflict_excluded').value = 123;
  assert.ok(AdvisoryEvidenceValidator.validatePacket(exposedConflict).errors.some(e => e.includes('conflicting values must have null')));
  const badCoverage = JSON.parse(JSON.stringify(packet));
  badCoverage.coverage.observation_records++;
  assert.ok(AdvisoryEvidenceValidator.validatePacket(badCoverage).errors.some(e => e.includes('observation count')));
});

test('ADV-005: pending-review and synthetic observations cannot become selected evidence', () => {
  const dataset = {
    meta: { units: {} },
    institutions: [{ id: 'bank', name: 'Example Bank' }],
    source_documents: [{ id: 'doc', title: 'Candidate report' }],
    observations: [
      { id: 'pending', institution_id: 'bank', fiscal_year: '2025/26', metric: 'assets', value: 50, source_document_id: 'doc', verification_status: 'extracted_pending_review' },
    ],
  };
  const packet = AdvisoryEvidence.buildAdvisoryEvidence(dataset, { fiscalYear: '2025/26' });
  const metric = packet.records[0].metrics[0];
  assert.strictEqual(metric.value, null);
  assert.strictEqual(metric.selected_observation_id, null);
  assert.strictEqual(metric.evidence_state, 'pending_review_excluded');
  assert.strictEqual(AdvisoryEvidenceValidator.validatePacket(packet).ok, true);
  const syntheticData = JSON.parse(JSON.stringify(dataset));
  syntheticData.observations[0].verification_status = 'synthetic_demo';
  const syntheticPacket = AdvisoryEvidence.buildAdvisoryEvidence(syntheticData, { fiscalYear: '2025/26' });
  assert.strictEqual(syntheticPacket.records[0].metrics[0].evidence_state, 'synthetic_demo_excluded');
  assert.strictEqual(AdvisoryEvidenceValidator.validatePacket(syntheticPacket).ok, true);
});

test('DEC-001: campaign model separates deposit balance from contribution and reconciles costs', () => {
  const input = {
    eligible_customers: 1000, reach_rate_pct: 50, response_rate_pct: 20, funding_rate_pct: 50,
    average_initial_balance_etb: 1000, retention_rate_pct: 80, average_holding_months: 6,
    net_contribution_margin_pct: 10, incentive_per_funded_customer_etb: 10,
    marketing_cost_etb: 100, implementation_cost_etb: 200
  };
  const r = DepositCampaignModel.calculateScenario(input);
  assert.strictEqual(r.ok, true);
  assert.strictEqual(r.reached_customers, 500);
  assert.strictEqual(r.responding_customers, 100);
  assert.strictEqual(r.funded_customers, 50);
  const cappedScenario = DepositCampaignModel.calculateScenario(input, { conversion_multiplier: 5 });
  assert.strictEqual(cappedScenario.funded_customers, cappedScenario.responding_customers, 'optimistic stress cannot fund more customers than responded');
  assert.strictEqual(r.opening_incremental_balance_etb, 50000);
  assert.strictEqual(r.retained_balance_at_horizon_etb, 40000);
  assert.strictEqual(r.deposit_exposure_etb_years, 20000);
  assert.strictEqual(r.estimated_contribution_etb, 2000);
  assert.strictEqual(r.total_cost_etb, 800);
  assert.strictEqual(r.net_contribution_etb, 1200);
  assert.strictEqual(r.roi_pct, 150);
  assert.strictEqual(r.break_even_margin_pct, 4);
  assert.strictEqual(r.break_even_funded_customers, 10);
});

test('DEC-001 sprint: builds funding mix, executive dashboard and evaluates DiD', () => {
  const structure = DepositCampaignModel.buildCampaignStructure({ casa_mix_pct: 70, term_mix_pct: 30, casa_cost_pct: 2, term_cost_pct: 8, branch_target_pct: 60, digital_target_pct: 40 });
  assert.strictEqual(structure.blended_cost_of_funds_pct, 3.8);
  assert.strictEqual(structure.channel_mix_valid, true);
  assert.strictEqual(DepositCampaignModel.evaluateImpact({ method: 'difference_in_differences', treatment_before: 10, treatment_after: 18, comparison_before: 8, comparison_after: 11 }).estimate, 5);
  const dashboard = DepositCampaignModel.buildExecutiveDashboard({ diagnosis: 'gap' });
  assert.ok(dashboard.panels.includes('scenario_comparison'));
  assert.strictEqual(DepositCampaignModel.buildExecutiveAdvisory({ impact: { method: 'pre_post', before: 10, after: 15 } }).impact.estimate, 5);
});

test('DEC-001: campaign model validates inputs, caps horizon and handles zero cost safely', () => {
  const input = { eligible_customers: 100, reach_rate_pct: 100, response_rate_pct: 100, funding_rate_pct: 100, average_initial_balance_etb: 100, retention_rate_pct: 100, average_holding_months: 15, net_contribution_margin_pct: 5, incentive_per_funded_customer_etb: 0, marketing_cost_etb: 0, implementation_cost_etb: 0 };
  const capped = DepositCampaignModel.calculateScenario(input);
  assert.strictEqual(capped.ok, false, 'holding period beyond 12-month horizon rejected');
  input.average_holding_months = 12;
  const freeCase = DepositCampaignModel.calculateScenario(input);
  assert.strictEqual(freeCase.ok, true);
  assert.strictEqual(freeCase.roi_pct, null, 'zero spend has no meaningful ROI ratio');
  input.response_rate_pct = 101;
  assert.ok(DepositCampaignModel.calculateScenario(input).errors.some(e => e.includes('cannot exceed 100')));
  input.response_rate_pct = 50;
  input.eligible_customers = 100;
  input.net_contribution_margin_pct = -2;
  assert.ok(DepositCampaignModel.calculateScenario(input).estimated_contribution_etb < 0, 'negative user-entered margin should model an unprofitable case');
  input.net_contribution_margin_pct = 5;
  input.eligible_customers = -1;
  assert.ok(DepositCampaignModel.calculateScenario(input).errors.some(e => e.includes('non-negative')));
});

test('DEC-001: campaign case UI exports synthetic status and keeps decision human-owned', () => {
  const values = { campEligible: 1000, campReach: 50, campResponse: 20, campFunding: 50, campBalance: 1000, campRetention: 80, campHolding: 6, campMargin: 10, campIncentive: 10, campMarketing: 100, campImplementation: 200, campLowConversion: .7, campLowRetention: .9, campLowHolding: .85, campBaseConversion: 1, campBaseRetention: 1, campBaseHolding: 1, campHighConversion: 1.2, campHighRetention: 1.05, campHighHolding: 1.1, campName: 'Pilot', campSegment: 'Synthetic segment', campProblem: '', campHypothesis: '', campEvidence: '', campGaps: '', campHypothesisStatus: 'INFORMATION REQUIRED', campCheckpoint: '', campDecision: '', campRisks: '', campNextReview: '', kpiTargetAccounts: 50, kpiActualAccounts: 0, kpiTargetBalance: 50000, kpiActualBalance: 0, kpiTargetRetention: 80, kpiActualRetention: 0, kpiTargetSpend: 800, kpiActualSpend: 0 };
  Object.entries(values).forEach(([id, value]) => { document.getElementById(id).value = String(value); });
  loadSyntheticCampaignExample();
  const payload = campaignCasePayload();
  assert.strictEqual(payload.data_status, 'synthetic_example_assumptions');
  assert.strictEqual(payload.publication_status, 'draft_internal_review_required');
  assert.ok(payload.model_limitations.some(x => x.includes('not causal')));
  assert.strictEqual(payload.case.results.scenarios.base.funded_customers, 270);
  assert.ok(elements.campaignBrief.innerHTML.includes('No management decision recorded'));
  assert.ok(elements.campValidation.innerHTML.includes('not actual customer data'));
});

test('DEC-001: decision-case HTML loads calculator before UI and includes the vertical-slice controls', () => {
  const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
  const modelScript = html.indexOf('js/deposit_campaign.js');
  const uiScript = html.indexOf('js/deposit_campaign_ui.js');
  const appScript = html.indexOf('js/app.js');
  assert.ok(modelScript >= 0 && modelScript < uiScript && uiScript < appScript, 'scripts must load model, UI, then existing app');
  for (const id of ['campaignCase', 'campEligible', 'campHypothesisStatus', 'campaignResults', 'campaignActions', 'kpiActualBalance', 'campDecision']) {
    assert.ok(html.includes(`id="${id}"`), `missing campaign workflow control ${id}`);
  }
  assert.ok(html.includes('before/after changes are descriptive, not causal impact'));
  const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map(m => m[1]);
  assert.strictEqual(ids.length, new Set(ids).size, 'HTML IDs should be unique');
});

test('DF-WIN-001: Windows launchers support python fallback and docs keep outputs configurable on D', () => {
  for (const file of ['run_inventory.bat', 'run_extract_text.bat']) {
    const bat = fs.readFileSync(path.join(__dirname, '..', 'data_factory', file), 'utf8');
    assert.ok(bat.includes('where py') && bat.includes('where python'), `${file} checks both command names`);
    assert.ok(bat.includes('set "FS_PY_LAUNCHER=python"'), `${file} selects python fallback`);
    assert.ok(bat.includes('"%FS_PY%" "data_factory\\'), `${file} quotes the isolated venv interpreter`);
  }
  const guide = fs.readFileSync(path.join(__dirname, '..', 'data_factory', 'README.md'), 'utf8');
  assert.ok(guide.includes('fall back to `python`'));
  assert.ok(guide.includes('D:\\FinSight\\Project'));
});

test('DF-WIN-002: unified batch launcher avoids fragile parenthesized IF blocks and routes choices with CHOICE', () => {
  const bat = fs.readFileSync(path.join(__dirname, '..', 'data_factory', 'START_FINSIGHT_DATA_FACTORY.bat'), 'utf8');
  assert.ok(!/^\s*if\b.*\(\s*$/im.test(bat), 'no multi-line IF parenthesis blocks that cmd.exe can misparse');
  assert.ok(!/^\s*\)\s*$/m.test(bat), 'no detached block-closing parentheses remain');
  assert.ok(bat.includes('if exist "data_factory\\.venv\\Scripts\\python.exe" goto :venv_ready'));
  assert.ok(bat.includes('choice /c 123456789ABCD0'));
  assert.ok(bat.includes('if errorlevel 14 goto :exit'));
  for (const tool of ['table_extract.py','normalize_tables.py','verify_candidates.py','ingest_verified_data.py','benchmarking_engine.py','run_deposit_campaign_simulation.py','build_executive_brief.py']) assert.ok(bat.includes(tool), `menu includes ${tool}`);
  assert.ok(bat.includes(':python_ready') && bat.includes(':menu'));
});

test('M2: buildRowsFromDataset derives nonii correctly and keeps components', () => {
  const rows = buildRowsFromDataset(verifiedData);
  const d = rows.find(r => r.name === 'Dashen Bank' && r.year === '2025/26');
  assert.ok(Math.abs(d.nonii - 16259.213) < 0.001, 'nonii = total operating income - nii');
  assert.strictEqual(d.total_operating_income, 34895.889);
  assert.strictEqual(d.gross_loans, 168085.813);
  assert.strictEqual(d.net_loans, 165448.15);
  const w = rows.find(r => r.name === 'Wegagen Bank' && r.year === '2025/26');
  assert.strictEqual(w.total_operating_income, null, 'Wegagen does not report total operating income');
  assert.ok(Math.abs(w.nonii - 4467.762) < 0.001, 'Wegagen nonii excludes Net Trading Income');
  assert.strictEqual(w.fx_trading_income, 10291.176);
  const b = rows.find(r => r.name === 'Bank of Abyssinia' && r.year === '2024/25');
  assert.strictEqual(b.branches, null);
  assert.strictEqual(b.customers_k, null);
});

test('M2: app boots into verified data by default and toggles to synthetic demo', () => {
  globalThis.FINSIGHT_VERIFIED_DATASET = verifiedData;
  eval(code + `
    globalThis.__mode = DATA_MODE;
    globalThis.__names = RAW_DATA.map(r => r.name);
    setDataMode('demo');
    globalThis.__mode2 = DATA_MODE;
    globalThis.__hasApex = RAW_DATA.some(r => r.name === 'Apex State Bank');
  `);
  assert.strictEqual(globalThis.__mode, 'verified');
  assert.ok(globalThis.__names.includes('Dashen Bank'));
  assert.ok(globalThis.__names.includes('Bank of Abyssinia'));
  assert.ok(!globalThis.__names.includes('Apex State Bank'));
  assert.strictEqual(globalThis.__mode2, 'demo');
  assert.ok(globalThis.__hasApex, 'toggle must restore synthetic demo institutions');
  delete globalThis.FINSIGHT_VERIFIED_DATASET;
  delete globalThis.__mode;
  delete globalThis.__names;
  delete globalThis.__mode2;
  delete globalThis.__hasApex;
});

test('M4: industry aggregate scaffold covers all four NBE years without inventing values', () => {
  const a = require('../data/industry_aggregates.json');
  assert.deepStrictEqual(a.periods.map(p => p.fiscal_year), ['2021/22','2022/23','2023/24','2024/25']);
  for (const p of a.periods) for (const v of Object.values(p.metrics)) assert.strictEqual(v, null);
});
test('M4: industry aggregate source IDs and source URLs are present', () => {
  const a = require('../data/industry_aggregates.json');
  a.periods.forEach(p => { assert.ok(p.source_document_id); assert.ok(/^https:\/\//.test(p.source_url)); });
});
test('M4: industry aggregate schema requires page and unit provenance', () => {
  const a = require('../data/industry_aggregates.json');
  for (const k of ['unit','printed_page','pdf_page','verbatim_line_item']) assert.ok(k in a.observation_schema);
});
test('M4: AI standard evaluation includes the seven required questions', () => {
  const q = require('./ai_live_questions.json').questions;
  assert.strictEqual(q.length, 7);
});
test('M4: AI evaluation question IDs are unique and stable', () => {
  const q = require('./ai_live_questions.json').questions;
  assert.strictEqual(new Set(q.map(x => x.id)).size, q.length);
});
test('M4: AI evaluation asks for formulas, citations, interpretations and missing-data handling', () => {
  const q = require('./ai_live_questions.json').questions;
  const checks = new Set(q.flatMap(x => x.checks));
  for (const c of ['citation_for_numbers','formula_for_calculations','interpretations_labeled','missing_data_acknowledged']) assert.ok(checks.has(c));
});
test('M4: AI guardrail self-tests run without provider credentials', () => {
  const cp = require('child_process').spawnSync(process.execPath, [path.join(__dirname, '..', 'scripts', 'test_live_ai.js'), '--self-test'], {encoding:'utf8'});
  assert.strictEqual(cp.status, 0, cp.stderr || cp.stdout);
});
test('M4: live AI runner reads credentials from environment', () => {
  const script = fs.readFileSync(path.join(__dirname, '..', 'scripts', 'test_live_ai.js'), 'utf8');
  assert.ok(script.includes('FINSIGHT_AI_API_KEY'));
  assert.ok(script.includes('x-goog-api-key'));
  assert.ok(!script.includes('api_key='));
});
test('M4: industry data nulls are explicitly described as unknown, not zero', () => {
  const a = require('../data/industry_aggregates.json');
  assert.ok(a.note.includes('not zero'));
});
test('M4: AI test result protocol distinguishes heuristic checks from human review', () => {
  const script = fs.readFileSync(path.join(__dirname, '..', 'scripts', 'test_live_ai.js'), 'utf8');
  assert.ok(script.includes('not proof of factual grounding'));
  assert.ok(script.includes('reviewed by a human'));
});

// ---- M3 tests ----
test('M3: real data expansion adds CBE, CBO, Zemen and NIB institution-years', () => {
  const ds = verifiedData;
  const names = ds.institutions.map(i => i.name);
  for (const n of ['Commercial Bank of Ethiopia', 'Cooperative Bank of Oromia', 'Zemen Bank', 'NIB International Bank']) {
    assert.ok(names.includes(n), 'missing institution ' + n);
  }
  const obs = (inst, fy, metric) => ds.observations.find(o => o.institution_id === inst && o.fiscal_year === fy && o.metric === metric && !o.is_comparative);
  assert.strictEqual(obs('cbe', '2023/24', 'assets').value, 1436379.608);
  assert.strictEqual(obs('cbo', '2024/25', 'deposits').value, 173994.3);
  assert.strictEqual(obs('cbo', '2024/25', 'deposits').verification_status, 'derived_estimated');
  assert.strictEqual(obs('zemen', '2025/26', 'assets').value, 116546.794);
  assert.strictEqual(obs('nib', '2022/23', 'net_profit').value, 1506.8);
  const rows = buildRowsFromDataset(ds);
  const cbe = rows.find(r => r.name === 'Commercial Bank of Ethiopia' && r.year === '2021/22');
  assert.strictEqual(cbe.nonii, 32077.541, 'CBE uses reported non-interest income subtotal');
  assert.strictEqual(cbe.total_operating_income, null);
  const z22 = rows.find(r => r.name === 'Zemen Bank' && r.year === '2022/23');
  assert.strictEqual(z22.deposits, 36873.291, 'comparative fallback fills deposits');
  assert.strictEqual(z22.equity, 8480.047);
});

test('M3: validator flags restatements, duplicates and growth anomalies', () => {
  const V = globalThis.FinSightValidator;
  const res = V.validateDataset(verifiedData);
  assert.strictEqual(res.ok, true, res.errors.join('; '));
  assert.ok(res.checks.restatement_flags >= 6, 'expected restatement flags, got ' + res.checks.restatement_flags);
  assert.ok(res.checks.duplicate_flags >= 3);
  assert.ok(res.warnings.some(w => w.includes('potential restatement')));
  assert.ok(res.coverage.length >= 20, 'coverage report per institution-year');
  const broken = JSON.parse(JSON.stringify(verifiedData));
  const target = broken.observations.find(o => o.institution_id === 'dashen' && o.fiscal_year === '2025/26' && o.metric === 'deposits');
  target.value = target.value * 5;
  target.raw_value = target.value * 1000;
  target.raw_unit = "Birr'000";
  const res2 = V.validateDataset(broken);
  assert.ok(res2.warnings.some(w => w.includes('>200%')), 'expected >200% YoY warning');
});

test('M3: AI context building retrieves cited observations', () => {
  const AI = globalThis.FinSightAI;
  const ctx = AI.buildContext('Dashen Bank deposits 2025/26', verifiedData);
  assert.ok(ctx.matched_observations.length > 0);
  const dep = ctx.matched_observations.find(o => o.metric === 'deposits' && o.institution === 'Dashen Bank' && o.fiscal_year === '2025/26');
  assert.ok(dep, 'expected Dashen 2025/26 deposits in context');
  assert.strictEqual(dep.value_etb_millions, 280008.273);
  assert.ok(dep.citation.pdf_page, 'citation includes PDF page');
  assert.ok(dep.citation.printed_page, 'citation includes printed page');
  assert.ok(ctx.coverage.institutions.includes('Commercial Bank of Ethiopia'));
  const ctx2 = AI.buildContext('xyzzy plugh', verifiedData);
  assert.strictEqual(ctx2.matched_observations.length, 0);
});

test('Financial integrity: unresolved source conflicts are excluded from dashboard and AI evidence', () => {
  globalThis.__conflictData = verifiedData;
  const rows = eval(code + `buildRowsFromDataset(globalThis.__conflictData)`);
  const cbo = rows.find(r => r.name === 'Cooperative Bank of Oromia' && r.year === '2023/24');
  assert.strictEqual(cbo.total_operating_income, null);
  assert.strictEqual(cbo.opex, null);
  assert.ok(cbo.financial_conflicts.some(c => c.metric === 'other_income'));
  eval(code + `
    RAW_DATA = buildRowsFromDataset(globalThis.__conflictData);
    openCitation('Cooperative Bank of Oromia', '2023/24');
    globalThis.__conflictModal = document.getElementById('mBody').innerHTML;
  `);
  assert.ok(globalThis.__conflictModal.includes('excluded from dashboard calculations and rankings'));
  delete globalThis.__conflictModal;
  const ctx = globalThis.FinSightAI.buildContext('Cooperative Bank of Oromia 2023/24 other income', globalThis.__conflictData);
  assert.ok(ctx.excluded_conflicts.some(c => c.metric === 'other_income'));
  assert.ok(!ctx.matched_observations.some(o => o.institution === 'Cooperative Bank of Oromia' && o.fiscal_year === '2023/24' && o.metric === 'other_income'));
  delete globalThis.__conflictData;
});

test('M3: AI system prompt enforces trust framework', () => {
  const prompt = globalThis.FinSightAI.buildSystemPrompt();
  for (const phrase of ['Answer ONLY', 'Never fabricate', 'The available data does not support this question', 'Cite every number', 'formula', 'comparability']) {
    assert.ok(prompt.includes(phrase), 'prompt missing: ' + phrase);
  }
});

test('M3: AI response formatting escapes HTML and linkifies citations', () => {
  const AI = globalThis.FinSightAI;
  const html = AI.formatResponse('Deposits were [Dashen Bank, 2025/26, SoFP, p.12]. <script>alert(1)</script>', ['Dashen Bank']);
  assert.ok(!html.includes('<script>'), 'HTML must be escaped');
  assert.ok(html.includes('&lt;script&gt;'));
  assert.ok(html.includes("openCitation('Dashen Bank', '2025/26')"), 'citation should link to modal');
  const plain = AI.formatResponse('See [Unknown Bank, 2025/26]', ['Dashen Bank']);
  assert.ok(!plain.includes('openCitation'), 'unknown institutions stay plain text');
});

test('M3: AI call handles missing key, API errors, network errors and success', async () => {
  const AI = globalThis.FinSightAI;
  const noKey = await AI.callAI({ apiKey: '', provider: 'openai', systemPrompt: 's', context: {}, query: 'q' });
  assert.strictEqual(noKey.ok, false);
  assert.strictEqual(noKey.reason, 'no_api_key');
  const okFetch = async () => ({ ok: true, json: async () => ({ choices: [{ message: { content: 'Answer [Dashen Bank, 2025/26]' } }] }) });
  const ok = await AI.callAI({ apiKey: 'test-key', provider: 'openai', systemPrompt: 's', context: {}, query: 'q', fetchImpl: okFetch });
  assert.strictEqual(ok.ok, true);
  assert.ok(ok.text.includes('Dashen Bank'));
  const errFetch = async () => ({ ok: false, status: 401 });
  const err = await AI.callAI({ apiKey: 'test-key', provider: 'openai', systemPrompt: 's', context: {}, query: 'q', fetchImpl: errFetch });
  assert.strictEqual(err.reason, 'api_error');
  const netFetch = async () => { throw new Error('network down'); };
  const net = await AI.callAI({ apiKey: 'test-key', provider: 'openai', systemPrompt: 's', context: {}, query: 'q', fetchImpl: netFetch });
  assert.strictEqual(net.reason, 'network_error');
  const gemFetch = async () => ({ ok: true, json: async () => ({ candidates: [{ content: { parts: [{ text: 'gemini answer' }] } }] }) });
  const gem = await AI.callAI({ apiKey: 'k', provider: 'gemini', systemPrompt: 's', context: {}, query: 'q', fetchImpl: gemFetch });
  assert.strictEqual(gem.ok, true);
  assert.strictEqual(gem.text, 'gemini answer');
});

test('M3: research assistant falls back to keyword engine when no API key', () => {
  eval(code + `
    document.getElementById('chatInput').value = 'Which institution had the highest deposit growth?';
    handleAsk({ preventDefault() {} });
    globalThis.__fb = document.getElementById('chatLog').innerHTML;
  `);
  assert.ok(globalThis.__fb.includes('FinSight Research Engine'), 'keyword fallback used');
  delete globalThis.__fb;
});

test('Financial integrity: missing income components are not silently treated as zero', () => {
  eval(code + `
    const partial = enrich({ name: 'Test Bank', year: '2024/25', assets: 100, equity: 10, net_profit: 2, nii: 5, nonii: null, total_operating_income: null, opex: 3, deposits: 20, loans: 10 });
    const reported = enrich({ name: 'Test Bank', year: '2024/25', assets: 100, equity: 10, net_profit: 2, nii: 5, nonii: null, total_operating_income: 8, opex: 3, deposits: 20, loans: 10 });
    globalThis.__opIncomeCheck = [partial.op_income, partial.cti, reported.op_income, reported.cti];
  `);
  assert.deepStrictEqual(globalThis.__opIncomeCheck, [null, null, 8, 37.5]);
  delete globalThis.__opIncomeCheck;
});

test('M3: comparison table highlights best/worst and coverage', () => {
  eval(code + `
    RAW_DATA = [
      { name: 'Alpha Bank', sector: 'Commercial Bank', year: '2024/25', assets: 1000, deposits: 800, loans: 600, equity: 200, nii: 100, nonii: 20, opex: 60, net_profit: 50, branches: 10, employees: 100, customers_k: 50, digital_users_k: 25 },
      { name: 'Beta Bank', sector: 'Commercial Bank', year: '2024/25', assets: 2000, deposits: 1600, loans: 1200, equity: 400, nii: 200, nonii: 40, opex: 120, net_profit: 100, branches: 20, employees: 200, customers_k: 100, digital_users_k: 50 }
    ];
    SELECTED_PEERS = new Set(['Beta Bank']);
    document.getElementById('globalYear').value = '2024/25';
    document.getElementById('cmpFocus').value = 'Alpha Bank';
    renderCompare();
    globalThis.__cmp = document.getElementById('cmpTable').innerHTML;
  `);
  assert.ok(globalThis.__cmp.includes('Best'), 'best highlight missing');
  assert.ok(globalThis.__cmp.includes('Worst'), 'worst highlight missing');
  assert.ok(globalThis.__cmp.includes('% cov'), 'coverage % missing');
  delete globalThis.__cmp;
});

test('M3: report generator includes methodology and source appendix for real data', () => {
  globalThis.__ds = verifiedData;
  eval(code + `
    RAW_DATA = buildRowsFromDataset(globalThis.__ds);
    document.getElementById('globalYear').value = '2023/24';
    document.getElementById('repInst').value = 'Cooperative Bank of Oromia';
    document.getElementById('repType').value = 'exec';
    renderReport();
    globalThis.__rep = document.getElementById('reportSheet').innerHTML;
  `);
  assert.ok(globalThis.__rep.includes('Source Reference Appendix'));
  assert.ok(globalThis.__rep.includes('Methodology, Data Quality'));
  assert.ok(globalThis.__rep.includes('derived_estimated'), 'field statuses disclosed');
  assert.ok(globalThis.__rep.includes('CONFLICT / EXCLUDED'), 'conflicting source rows must remain flagged in report appendix');
  assert.ok(globalThis.__rep.includes('excluded from calculations and peer comparisons'), 'report must disclose conflict suppression');
  delete globalThis.__rep;
  delete globalThis.__ds;
});

test('DEC-001: scenario comparison computes conservative/base/optimistic with distinct outcomes', () => {
  globalThis.__ds = verifiedData;
  eval(code + `
    RAW_DATA = buildRowsFromDataset(globalThis.__ds);
    document.getElementById('globalYear').value = '2023/24';
    document.getElementById('simBase').value = 180;
    document.getElementById('simGrowth').value = 23;
    document.getElementById('simRet').value = 80;
    document.getElementById('simCost').value = 7.5;
    document.getElementById('simYield').value = 15.5;
    document.getElementById('simRes').value = 15;
    document.getElementById('simCamp').value = 250;
    renderSimulator();
    globalThis.__scen = document.getElementById('decScenarios').innerHTML;
  `);
  assert.ok(globalThis.__scen.includes('Conservative'));
  assert.ok(globalThis.__scen.includes('Base'));
  assert.ok(globalThis.__scen.includes('Optimistic'));
  assert.ok(globalThis.__scen.includes('ROI on Cost'));
  assert.ok(globalThis.__scen.includes('not forecasts'), 'disclaims forecast status');
  delete globalThis.__scen;
  delete globalThis.__ds;
});

test('DEC-001: diagnosis strip shows peer comparison and gap signal', () => {
  globalThis.__ds = verifiedData;
  eval(code + `
    RAW_DATA = buildRowsFromDataset(globalThis.__ds);
    document.getElementById('globalYear').value = '2023/24';
    document.getElementById('simPreset').value = 'Apex State Bank';
    renderSimulator();
    globalThis.__diag = document.getElementById('decDiagnosis').innerHTML;
  `);
  assert.ok(globalThis.__diag.includes('Deposit Growth'));
  assert.ok(globalThis.__diag.includes('Peer avg'));
  assert.ok(globalThis.__diag.includes('Diagnosis signal'));
  delete globalThis.__diag;
  delete globalThis.__ds;
});

test('DEC-001: hypothesis tracker renders five hypotheses with status dropdowns', () => {
  globalThis.__ds = verifiedData;
  eval(code + `
    RAW_DATA = buildRowsFromDataset(globalThis.__ds);
    renderSimulator();
    globalThis.__hyp = document.getElementById('decHypotheses').innerHTML;
  `);
  assert.ok(globalThis.__hyp.includes('Low-funded new customers'));
  assert.ok(globalThis.__hyp.includes('Salary-account leakage'));
  assert.ok(globalThis.__hyp.includes('Branch maturity gap'));
  assert.ok(globalThis.__hyp.includes('UNCOMPETITIVE') || globalThis.__hyp.includes('Uncompetitive'));
  assert.ok(globalThis.__hyp.includes('SUPPORTED'));
  assert.ok(globalThis.__hyp.includes('CONTRADICTED'));
  assert.ok(globalThis.__hyp.includes('INCONCLUSIVE'));
  assert.ok(globalThis.__hyp.includes('INFORMATION REQUIRED'));
  delete globalThis.__hyp;
  delete globalThis.__ds;
});

test('DEC-001: impact evaluation guardrails warn against causal claims', () => {
  globalThis.__ds = verifiedData;
  eval(code + `
    RAW_DATA = buildRowsFromDataset(globalThis.__ds);
    renderSimulator();
    globalThis.__guard = document.getElementById('view-simulator').innerHTML || '';
  `);
  // The guardrails are static HTML in index.html; verify the KPI list renders
  const kpiHtml = document.getElementById('decKPIList').innerHTML;
  assert.ok(kpiHtml.includes('Net new funded accounts'));
  assert.ok(kpiHtml.includes('90-day retention'));
  assert.ok(kpiHtml.includes('descriptive, not causal'));
  delete globalThis.__ds;
});

test('DEC-001: action plan renders five investigation steps', () => {
  globalThis.__ds = verifiedData;
  eval(code + `
    RAW_DATA = buildRowsFromDataset(globalThis.__ds);
    renderSimulator();
    globalThis.__plan = document.getElementById('decActionPlan').innerHTML;
  `);
  assert.ok(globalThis.__plan.includes('Audit 30/60/90-day'));
  assert.ok(globalThis.__plan.includes('salary-account'));
  assert.ok(globalThis.__plan.includes('Segment branches'));
  assert.ok(globalThis.__plan.includes('Benchmark deposit pricing'));
  assert.ok(globalThis.__plan.includes('digital savings'));
  assert.ok(globalThis.__plan.includes('not a committed campaign plan'));
  delete globalThis.__plan;
  delete globalThis.__ds;
});

Promise.all(pendingTests).then(() => {
  console.log('\n' + passed + ' test groups passed');
}).catch(e => { console.error(e); process.exit(1); });
