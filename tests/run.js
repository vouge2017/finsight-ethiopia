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

let passed = 0;
function test(name, fn) {
  fn();
  passed++;
  console.log('PASS ' + name);
}

function decodeEntities(s) {
  return s.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"').replace(/&#39;/g, "'");
}

document.getElementById('globalSector').value = 'ALL';
eval(code);

test('app boots and renders dashboard from demo data', () => {
  assert.ok(elements['dashTable'].innerHTML.includes('Apex State Bank'));
  assert.ok(elements['dashTrendChart'].innerHTML.includes('<svg'));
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
  near(b.roa, 5);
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
  const rows = parseCSV(fs.readFileSync(path.join(__dirname, '..', file), 'utf8'));
  assert.strictEqual(rows.length, expectedYears.length + 1);
  const headers = rows[0];
  assert.strictEqual(headers.length, 20);
  const years = [];
  for (const r of rows.slice(1)) {
    assert.strictEqual(r.length, 20);
    const o = Object.fromEntries(headers.map((h, i) => [h, r[i]]));
    years.push(o.year);
    for (const f of ['assets', 'deposits', 'loans', 'equity', 'nii', 'nonii', 'opex', 'net_profit']) {
      assert.ok(Number.isFinite(Number(o[f])) && Number(o[f]) > 0, file + ' ' + f + ' must be positive');
    }
    assert.ok(Number(o.deposits) < Number(o.assets));
    assert.ok(Number(o.loans) < Number(o.assets));
    assert.strictEqual(o.status, 'Verified (Audited)');
  }
  assert.deepStrictEqual(years, expectedYears);
}
test('dachen.csv has valid schema and sane audited values', () => testBankCsv('dachen.csv', ['2024/25', '2025/26']));
test('wegagen.csv has valid schema and sane audited values', () => testBankCsv('wegagen.csv', ['2021/22', '2024/25', '2025/26']));
test('boa.csv has valid schema and sane audited values', () => testBankCsv('boa.csv', ['2024/25', '2025/26']));

console.log('\n' + passed + ' test groups passed');
