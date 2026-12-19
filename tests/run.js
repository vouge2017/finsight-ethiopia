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
const FileReader = function () {};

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

console.log('\n' + passed + ' test groups passed');
