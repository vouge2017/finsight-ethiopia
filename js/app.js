// =====================================================================
// 1. ILLUSTRATIVE SYNTHETIC DEMO DATASET (ALL AMOUNTS IN ETB MILLIONS)
//    Fictional institution names — NOT real audited Ethiopian bank data.
// =====================================================================
const STORAGE_KEY = "finsight_eth_demo_v1";
const STORAGE_MODE_KEY = "finsight_eth_mode_v1";
const THEME_KEY = "finsight_eth_theme_v1";

function buildDemoData() {
  const years = ["2020/21", "2021/22", "2022/23", "2023/24", "2024/25"];
  // Base 2020/21 + annual growth multipliers for realistic, consistent math
  const specs = [
    {
      name: "Apex State Bank", sector: "Commercial Bank", tier: "State-Owned Tier-1",
      assets:   [980000, 1140000, 1310000, 1490000, 1710000],
      deposits: [740000,  865000,  995000, 1135000, 1320000],
      loans:    [520000,  620000,  735000,  845000,  970000],
      equity:   [ 62000,   74000,   88000,  104000,  125000],
      nii:      [ 36000,   44000,   53000,   63000,   76000],
      nonii:    [ 14000,   16500,   19500,   23000,   28000],
      opex:     [ 26500,   31500,   37500,   44500,   52500],
      profit:   [ 16200,   19800,   23500,   27800,   34200],
      branches: [  1680,    1780,    1860,    1930,    1980],
      emp:      [ 36000,   37500,   39000,   40200,   41500],
      cust_k:   [ 31000,   35000,   39500,   43500,   47800],
      dig_k:    [  8500,   12800,   17600,   22900,   28700]
    },
    {
      name: "Highland Commercial Bank", sector: "Commercial Bank", tier: "Private Tier-1",
      assets:   [128000, 168000, 214000, 268000, 340000],
      deposits: [101000, 134000, 171000, 214000, 274000],
      loans:    [ 82000, 111000, 144000, 178000, 224000],
      equity:   [ 15200,  20400,  26800,  34500,  44800],
      nii:      [  7800,  10800,  14400,  18600,  24200],
      nonii:    [  3200,   4400,   5900,   7400,   9800],
      opex:     [  5300,   7100,   9400,  12200,  15600],
      profit:   [  3900,   5400,   7200,   9300,  12400],
      branches: [   560,    680,    790,    880,    950],
      emp:      [ 11500,  13800,  16000,  17900,  19400],
      cust_k:   [  4800,   6400,   8200,  10200,  12400],
      dig_k:    [  1400,   2500,   4100,   6000,   8300]
    },
    {
      name: "Horizon Commercial Bank", sector: "Commercial Bank", tier: "Private Tier-1",
      // Intentionally strong customer growth (~30%) but slower deposit growth (~16%) for a compelling demo!
      assets:   [102000, 126000, 152000, 181000, 211000],
      deposits: [ 80000,  99000, 120000, 142000, 165000],
      loans:    [ 64000,  81000,  99000, 117000, 136000],
      equity:   [ 12100,  15100,  18500,  22200,  26400],
      nii:      [  6100,   7600,   9400,  11200,  13200],
      nonii:    [  2500,   3100,   3800,   4500,   5300],
      opex:     [  4800,   6100,   7500,   9100,  10900],
      profit:   [  2500,   3100,   3800,   4400,   5100],
      branches: [   510,    620,    730,    830,    910],
      emp:      [  9800,  11600,  13400,  15000,  16400],
      cust_k:   [  3600,   4700,   6100,   7900,  10300],
      dig_k:    [   950,   1600,   2500,   3700,   5150]
    },
    {
      name: "Meridian Bank", sector: "Commercial Bank", tier: "Private Tier-1",
      assets:   [ 94000, 124000, 162000, 206000, 260000],
      deposits: [ 74000,  99000, 130000, 166000, 211000],
      loans:    [ 60000,  82000, 108000, 137000, 173000],
      equity:   [ 11000,  14600,  19400,  25100,  32500],
      nii:      [  5600,   7700,  10400,  13600,  17500],
      nonii:    [  2300,   3200,   4300,   5700,   7400],
      opex:     [  4100,   5600,   7400,   9600,  12200],
      profit:   [  2600,   3600,   4900,   6500,   8600],
      branches: [   470,    560,    650,    730,    790],
      emp:      [  8900,  10500,  12200,  13800,  15100],
      cust_k:   [  3900,   5100,   6500,   8000,   9600],
      dig_k:    [  1200,   2100,   3400,   4900,   6700]
    },
    {
      name: "Summit Corporate Bank", sector: "Commercial Bank", tier: "Private Corporate",
      // Lean branch footprint, very high deposit per branch & efficiency
      assets:   [ 31000,  40000,  52000,  66000,  84000],
      deposits: [ 23000,  30000,  39500,  50500,  65000],
      loans:    [ 18000,  24000,  31500,  40000,  51000],
      equity:   [  4600,   6100,   8000,  10400,  13600],
      nii:      [  1900,   2600,   3500,   4600,   6000],
      nonii:    [  1100,   1500,   2000,   2600,   3400],
      opex:     [  1250,   1680,   2200,   2850,   3650],
      profit:   [  1200,   1650,   2250,   2950,   3900],
      branches: [    68,     82,     98,    115,    130],
      emp:      [  1450,   1720,   2050,   2380,   2700],
      cust_k:   [   210,    280,    370,    470,    590],
      dig_k:    [   120,    180,    260,    350,    465]
    },
    {
      name: "Cedar Community Bank", sector: "Commercial Bank", tier: "Private Mid-Tier",
      assets:   [ 36000,  44000,  53000,  64000,  77000],
      deposits: [ 28000,  34500,  41500,  50000,  60500],
      loans:    [ 22500,  28000,  34000,  41000,  49500],
      equity:   [  4500,   5600,   6900,   8400,  10200],
      nii:      [  2200,   2750,   3400,   4150,   5100],
      nonii:    [   820,   1020,   1250,   1520,   1860],
      opex:     [  1750,   2180,   2680,   3250,   3950],
      profit:   [   840,   1060,   1310,   1620,   2010],
      branches: [   240,    285,    330,    370,    405],
      emp:      [  3400,   3950,   4500,   5050,   5500],
      cust_k:   [  1100,   1400,   1750,   2150,   2600],
      dig_k:    [   240,    390,    610,    900,   1280]
    },
    {
      name: "Savanna Microfinance", sector: "MFI", tier: "Deposit-Taking MFI",
      assets:   [ 11500,  14200,  17600,  21800,  27000],
      deposits: [  6800,   8600,  10900,  13800,  17500],
      loans:    [  8900,  11100,  13800,  17100,  21200],
      equity:   [  2900,   3600,   4500,   5600,   7000],
      nii:      [  1250,   1580,   1980,   2480,   3100],
      nonii:    [   260,    330,    420,    530,    680],
      opex:     [   820,   1030,   1280,   1590,   1960],
      profit:   [   460,    590,    760,    970,   1240],
      branches: [   190,    215,    240,    265,    290],
      emp:      [  2800,   3150,   3500,   3850,   4200],
      cust_k:   [  1350,   1620,   1940,   2300,   2720],
      dig_k:    [   140,    240,    410,    650,    980]
    },
    {
      name: "Harvest SACCO Coop Union", sector: "Coop Union", tier: "Rural/Urban SACCO Union",
      assets:   [  3200,   4100,   5200,   6600,  8400],
      deposits: [  2100,   2750,   3550,   4550,  5850],
      loans:    [  2350,   3050,   3900,   4950,  6300],
      equity:   [   820,   1060,   1360,   1740,  2220],
      nii:      [   310,    400,    515,    660,   845],
      nonii:    [    65,     85,    110,    140,   180],
      opex:     [   210,    270,    345,    440,   555],
      profit:   [   120,    155,    205,    265,   345],
      branches: [    42,     48,     55,     62,    70],
      emp:      [   420,    480,    545,    615,   690],
      cust_k:   [   320,    390,    475,    570,   685],
      dig_k:    [    18,     35,     62,    105,   165]
    }
  ];

  const rows = [];
  specs.forEach(s => {
    years.forEach((y, i) => {
      rows.push({
        name: s.name,
        sector: s.sector,
        tier: s.tier,
        year: y,
        assets: s.assets[i],
        deposits: s.deposits[i],
        loans: s.loans[i],
        equity: s.equity[i],
        nii: s.nii[i],
        nonii: s.nonii[i],
        opex: s.opex[i],
        net_profit: s.profit[i],
        branches: s.branches[i],
        employees: s.emp[i],
        customers_k: s.cust_k[i],
        digital_users_k: s.dig_k[i],
        source_title: `Synthetic Demo Dataset — ${s.name} (${y})`,
        source_page: "Illustrative Model (replace with audited report)",
        source_url: "",
        status: "Synthetic Demo"
      });
    });
  });
  return rows;
}

let RAW_DATA = [];
let DATA_MODE = "demo"; // 'demo' | 'verified' | 'custom'
let SELECTED_PEERS = new Set();

function verifiedDataset() {
  return (typeof globalThis !== "undefined" && globalThis.FINSIGHT_VERIFIED_DATASET) || null;
}

// Convert the canonical M2 dataset (long-format observations) into the wide
// records the views use. Per-field verification statuses are preserved on
// row.verification / row.observations so no estimate is hidden under a
// row-level label.
function buildRowsFromDataset(dataset) {
  const institutions = Object.fromEntries(dataset.institutions.map(i => [i.id, i]));
  const docs = Object.fromEntries(dataset.source_documents.map(d => [d.id, d]));
  const groups = {};
  dataset.observations.forEach(o => {
    const k = `${o.institution_id}|${o.fiscal_year}`;
    (groups[k] = groups[k] || []).push(o);
  });
  const rows = [];
  Object.entries(groups).forEach(([k, obs]) => {
    const parts = k.split("|");
    const inst = institutions[parts[0]];
    const fy = parts[1];
    const ownObs = obs.filter(o => !o.is_comparative);
    const primaryObs = ownObs.length ? ownObs : obs;
    const doc = docs[primaryObs[0].source_document_id];
    const conflictGroups = new Map();
    obs.filter(o => o.value !== null && o.value !== undefined).forEach(o => {
      if (!conflictGroups.has(o.metric)) conflictGroups.set(o.metric, []);
      conflictGroups.get(o.metric).push(o);
    });
    const conflicts = [...conflictGroups.entries()].filter(([, items]) => new Set(items.map(o => Number(o.value))).size > 1)
      .map(([metric, items]) => ({ metric, values: items.map(o => ({ value: o.value, source_document_id: o.source_document_id, pdf_page: o.pdf_page, is_comparative: !!o.is_comparative })) }));
    const conflictedMetrics = new Set(conflicts.map(c => c.metric));
    const val = m => {
      // Never select one side of an unresolved differing-source conflict for
      // dashboard calculations/rankings. Both original observations remain in
      // the row for transparent review; approved resolution is a separate task.
      if (conflictedMetrics.has(m)) return null;
      // Prefer the institution's own report; fall back to comparative columns
      // from other reports when the own report does not carry the metric.
      const o = obs.find(x => x.metric === m && !x.is_comparative) || obs.find(x => x.metric === m);
      return o ? o.value : null;
    };
    const verification = {};
    obs.forEach(o => { verification[o.metric] = o.verification_status; });
    const nii = val("nii");
    const totalOI = val("total_operating_income");
    const reportedNonii = val("nonii");
    const nonii = reportedNonii !== null ? reportedNonii
      : (totalOI !== null && nii !== null)
      ? Math.round((totalOI - nii) * 1000) / 1000
      : (val("fee_commission_income") !== null && val("other_income") !== null
          ? Math.round((val("fee_commission_income") + val("other_income")) * 1000) / 1000 : null);
    const statuses = new Set(primaryObs.map(o => o.verification_status));
    rows.push({
      name: inst.name, sector: inst.sector, tier: inst.tier, year: fy,
      assets: val("assets"), deposits: val("deposits"), loans: val("net_loans"), equity: val("equity"),
      nii, nonii, opex: val("opex"), net_profit: val("net_profit"),
      branches: val("branches"), employees: val("employees"),
      customers_k: val("customers_k"), digital_users_k: val("digital_users_k"),
      liabilities: val("liabilities"),
      total_operating_income: totalOI,
      fee_commission_income: val("fee_commission_income"),
      fx_trading_income: val("fx_trading_income"),
      other_income: val("other_income"),
      gross_loans: val("gross_loans"), net_loans: val("net_loans"),
      source_title: doc.title, source_url: doc.url,
      source_page: [...new Set(primaryObs.map(o => `${o.statement_or_section} p.${o.printed_page} (PDF p.${o.pdf_page})`))].join("; "),
      status: statuses.size === 1 && statuses.has("verified_audited") ? "Verified (Audited)" : "Mixed — field statuses in citation",
      verification, observations: obs, financial_conflicts: conflicts
    });
  });
  return rows.sort((a, b) => a.name.localeCompare(b.name) || a.year.localeCompare(b.year));
}

function loadData() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    const mode = localStorage.getItem(STORAGE_MODE_KEY);
    if (saved) {
      const parsed = JSON.parse(saved);
      if (Array.isArray(parsed) && parsed.length > 0) {
        RAW_DATA = parsed;
        DATA_MODE = mode || "custom";
        return;
      }
    }
  } catch (e) {}
  const ds = verifiedDataset();
  if (ds) {
    RAW_DATA = buildRowsFromDataset(ds);
    DATA_MODE = "verified";
  } else {
    RAW_DATA = buildDemoData();
    DATA_MODE = "demo";
  }
}

function setDataMode(mode) {
  if (mode === "verified") {
    const ds = verifiedDataset();
    if (!ds) { alert("Verified dataset is not loaded."); return; }
    RAW_DATA = buildRowsFromDataset(ds);
    DATA_MODE = "verified";
  } else {
    RAW_DATA = buildDemoData();
    DATA_MODE = "demo";
  }
  SELECTED_PEERS.clear();
  const sel = document.getElementById("dataModeToggle");
  if (sel) sel.value = DATA_MODE;
  updateBanner();
  populateSelectors();
  renderActiveView(getActiveView());
  renderRegistry();
}

function saveData(mode) {
  DATA_MODE = mode;
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(RAW_DATA));
    localStorage.setItem(STORAGE_MODE_KEY, DATA_MODE);
    updateBanner();
    return true;
  } catch (e) {
    updateBanner();
    return false;
  }
}

function updateBanner() {
  const b = document.getElementById("dataBanner");
  const sel = document.getElementById("dataModeToggle");
  if (sel && (DATA_MODE === "verified" || DATA_MODE === "demo")) sel.value = DATA_MODE;
  if (DATA_MODE === "custom") {
    b.className = "banner custom";
    const verified = RAW_DATA.filter(r => r.status && r.status.includes("Verified")).length;
    b.innerHTML = `<div><strong>CUSTOM DATASET ACTIVE:</strong> ${RAW_DATA.length} records loaded (${verified} marked Verified). Saved locally in your browser.</div><div><button class="link-btn" onclick="switchView('data')">Manage data &amp; citations →</button></div>`;
  } else if (DATA_MODE === "verified") {
    const ds = verifiedDataset();
    const counts = { verified_audited: 0, verified_narrative: 0, derived_estimated: 0, extracted_pending_review: 0 };
    if (ds) ds.observations.forEach(o => { if (counts[o.verification_status] !== undefined) counts[o.verification_status]++; });
    const instCount = new Set(RAW_DATA.map(r => r.name)).size;
    const lastUpdated = ds && ds.meta && ds.meta.last_updated ? ds.meta.last_updated : "n/a";
    b.className = "banner custom";
    b.innerHTML = `<div><strong>VERIFIED ETHIOPIAN DATA ACTIVE:</strong> ${instCount} institutions · ${RAW_DATA.length} institution-year records · Last updated: ${esc(lastUpdated)} · field-level trust: <span style="color:var(--accent)">✓ ${counts.verified_audited} audited</span> · <span style="color:var(--blue)">${counts.verified_narrative} narrative</span> · <span style="color:var(--amber)">${counts.derived_estimated} derived/approx</span>. Click [Src] or any indicator for page-level citations, formulas &amp; inputs.</div><div><button class="link-btn" onclick="switchView('data')">Data center →</button></div>`;
  } else {
    b.className = "banner";
    b.innerHTML = `<div><strong>DEMO MODE · ILLUSTRATIVE DATA:</strong> Pre-loaded figures use fictional sample institutions (ETB) to demonstrate capabilities — <u>not</u> audited Ethiopian bank numbers.</div><div><button class="link-btn" onclick="switchView('data')">Import verified NBE / bank CSV &amp; citations →</button></div>`;
  }
}

// =====================================================================
// 2. HELPERS, FORMATTING & RATIO ENGINE
// =====================================================================
function esc(str) {
  return String(str ?? "").replace(/[&<>"']/g, m => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[m]));
}

function jsStr(s) {
  return String(s ?? "")
    .replace(/\\/g, "\\\\")
    .replace(/'/g, "\\'")
    .replace(/\r/g, "\\r")
    .replace(/\n/g, "\\n");
}

function inlineArg(s) {
  return esc(jsStr(s));
}

function safeUrl(u) {
  const s = String(u ?? "").trim();
  return /^https?:\/\//i.test(s) ? s : "";
}

function fmtETB(millions, compact = true) {
  if (millions === null || millions === undefined || isNaN(millions)) return "—";
  const abs = Math.abs(millions);
  const sign = millions < 0 ? "-" : "";
  if (compact) {
    if (abs >= 1_000_000) return `${sign}ETB ${(abs / 1_000_000).toFixed(2)}T`;
    if (abs >= 1_000) return `${sign}ETB ${(abs / 1_000).toFixed(1)}B`;
    return `${sign}ETB ${abs.toFixed(0)}M`;
  }
  return `${sign}ETB ${abs.toLocaleString(undefined, { maximumFractionDigits: 1 })}M`;
}

function fmtNum(n, dec = 0) {
  if (n === null || n === undefined || isNaN(n)) return "—";
  return Number(n).toLocaleString(undefined, { minimumFractionDigits: dec, maximumFractionDigits: dec });
}

function fmtPct(n, dec = 1, showPlus = false) {
  if (n === null || n === undefined || isNaN(n)) return "—";
  const p = showPlus && n > 0 ? "+" : "";
  return `${p}${n.toFixed(dec)}%`;
}

function getYears() {
  return [...new Set(RAW_DATA.map(r => r.year))].sort((a, b) => String(a).localeCompare(String(b), undefined, { numeric: true }));
}

function getPrevYear(year) {
  const ys = getYears();
  const idx = ys.indexOf(year);
  return idx > 0 ? ys[idx - 1] : null;
}

function getInstitutions(sector = "ALL") {
  const set = new Set();
  RAW_DATA.forEach(r => { if (sector === "ALL" || r.sector === sector) set.add(r.name); });
  return [...set].sort();
}

function nOrNull(v) {
  if (v === null || v === undefined || v === "") return null;
  const n = Number(v);
  return Number.isFinite(n) ? n : null;
}

function analytics() {
  return (typeof globalThis !== "undefined") ? globalThis.FinSightAnalytics : null;
}

function enrich(row) {
  const A = analytics();
  const prevY = getPrevYear(row.year);
  const prev = prevY ? RAW_DATA.find(r => r.name === row.name && r.year === prevY) : null;
  const cur = k => nOrNull(row[k]);
  const prv = k => (prev ? nOrNull(prev[k]) : null);
  const avgAssetsResult = annualAverageBalance(cur("assets"), prv("assets"), row.year, prevY, !!prev);
  const avgEquityResult = annualAverageBalance(cur("equity"), prv("equity"), row.year, prevY, !!prev);
  const avgAssets = avgAssetsResult.value;
  const avgEquity = avgEquityResult.value;
  const nii = cur("nii"), nonii = cur("nonii");
  const reportedOpInc = cur("total_operating_income");
  // Missing income components are unknown, not zero. Use both components when
  // available; otherwise fall back only to a complete reported operating total.
  const opInc = (nii !== null && nonii !== null) ? nii + nonii : reportedOpInc;
  const pct = (n, d) => (n === null || d === null || d <= 0) ? null : (n / d) * 100;
  const growthFor = (metric, key) => {
    if (!prev) return { value: null, cagr: null, years_span: null };
    if (A) {
      const g = A.growth(metric, cur(key), prv(key), row.year, prevY);
      return { value: g.value, cagr: g.cagr, years_span: g.years_span };
    }
    const c = cur(key), p = prv(key);
    return { value: (c !== null && p !== null && p > 0) ? ((c - p) / p) * 100 : null, cagr: null, years_span: null };
  };
  const depG = growthFor("deposits", "deposits");
  const assetG = growthFor("assets", "assets");
  const loanG = growthFor("loans", "loans");
  const profitG = growthFor("net_profit", "net_profit");
  const custG = growthFor("customers_k", "customers_k");
  const div = (n, d, mul) => (n === null || d === null || d <= 0) ? null : (n / d) * (mul || 1);
  return {
    ...row,
    op_income: opInc,
    roa: pct(cur("net_profit"), avgAssets),
    roe: pct(cur("net_profit"), avgEquity),
    roa_roe_warnings: [...new Set([...avgAssetsResult.warnings, ...avgEquityResult.warnings])],
    cti: pct(cur("opex"), opInc),
    ldr: pct(cur("loans"), cur("deposits")),
    dep_per_branch: div(cur("deposits"), cur("branches")),
    dep_per_emp: div(cur("deposits"), cur("employees")),
    dep_per_cust: div(cur("deposits"), cur("customers_k"), 1000), // ETB
    digital_pen: pct(cur("digital_users_k"), cur("customers_k")),
    dep_growth: depG.value, asset_growth: assetG.value, loan_growth: loanG.value,
    profit_growth: profitG.value, cust_growth: custG.value,
    dep_cagr: depG.cagr, asset_cagr: assetG.cagr, loan_cagr: loanG.cagr,
    profit_cagr: profitG.cagr, cust_cagr: custG.cagr,
    years_span: depG.years_span,
    prev_deposits: prev ? prv("deposits") : null
  };
}

function getFilteredRows(year, sector = "ALL") {
  return RAW_DATA
    .filter(r => r.year === year && (sector === "ALL" || r.sector === sector))
    .map(enrich);
}

function avgOf(arr, key) {
  const vals = arr.map(x => x[key]).filter(v => v !== null && v !== undefined && !isNaN(v));
  if (!vals.length) return null;
  return vals.reduce((a, b) => a + b, 0) / vals.length;
}

function sumOf(arr, key) {
  return arr.reduce((a, b) => a + (Number(b[key]) || 0), 0);
}

function srcLink(name, year) {
  return `<span class="src-tag" onclick="openCitation('${inlineArg(name)}', '${inlineArg(year)}')" title="View source citation">[Src]</span>`;
}

// =====================================================================
// 3. ZERO-DEPENDENCY INTERACTIVE SVG CHARTS
// =====================================================================
const tip = document.getElementById("tooltip");
function showTip(e, html) {
  tip.innerHTML = html;
  tip.style.display = "block";
  const t = e.changedTouches && e.changedTouches[0] ? e.changedTouches[0] : e;
  const x = Math.min(window.innerWidth - 250, t.clientX + 12);
  const y = Math.max(10, t.clientY - 36);
  tip.style.left = x + "px";
  tip.style.top = y + "px";
}
function hideTip() { tip.style.display = "none"; }
document.addEventListener("touchstart", e => {
  if (!e.target || !e.target.closest || !e.target.closest("svg")) hideTip();
});

function renderLineChart(containerId, labels, seriesList, yFormatter) {
  const el = document.getElementById(containerId);
  if (!labels.length || !seriesList.length) { el.innerHTML = `<p class="muted small">No data to display.</p>`; return; }
  const W = 620, H = 250, pad = { t: 22, r: 22, b: 34, l: 74 };
  const iw = W - pad.l - pad.r, ih = H - pad.t - pad.b;

  const allVals = seriesList.flatMap(s => s.values).filter(v => v !== null && !isNaN(v));
  if (!allVals.length) { el.innerHTML = `<p class="muted small">Not enough historical data for a trend.</p>`; return; }
  let minV = Math.min(0, ...allVals);
  let maxV = Math.max(...allVals) * 1.12;
  if (maxV === minV) maxV = minV + 1;

  const xPos = i => pad.l + (labels.length === 1 ? iw / 2 : (i / (labels.length - 1)) * iw);
  const yPos = v => pad.t + ih - ((v - minV) / (maxV - minV)) * ih;

  let svg = `<svg viewBox="0 0 ${W} ${H}">`;
  // Gridlines
  for (let g = 0; g <= 4; g++) {
    const val = minV + ((maxV - minV) * g) / 4;
    const y = yPos(val);
    svg += `<line x1="${pad.l}" y1="${y}" x2="${W - pad.r}" y2="${y}" stroke="var(--grid)" stroke-width="1"/>`;
    svg += `<text x="${pad.l - 8}" y="${y + 4}" text-anchor="end" font-size="10.5" fill="var(--muted)">${esc(yFormatter(val))}</text>`;
  }
  // X labels
  labels.forEach((lbl, i) => {
    svg += `<text x="${xPos(i)}" y="${H - 10}" text-anchor="middle" font-size="11" fill="var(--muted)">${esc(lbl)}</text>`;
  });

  // Series
  seriesList.forEach(s => {
    const pts = [];
    s.values.forEach((v, i) => { if (v !== null && !isNaN(v)) pts.push({ x: xPos(i), y: yPos(v), v, lbl: labels[i] }); });
    if (pts.length > 1) {
      const d = pts.map((p, idx) => `${idx === 0 ? "M" : "L"}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
      if (s.area) {
        const areaD = `${d} L${pts[pts.length - 1].x.toFixed(1)},${yPos(minV).toFixed(1)} L${pts[0].x.toFixed(1)},${yPos(minV).toFixed(1)} Z`;
        svg += `<path d="${areaD}" fill="${s.color}" fill-opacity="0.12"/>`;
      }
      svg += `<path d="${d}" fill="none" stroke="${s.color}" stroke-width="2.6" ${s.dash ? 'stroke-dasharray="5,4"' : ""} stroke-linecap="round" stroke-linejoin="round"/>`;
    }
    pts.forEach(p => {
      const html = `<strong>${esc(s.name)}</strong><br>${esc(p.lbl)}: ${esc(yFormatter(p.v))}`;
      svg += `<circle cx="${p.x}" cy="${p.y}" r="4.5" fill="${s.color}" stroke="var(--bg-elev)" stroke-width="2" style="cursor:pointer" onmousemove="showTip(event, '${inlineArg(html)}')" ontouchstart="showTip(event, '${inlineArg(html)}')" onmouseleave="hideTip()"><title>${esc(s.name)} — ${esc(p.lbl)}: ${esc(yFormatter(p.v))}</title></circle>`;
    });
  });

  // Legend
  if (seriesList.length > 1) {
    let lx = pad.l;
    seriesList.forEach(s => {
      svg += `<rect x="${lx}" y="4" width="12" height="4" rx="2" fill="${s.color}"/>`;
      svg += `<text x="${lx + 16}" y="10" font-size="10.5" fill="var(--muted)">${esc(s.name)}</text>`;
      lx += s.name.length * 6.5 + 34;
    });
  }
  svg += `</svg>`;
  el.innerHTML = svg;
}

function renderHBarChart(containerId, items, valFormatter) {
  // items: [{ label, value, color, sub }]
  const el = document.getElementById(containerId);
  // Null values are never plotted as zero bars.
  items = items.filter(i => nOrNull(i.value) !== null);
  if (!items.length) { el.innerHTML = `<p class="muted small">No data to display.</p>`; return; }
  const rowH = 30, pad = { t: 6, r: 95, b: 8, l: 158 };
  const W = 520, H = pad.t + pad.b + items.length * rowH;
  const iw = W - pad.l - pad.r;
  const values = items.map(i => Number(i.value) || 0);
  const minV = Math.min(0, ...values);
  const maxV = Math.max(0, ...values);
  const span = (maxV - minV) || 1;
  const xZero = pad.l + ((0 - minV) / span) * iw;
  const xVal = v => pad.l + ((v - minV) / span) * iw;

  let svg = `<svg viewBox="0 0 ${W} ${H}" role="img">`;
  if (minV < 0) {
    svg += `<line class="zero-axis" x1="${xZero.toFixed(1)}" y1="${pad.t}" x2="${xZero.toFixed(1)}" y2="${H - pad.b}" stroke="var(--muted)" stroke-width="1"/>`;
  }
  items.forEach((it, idx) => {
    const y = pad.t + idx * rowH;
    const v = values[idx];
    const xEnd = xVal(v);
    const x = Math.min(xZero, xEnd);
    const bw = Math.max(2, Math.abs(xEnd - xZero));
    const shortLbl = it.label.length > 22 ? it.label.slice(0, 21) + "…" : it.label;
    const html = `<strong>${esc(it.label)}</strong><br>${esc(valFormatter(v))}${it.sub ? `<br><span style="color:#94a3b8">${esc(it.sub)}</span>` : ""}`;
    const tipHandler = `onmousemove="showTip(event, '${inlineArg(html)}')" ontouchstart="showTip(event, '${inlineArg(html)}')" onmouseleave="hideTip()"`;
    svg += `<text x="${pad.l - 8}" y="${y + 18}" text-anchor="end" font-size="11" fill="var(--text)">${esc(shortLbl)}</text>`;
    svg += `<rect x="${pad.l}" y="${y + 6}" width="${iw}" height="16" rx="4" fill="var(--bg-soft)"/>`;
    svg += `<rect x="${x.toFixed(1)}" y="${y + 6}" width="${bw.toFixed(1)}" height="16" rx="4" fill="${it.color || 'var(--accent)'}" style="cursor:pointer" ${tipHandler}><title>${esc(it.label)}: ${esc(valFormatter(v))}</title></rect>`;
    const labelX = v >= 0 ? xEnd + 6 : xEnd - 6;
    svg += `<text x="${labelX.toFixed(1)}" y="${y + 18}" text-anchor="${v >= 0 ? "start" : "end"}" font-size="10.5" font-weight="600" fill="var(--muted)">${esc(valFormatter(v))}</text>`;
  });
  svg += `</svg>`;
  el.innerHTML = svg;
}

// =====================================================================
// 4. NAVIGATION & GLOBAL CONTROLS
// =====================================================================
const VIEW_META = {
  dashboard: ["Executive Dashboard", "Covered-institution overview, multi-year trends, and automated performance signals"],
  compare:   ["Compare & Benchmark", "Side-by-side peer analysis, ratio benchmarking, and automated gap explanations"],
  deposits:  ["Deposit Intelligence", "Retail deposit growth, branch & customer productivity, and benchmark gap sizing"],
  simulator: ["Deposit Decision Workflow", "DEC-001: Diagnose, test hypotheses, simulate scenarios, plan actions, and evaluate impact"],
  research:  ["Ask FinSight & Reports", "Source-linked research Q&A and printable executive briefings"],
  data:      ["Data Center & Citations", "Import verified NBE, bank, MFI, or cooperative union CSVs and audit citations"]
};

function switchView(view) {
  document.querySelectorAll(".view").forEach(v => v.classList.remove("active"));
  document.getElementById("view-" + view).classList.add("active");
  document.querySelectorAll(".nav-btn").forEach(b => b.classList.toggle("active", b.dataset.view === view));
  document.getElementById("topTitle").textContent = VIEW_META[view][0];
  document.getElementById("topSub").textContent = VIEW_META[view][1];
  renderActiveView(view);
}

function getActiveView() {
  const btn = document.querySelector(".nav-btn.active");
  return btn ? btn.dataset.view : "dashboard";
}

function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  document.getElementById("themeBtn").textContent = theme === "dark" ? "☀ Light" : "☾ Dark";
}

function toggleTheme() {
  const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
  applyTheme(next);
  try { localStorage.setItem(THEME_KEY, next); } catch (e) {}
}

function populateSelectors() {
  const years = getYears();
  const ySel = document.getElementById("globalYear");
  const curY = ySel.value;
  ySel.innerHTML = years.map(y => `<option value="${esc(y)}">${esc(y)}</option>`).join("");
  ySel.value = years.includes(curY) ? curY : years[years.length - 1];

  const insts = getInstitutions("ALL");
  const defaultFocus = insts.includes("Horizon Commercial Bank") ? "Horizon Commercial Bank" : insts[0];

  ["cmpFocus", "depFocus", "repInst"].forEach(id => {
    const s = document.getElementById(id);
    const prev = s.value;
    s.innerHTML = insts.map(n => `<option value="${esc(n)}">${esc(n)}</option>`).join("");
    s.value = insts.includes(prev) ? prev : defaultFocus;
  });

  const simSel = document.getElementById("simPreset");
  const simPrev = simSel.value;
  simSel.innerHTML = `<option value="">Load opening balance from…</option>` +
    insts.map(n => `<option value="${esc(n)}">${esc(n)}</option>`).join("");
  simSel.value = insts.includes(simPrev) ? simPrev : "";

  // Default peers: private commercial banks if available
  if (SELECTED_PEERS.size === 0) {
    const defaults = ["Highland Commercial Bank", "Meridian Bank", "Summit Corporate Bank", "Cedar Community Bank"];
    defaults.forEach(d => { if (insts.includes(d)) SELECTED_PEERS.add(d); });
    if (SELECTED_PEERS.size === 0) insts.slice(0, 4).forEach(d => SELECTED_PEERS.add(d));
  } else {
    [...SELECTED_PEERS].forEach(p => { if (!insts.includes(p)) SELECTED_PEERS.delete(p); });
  }
}

function onGlobalFilterChange() {
  renderActiveView(getActiveView());
}

function renderActiveView(v) {
  if (v === "dashboard") renderDashboard();
  if (v === "compare") renderCompare();
  if (v === "deposits") renderDeposits();
  if (v === "simulator") renderSimulator();
  if (v === "research") renderReport();
  if (v === "data") renderRegistry();
}

// =====================================================================
// 5. VIEW 1: EXECUTIVE DASHBOARD
// =====================================================================
function renderDashboard() {
  const year = document.getElementById("globalYear").value;
  const sector = document.getElementById("globalSector").value;
  const prevY = getPrevYear(year);
  const rows = getFilteredRows(year, sector);
  const prevRows = prevY ? getFilteredRows(prevY, sector) : [];

  // A compact, evidence-aware readout: directional signals are explicitly not advice.
  const brief = document.getElementById("executiveBrief");
  if (brief) {
    const movements = rows.filter(r => r.dep_growth !== null && Number.isFinite(r.dep_growth))
      .sort((a, b) => b.dep_growth - a.dep_growth);
    const top = movements[0];
    const bottom = movements[movements.length - 1];
    const coverageText = rows.length
      ? `${rows.length} institution${rows.length === 1 ? "" : "s"} in scope for ${esc(year)}${prevY ? `; ${prevRows.length} in comparison year ${esc(prevY)}` : "; no prior-year comparison"}.`
      : `No records match the selected year and sector.`;
    const highlights = [];
    if (top) highlights.push(`<strong>Deposit growth leader:</strong> ${esc(top.name)} (${fmtPct(top.dep_growth)}).`);
    if (bottom && bottom !== top) highlights.push(`<strong>Lowest reported growth:</strong> ${esc(bottom.name)} (${fmtPct(bottom.dep_growth)}).`);
    if (!highlights.length) highlights.push(`Deposit growth comparison is unavailable for this selection.`);
    brief.innerHTML = `<div class="brief-heading"><div><span class="eyebrow">EXECUTIVE BRIEF · ${esc(year)}</span><h2>What merits attention</h2></div><span class="pill blue">Directional, not advice</span></div><p class="brief-scope">${coverageText}</p><div class="brief-highlights">${highlights.map(h => `<div>${h}</div>`).join("")}</div><p class="brief-caveat">Interpret movements alongside source coverage, verification status, and institution-specific context below.</p>`;
  }

  const kpiDef = [
    { label: "Total Deposits", key: "deposits" },
    { label: "Total Assets", key: "assets" },
    { label: "Loans & Advances", key: "loans" },
    { label: "Net Profit", key: "net_profit" }
  ];

  document.getElementById("dashKpis").innerHTML = kpiDef.map(k => {
    const cur = sumOf(rows, k.key);
    const prv = sumOf(prevRows, k.key);
    const g = prv > 0 ? ((cur - prv) / prv) * 100 : null;
    const pill = g === null ? `<span class="pill gray">Base year</span>` :
      `<span class="pill ${g >= 0 ? "green" : "red"}">${g >= 0 ? "↑" : "↓"} ${fmtPct(Math.abs(g))} YoY</span>`;
    return `<div class="card">
      <div class="kpi-label">${k.label} (${esc(year)})</div>
      <div class="kpi-val">${fmtETB(cur)}</div>
      <div class="kpi-meta">${pill}<span>${rows.length} institutions</span></div>
    </div>`;
  }).join("");

  const coverageEl = document.getElementById("coverageConfidence");
  if (coverageEl) {
    const coreMetrics = ["assets", "deposits", "loans", "net_profit"];
    const expected = rows.length * coreMetrics.length;
    const present = rows.reduce((n, r) => n + coreMetrics.filter(m => r[m] !== null && r[m] !== undefined && Number.isFinite(Number(r[m]))).length, 0);
    const audited = rows.reduce((n, r) => n + coreMetrics.filter(m => r.verification && r.verification[m] === "verified_audited").length, 0);
    const estimated = rows.reduce((n, r) => n + coreMetrics.filter(m => r.verification && ["derived_estimated", "extracted_pending_review"].includes(r.verification[m])).length, 0);
    const completeness = expected ? Math.round(present / expected * 100) : 0;
    const auditedPct = expected ? Math.round(audited / expected * 100) : 0;
    const dataLabel = DATA_MODE === "demo" ? "Synthetic demo" : (DATA_MODE === "verified" ? "Verified dataset" : "Custom import");
    const confidenceNote = DATA_MODE === "demo"
      ? "Illustrative data only — not real institution performance."
      : `${auditedPct}% of core metric slots are field-level audited; ${estimated} are estimated or pending review. Remaining populated fields may have other verification statuses.`;
    coverageEl.innerHTML = `<div class="coverage-head"><div><span class="eyebrow">COVERAGE &amp; CONFIDENCE</span><h2>${esc(dataLabel)} · ${esc(sector === "ALL" ? "All sectors" : sector)}</h2></div><span class="pill ${DATA_MODE === "demo" ? "amber" : (completeness >= 80 ? "green" : "amber")}">${DATA_MODE === "demo" ? "Illustrative" : `${completeness}% core-field completeness`}</span></div><div class="coverage-stats"><div><strong>${rows.length}</strong><span>institutions in selected year</span></div><div><strong>${prevRows.length}</strong><span>institutions in prior-year comparison</span></div><div><strong>${present}/${expected}</strong><span>core metric values present</span></div>${DATA_MODE !== "demo" ? `<div><strong>${auditedPct}%</strong><span>core values explicitly audited</span></div>` : ""}</div><p class="coverage-note">${esc(confidenceNote)} Coverage refers only to institutions in this dataset, not the whole market. “Audited” is a source status, not an independent assurance opinion by FinSight.</p>`;
  }

  const avgROA = avgOf(rows, "roa");
  const avgROE = avgOf(rows, "roe");
  const avgCTI = avgOf(rows, "cti");
  const avgLDR = avgOf(rows, "ldr");
  document.getElementById("dashRatios").innerHTML = [
    ["Avg. ROA (simple)", fmtPct(avgROA, 2), "Using avg. assets"],
    ["Avg. ROE (simple)", fmtPct(avgROE, 1), "Using avg. equity"],
    ["Avg. Cost-to-Income", fmtPct(avgCTI, 1), "Lower is more efficient"],
    ["Avg. Loan-to-Deposit", fmtPct(avgLDR, 1), `${fmtNum(sumOf(rows, "branches"))} total branches`]
  ].map(([l, v, s]) => `<div class="card" style="padding:12px 16px;">
    <div class="kpi-label">${l}</div>
    <div style="font-size:19px;font-weight:700;margin:2px 0;">${v}</div>
    <div class="small muted">${s}</div>
  </div>`).join("");

  // Trend chart
  const tMetric = document.getElementById("trendMetric").value;
  const years = getYears();
  const tVals = years.map(y => sumOf(getFilteredRows(y, sector), tMetric));
  renderLineChart("dashTrendChart", years, [
    { name: tMetric.replace("_", " ").toUpperCase(), values: tVals, color: "var(--accent)", area: true }
  ], v => fmtETB(v));

  // Ranking chart
  const rMetric = document.getElementById("rankMetric").value;
  const isPct = ["roa", "dep_growth"].includes(rMetric);
  const sorted = [...rows].filter(r => r[rMetric] !== null && !isNaN(r[rMetric]))
    .sort((a, b) => b[rMetric] - a[rMetric]).slice(0, 8);
  const totalForShare = ["deposits", "assets", "net_profit"].includes(rMetric) ? sumOf(rows, rMetric) : 0;
  const colors = ["var(--accent)", "var(--blue)", "var(--purple)", "var(--amber)", "#14b8a6", "#60a5fa", "#818cf8", "#94a3b8"];
  renderHBarChart("dashRankChart", sorted.map((r, i) => ({
    label: r.name,
    value: r[rMetric],
    color: colors[i % colors.length],
    sub: totalForShare > 0 ? `${((r[rMetric] / totalForShare) * 100).toFixed(1)}% of covered group` : r.sector
  })), v => isPct ? fmtPct(v, rMetric === "roa" ? 2 : 1) : (rMetric === "dep_per_branch" ? `ETB ${fmtNum(v, 0)}M` : fmtETB(v)));

  // Signals
  document.getElementById("sigYearLabel").textContent = year;
  const sigs = [];
  if (rows.length) {
    const byDepG = [...rows].filter(r => r.dep_growth !== null).sort((a, b) => b.dep_growth - a.dep_growth);
    if (byDepG.length) {
      sigs.push({ cls: "", title: "Fastest Deposit Growth", body: `<strong>${esc(byDepG[0].name)}</strong> grew deposits by <strong>${fmtPct(byDepG[0].dep_growth)}</strong> YoY (${fmtETB(byDepG[0].deposits)}). ${srcLink(byDepG[0].name, year)}` });
    }
    const byDPB = [...rows].filter(r => r.dep_per_branch !== null).sort((a, b) => b.dep_per_branch - a.dep_per_branch);
    if (byDPB.length) {
      sigs.push({ cls: "blue", title: "Highest Branch Productivity", body: `<strong>${esc(byDPB[0].name)}</strong> averages <strong>ETB ${fmtNum(byDPB[0].dep_per_branch, 0)}M</strong> in deposits per branch across ${fmtNum(byDPB[0].branches)} branches. ${srcLink(byDPB[0].name, year)}` });
    }
    const byCTI = [...rows].filter(r => r.cti !== null).sort((a, b) => a.cti - b.cti);
    if (byCTI.length) {
      sigs.push({ cls: "", title: "Strongest Cost Efficiency", body: `<strong>${esc(byCTI[0].name)}</strong> recorded the lowest cost-to-income ratio at <strong>${fmtPct(byCTI[0].cti)}</strong> (group avg: ${fmtPct(avgCTI)}).` });
    }
    const lagging = rows
      .filter(r => r.cust_growth !== null && r.dep_growth !== null && (r.cust_growth - r.dep_growth) > 8)
      .sort((a, b) => (b.cust_growth - b.dep_growth) - (a.cust_growth - a.dep_growth));
    if (lagging.length) {
      const lag = lagging[0];
      sigs.push({ cls: "amber", title: "Activation Watch: Accounts Outpacing Balances", body: `<strong>${esc(lag.name)}</strong> grew customers by <strong>${fmtPct(lag.cust_growth)}</strong> but deposits by only <strong>${fmtPct(lag.dep_growth)}</strong>. Worth investigating account activation and primary-bank retention.` });
    }
  }
  document.getElementById("dashSignals").innerHTML = sigs.length
    ? sigs.map(s => `<div class="callout ${s.cls}"><h4>${s.title}</h4><div class="small">${s.body}</div></div>`).join("")
    : `<p class="muted small">No records match the current filter.</p>`;

  // Snapshot table
  const tblRows = [...rows].sort((a, b) => b.deposits - a.deposits);
  document.getElementById("dashTable").innerHTML = `<table>
    <thead><tr><th>Institution</th><th>Sector</th><th class="num">Deposits</th><th class="num">YoY</th><th class="num">ROA</th><th class="num">CTI</th></tr></thead>
    <tbody>${tblRows.map(r => `<tr>
      <td><strong>${esc(r.name)}</strong>${srcLink(r.name, year)}</td>
      <td><span class="pill gray">${esc(r.sector)}</span></td>
      <td class="num">${fmtETB(r.deposits)}</td>
      <td class="num">${fmtPct(r.dep_growth, 1, true)}</td>
      <td class="num">${fmtPct(r.roa, 2)}</td>
      <td class="num">${fmtPct(r.cti, 1)}</td>
    </tr>`).join("")}</tbody>
  </table>`;
}

// =====================================================================
// 6. VIEW 2: COMPARE & BENCHMARK
// =====================================================================
function togglePeer(name) {
  if (SELECTED_PEERS.has(name)) SELECTED_PEERS.delete(name);
  else SELECTED_PEERS.add(name);
  renderCompare();
}

function renderCompare() {
  const year = document.getElementById("globalYear").value;
  const focusName = document.getElementById("cmpFocus").value;
  const allRows = getFilteredRows(year, "ALL");
  const insts = getInstitutions("ALL").filter(n => n !== focusName);

  document.getElementById("cmpPeerChips").innerHTML = insts.map(n =>
    `<button type="button" class="chip ${SELECTED_PEERS.has(n) ? "active" : ""}" onclick="togglePeer('${inlineArg(n)}')">${esc(n)}</button>`
  ).join("");

  const focus = allRows.find(r => r.name === focusName);
  const peers = allRows.filter(r => r.name !== focusName && SELECTED_PEERS.has(r.name));
  document.getElementById("cmpTableSub").textContent = `Fiscal Year ${year} · ${peers.length} peer(s) selected`;

  if (!focus) {
    document.getElementById("cmpTable").innerHTML = `<p class="muted small">No data for ${esc(focusName)} in ${esc(year)}.</p>`;
    return;
  }

  const metrics = [
    { label: "Total Deposits", key: "deposits", fmt: v => fmtETB(v), higherBetter: true },
    { label: "Deposit Growth (YoY)", key: "dep_growth", fmt: v => fmtPct(v, 1, true), higherBetter: true },
    { label: "Total Assets", key: "assets", fmt: v => fmtETB(v), higherBetter: true },
    { label: "Loans & Advances", key: "loans", fmt: v => fmtETB(v), higherBetter: true },
    { label: "Net Profit", key: "net_profit", fmt: v => fmtETB(v), higherBetter: true },
    { label: "ROA (avg. assets)", key: "roa", fmt: v => fmtPct(v, 2), higherBetter: true },
    { label: "ROE (avg. equity)", key: "roe", fmt: v => fmtPct(v, 1), higherBetter: true },
    { label: "Cost-to-Income", key: "cti", fmt: v => fmtPct(v, 1), higherBetter: false },
    { label: "Loan-to-Deposit", key: "ldr", fmt: v => fmtPct(v, 1), higherBetter: null },
    { label: "Branches", key: "branches", fmt: v => fmtNum(v), higherBetter: null },
    { label: "Deposit / Branch", key: "dep_per_branch", fmt: v => v == null ? "—" : `ETB ${fmtNum(v, 0)}M`, higherBetter: true },
    { label: "Deposit / Employee", key: "dep_per_emp", fmt: v => v == null ? "—" : `ETB ${fmtNum(v, 1)}M`, higherBetter: true },
    { label: "Avg Deposit / Customer", key: "dep_per_cust", fmt: v => v == null ? "—" : `ETB ${fmtNum(v, 0)}`, higherBetter: true },
    { label: "Customer Growth (YoY)", key: "cust_growth", fmt: v => fmtPct(v, 1, true), higherBetter: true },
    { label: "Digital Penetration", key: "digital_pen", fmt: v => fmtPct(v, 1), higherBetter: true }
  ];

  let html = `<table><thead><tr>
    <th>Indicator</th>
    <th class="num">${esc(focus.name)} ${srcLink(focus.name, year)}</th>
    ${peers.map(p => `<th class="num">${esc(p.name)}</th>`).join("")}
    <th class="num">Peer Avg</th>
    <th>Position</th>
  </tr></thead><tbody>`;

  metrics.forEach(m => {
    const fv = focus[m.key];
    const pa = avgOf(peers, m.key);
    let pos = `<span class="pill gray">—</span>`;
    if (fv !== null && pa !== null && m.higherBetter !== null && pa !== 0) {
      const diff = fv - pa;
      const good = m.higherBetter ? diff >= 0 : diff <= 0;
      const rel = Math.abs(diff / pa);
      if (rel < 0.03) pos = `<span class="pill blue">Near Avg</span>`;
      else pos = good ? `<span class="pill green">Above Peers</span>` : `<span class="pill amber">Below Peers</span>`;
    }
    // M3: Best/Worst in group highlight + coverage % per metric row
    const group = [focus, ...peers];
    const vals = group.map(r => nOrNull(r[m.key])).filter(v => v !== null);
    const coverage = group.length ? (vals.length / group.length) * 100 : 0;
    let bestName = null, worstName = null;
    if (m.higherBetter !== null && vals.length >= 2) {
      const bestVal = m.higherBetter ? Math.max(...vals) : Math.min(...vals);
      const worstVal = m.higherBetter ? Math.min(...vals) : Math.max(...vals);
      const bestRow = group.find(r => nOrNull(r[m.key]) === bestVal);
      const worstRow = group.find(r => nOrNull(r[m.key]) === worstVal);
      bestName = bestRow ? bestRow.name : null;
      worstName = worstRow && worstRow.name !== bestName ? worstRow.name : null;
    }
    const cell = (r, isFocus) => {
      let c = m.fmt(r[m.key]);
      if (bestName === r.name) c += ` <span class="pill green" title="Best in group">Best</span>`;
      if (worstName === r.name) c += ` <span class="pill red" title="Worst in group">Worst</span>`;
      return `<td class="num"${isFocus ? ' style="font-weight:700;color:var(--accent)"' : ""}>${c}</td>`;
    };
    html += `<tr>
      <td><strong class="src-tag" onclick="openCitation('${inlineArg(focus.name)}', '${inlineArg(year)}')" title="Citation, formula &amp; inputs">${m.label}</strong> <span class="small muted">· ${coverage.toFixed(0)}% cov</span></td>
      ${cell(focus, true)}
      ${peers.map(p => cell(p, false)).join("")}
      <td class="num">${m.fmt(pa)}</td>
      <td>${pos}</td>
    </tr>`;
  });
  html += `</tbody></table>`;
  document.getElementById("cmpTable").innerHTML = html;

  // Chart
  const cm = document.getElementById("cmpChartMetric").value;
  const cmObj = metrics.find(m => m.key === cm) || metrics[0];
  document.getElementById("cmpChartTitle").textContent = cmObj.label;
  const chartItems = [focus, ...peers].map(r => ({
    label: r.name,
    value: r[cm],
    color: r.name === focus.name ? "var(--accent)" : "var(--blue)"
  }));
  renderHBarChart("cmpChart", chartItems, cmObj.fmt);

  // Explain the gap
  const pDepG = avgOf(peers, "dep_growth");
  const pROA = avgOf(peers, "roa");
  const pCTI = avgOf(peers, "cti");
  const pDPB = avgOf(peers, "dep_per_branch");
  const bullets = [];
  if (peers.length === 0) {
    document.getElementById("cmpInsight").innerHTML = `<p class="muted small">Select at least one peer above to generate a comparative explanation.</p>`;
    return;
  }
  if (focus.dep_growth !== null && pDepG !== null) {
    const d = focus.dep_growth - pDepG;
    bullets.push(`<strong>Deposit momentum:</strong> ${esc(focus.name)} grew deposits by ${fmtPct(focus.dep_growth)}, which is <strong>${Math.abs(d).toFixed(1)} percentage points ${d >= 0 ? "above" : "below"}</strong> the selected peer average (${fmtPct(pDepG)}).`);
  }
  if (focus.cust_growth !== null && focus.dep_growth !== null && focus.cust_growth > focus.dep_growth + 5) {
    bullets.push(`<strong>Balance quality signal:</strong> Customer growth (${fmtPct(focus.cust_growth)}) is outpacing deposit growth (${fmtPct(focus.dep_growth)}), pointing to smaller average balances on new accounts or secondary-bank usage.`);
  }
  if (focus.dep_per_branch !== null && pDPB !== null) {
    bullets.push(`<strong>Branch productivity:</strong> ETB ${fmtNum(focus.dep_per_branch, 0)}M per branch vs. peer average of ETB ${fmtNum(pDPB, 0)}M. Check branch age, urban/rural mix, and corporate-vs-retail focus before drawing conclusions.`);
  }
  if (focus.roa !== null && pROA !== null && focus.cti !== null && pCTI !== null) {
    bullets.push(`<strong>Profitability &amp; efficiency:</strong> ROA is ${fmtPct(focus.roa, 2)} (peers: ${fmtPct(pROA, 2)}) and cost-to-income is ${fmtPct(focus.cti, 1)} (peers: ${fmtPct(pCTI, 1)}).`);
  }
  document.getElementById("cmpInsight").innerHTML = `<div class="callout"><ul>${bullets.map(b => `<li>${b}</li>`).join("")}</ul></div>`;
}

function exportCompareCSV() {
  const year = document.getElementById("globalYear").value;
  const focusName = document.getElementById("cmpFocus").value;
  const rows = getFilteredRows(year, "ALL").filter(r => r.name === focusName || SELECTED_PEERS.has(r.name));
  const cols = ["name","sector","year","deposits","dep_growth","assets","loans","net_profit","roa","roe","cti","ldr","branches","dep_per_branch","dep_per_cust","digital_pen","source_title","status"];
  downloadCSV(`finsight_compare_${year.replace("/","-")}.csv`, cols, rows);
}

// =====================================================================
// 7. VIEW 3: DEPOSIT INTELLIGENCE
// =====================================================================
function renderDeposits() {
  const year = document.getElementById("globalYear").value;
  const name = document.getElementById("depFocus").value;
  const all = getFilteredRows(year, "ALL");
  const focus = all.find(r => r.name === name);
  if (!focus) return;

  const peers = all.filter(r => r.name !== name && r.sector === focus.sector);
  const pDepG = avgOf(peers, "dep_growth");
  const pDPB = avgOf(peers, "dep_per_branch");
  const pDPC = avgOf(peers, "dep_per_cust");
  const pCustG = avgOf(peers, "cust_growth");

  document.getElementById("depKpis").innerHTML = [
    ["Deposit Growth (YoY)", fmtPct(focus.dep_growth, 1, true), `Sector peer avg: ${fmtPct(pDepG, 1)}`],
    ["Deposit / Branch", `ETB ${fmtNum(focus.dep_per_branch, 0)}M`, `Sector peer avg: ${pDPB ? "ETB " + fmtNum(pDPB, 0) + "M" : "—"}`],
    ["Avg Deposit / Customer", `ETB ${fmtNum(focus.dep_per_cust, 0)}`, `Sector peer avg: ${pDPC ? "ETB " + fmtNum(pDPC, 0) : "—"}`],
    ["Customer Growth (YoY)", fmtPct(focus.cust_growth, 1, true), `Sector peer avg: ${fmtPct(pCustG, 1)}`]
  ].map(([l, v, s]) => `<div class="card">
    <div class="kpi-label">${l}</div>
    <div class="kpi-val" style="font-size:22px;">${v}</div>
    <div class="small muted">${s}</div>
  </div>`).join("");

  // Trend vs peer avg
  const years = getYears().slice(1);
  const fVals = years.map(y => {
    const r = getFilteredRows(y, "ALL").find(x => x.name === name);
    return r ? r.dep_growth : null;
  });
  const pVals = years.map(y => {
    const ps = getFilteredRows(y, "ALL").filter(x => x.name !== name && x.sector === focus.sector);
    return avgOf(ps, "dep_growth");
  });
  renderLineChart("depTrendChart", years, [
    { name: focus.name, values: fVals, color: "var(--accent)", area: true },
    { name: `${focus.sector} Peer Avg`, values: pVals, color: "var(--amber)", dash: true }
  ], v => fmtPct(v, 1));

  // Gap sizing
  if (focus.prev_deposits && pDepG !== null) {
    const actual = focus.deposits;
    const atPeer = focus.prev_deposits * (1 + pDepG / 100);
    const atStretch = focus.prev_deposits * (1 + (pDepG + 5) / 100);
    const gap = atPeer - actual;
    document.getElementById("depGapBox").innerHTML = `
      <table>
        <tbody>
          <tr><td>Opening Deposits (prior year)</td><td class="num"><strong>${fmtETB(focus.prev_deposits)}</strong></td></tr>
          <tr><td>Actual Closing (${fmtPct(focus.dep_growth)})</td><td class="num"><strong>${fmtETB(actual)}</strong></td></tr>
          <tr><td>At Peer-Avg Growth (${fmtPct(pDepG)})</td><td class="num">${fmtETB(atPeer)}</td></tr>
          <tr><td>Stretch (+5 pp: ${fmtPct(pDepG + 5)})</td><td class="num">${fmtETB(atStretch)}</td></tr>
          <tr class="focus-row">
            <td><strong>${gap > 0 ? "Benchmark Gap (Below Peers)" : "Outperformance vs. Peers"}</strong></td>
            <td class="num" style="color:${gap > 0 ? "var(--amber)" : "var(--accent)"};font-weight:800;">${fmtETB(Math.abs(gap))}</td>
          </tr>
        </tbody>
      </table>
      <p class="small muted mt-12">Source: ${esc(focus.source_title)} ${srcLink(focus.name, year)}. This is an analytical benchmark gap, not guaranteed recoverable funding.</p>
    `;
  } else {
    document.getElementById("depGapBox").innerHTML = `<p class="muted small">Requires a prior fiscal year and at least one same-sector peer to compute the benchmark gap.</p>`;
  }

  // Tailored actions
  const actions = [];
  if (focus.cust_growth !== null && focus.dep_growth !== null && focus.cust_growth > focus.dep_growth + 5) {
    actions.push(["1. Audit 30/60/90-Day Account Activation", `Customers grew ${fmtPct(focus.cust_growth)} vs. deposits ${fmtPct(focus.dep_growth)}. Measure what share of newly opened accounts remain unfunded or below minimum balance after 90 days.`]);
    actions.push(["2. Track Salary-Account Retention", "Investigate whether salaried customers transfer funds out within 72 hours of payday, and test bundled bill-pay, micro-savings, or fee-waiver incentives."]);
  }
  if (pDPB !== null && focus.dep_per_branch !== null && focus.dep_per_branch < pDPB) {
    actions.push(["3. Segment Branch Productivity by Maturity", `Deposit/branch (ETB ${fmtNum(focus.dep_per_branch, 0)}M) trails the peer average (ETB ${fmtNum(pDPB, 0)}M). Separate newly opened branches (<2 yrs) from mature underperformers before reallocating targets.`]);
  }
  if (pDepG !== null && focus.dep_growth !== null && focus.dep_growth < pDepG) {
    actions.push(["4. Review Deposit Mix & Cost of Funds", "Check whether lagging growth stems from low-cost savings/CASA attrition, corporate deposit concentration, or uncompetitive term-deposit propositions."]);
  }
  if (actions.length === 0) {
    actions.push(["1. Protect Low-Cost Deposit Retention", `${esc(focus.name)} is performing at or above peer benchmarks. Focus on deposit volatility, top-20 depositor concentration, and defending high-value relationships.`]);
    actions.push(["2. Deepen Digital Primary-Bank Engagement", `Digital penetration is ${fmtPct(focus.digital_pen)}. Convert active digital users into recurring goal-based savers and merchant-linked accounts.`]);
  }
  document.getElementById("depActions").innerHTML = `<div class="grid-2">${actions.map(([t, d]) =>
    `<div class="callout"><h4>${t}</h4><p class="small muted">${d}</p></div>`
  ).join("")}</div>`;
}

function sendToSimulator() {
  const name = document.getElementById("depFocus").value;
  document.getElementById("simPreset").value = name;
  loadSimPreset();
  switchView("simulator");
}

// =====================================================================
// 8. VIEW 4: SCENARIO SIMULATOR
// =====================================================================
function loadSimPreset() {
  const name = document.getElementById("simPreset").value;
  if (!name) return;
  const year = document.getElementById("globalYear").value;
  const r = getFilteredRows(year, "ALL").find(x => x.name === name);
  if (r) {
    const b = Math.max(1, Math.min(1600, Math.round(r.deposits / 1000)));
    document.getElementById("simBase").value = b;
    renderSimulator();
  } else {
    alert(`No ${year} record found for ${name}. Choose a fiscal year that includes this institution.`);
  }
}

function renderSimulator() {
  const baseB = parseFloat(document.getElementById("simBase").value);
  const growth = parseFloat(document.getElementById("simGrowth").value);
  const ret = parseFloat(document.getElementById("simRet").value);
  const cost = parseFloat(document.getElementById("simCost").value);
  const yld = parseFloat(document.getElementById("simYield").value);
  const res = parseFloat(document.getElementById("simRes").value);
  const campM = parseFloat(document.getElementById("simCamp").value);

  document.getElementById("lblBase").textContent = `${baseB.toFixed(1)} B`;
  document.getElementById("lblGrowth").textContent = `${growth.toFixed(1)}%`;
  document.getElementById("lblRet").textContent = `${ret.toFixed(0)}%`;
  document.getElementById("lblCost").textContent = `${cost.toFixed(2)}%`;
  document.getElementById("lblYield").textContent = `${yld.toFixed(2)}%`;
  document.getElementById("lblRes").textContent = `${res.toFixed(0)}%`;
  document.getElementById("lblCamp").textContent = `${fmtNum(campM)} M`;

  const grossNewM = baseB * 1000 * (growth / 100);
  const retainedM = grossNewM * (ret / 100);
  const deployableM = retainedM * (1 - res / 100);
  const intIncomeM = deployableM * (yld / 100);
  const intExpM = retainedM * (cost / 100);
  const netContribM = intIncomeM - intExpM - campM;
  const breakEvenYield = deployableM > 0 ? ((intExpM + campM) / deployableM) * 100 : 0;

  document.getElementById("simKpis").innerHTML = [
    ["Retained New Deposits", fmtETB(retainedM), `Gross target: ${fmtETB(grossNewM)}`],
    ["Deployable Funds", fmtETB(deployableM), `After ${res}% liquidity buffer`],
    ["Net Annual Contribution", fmtETB(netContribM), netContribM >= 0 ? "Positive before credit/opex" : "Negative — review pricing"],
    ["Break-Even Yield", fmtPct(breakEvenYield, 2), `vs. assumed ${fmtPct(yld, 2)} yield`]
  ].map(([l, v, s], idx) => `<div class="card" style="padding:13px 15px;">
    <div class="kpi-label">${l}</div>
    <div class="kpi-val" style="font-size:20px;color:${idx === 2 ? (netContribM >= 0 ? "var(--accent)" : "var(--red)") : "var(--text)"}">${v}</div>
    <div class="small muted">${s}</div>
  </div>`).join("");

  renderHBarChart("simChart", [
    { label: "Est. Interest Income", value: intIncomeM, color: "var(--accent)" },
    { label: "Interest Expense", value: intExpM, color: "var(--amber)" },
    { label: "Campaign / Acq. Cost", value: campM, color: "var(--purple)" },
    { label: "Net Contribution", value: netContribM, color: netContribM >= 0 ? "var(--blue)" : "var(--red)" }
  ], v => fmtETB(v));

  document.getElementById("simSummary").innerHTML = `<div class="callout ${netContribM >= 0 ? "" : "amber"}">
    <p class="small">At <strong>${growth.toFixed(1)}%</strong> growth on an opening base of <strong>ETB ${baseB.toFixed(1)}B</strong>, retaining <strong>${ret}%</strong> adds <strong>${fmtETB(retainedM)}</strong> in stable deposits (closing balance: <strong>${fmtETB(baseB * 1000 + retainedM)}</strong>). After setting aside ${res}% for reserves/liquidity, the remaining <strong>${fmtETB(deployableM)}</strong> yields an estimated <strong>${fmtETB(netContribM)}</strong> net of funding and campaign costs (before loan-loss provisions, tax, and ongoing servicing overhead).</p>
  </div>`;

  renderDECWorkflow();
  if (typeof renderCampaignCase === "function") renderCampaignCase();
}

// =====================================================================
// 8b. DEC-001: DEPOSIT MOBILIZATION DECISION WORKFLOW
// =====================================================================
const DEC_HYPOTHESES = [
  { id: "h1", title: "Low-funded new customers", desc: "Newly opened accounts remain below minimum balance or dormant after 90 days." },
  { id: "h2", title: "Salary-account leakage", desc: "Salaried customers transfer funds out within 72 hours of payday." },
  { id: "h3", title: "Branch maturity gap", desc: "Newer branches (<2 years) drag down deposit-per-branch averages." },
  { id: "h4", title: "Uncompetitive pricing", desc: "Term-deposit or savings rates lag peer offerings, causing attrition." },
  { id: "h5", title: "Digital-first customers underserved", desc: "Active digital users are not converted into recurring goal-based savers." }
];
const DEC_STATUSES = ["INCONCLUSIVE", "SUPPORTED", "CONTRADICTED", "INFORMATION REQUIRED"];
const DEC_ACTION_PLAN = [
  "Audit 30/60/90-day account activation and funding rates by segment",
  "Analyze salary-account balance trajectories around payday cycles",
  "Segment branches by maturity and deposit-per-branch productivity",
  "Benchmark deposit pricing against top-3 peer propositions",
  "Design digital savings goal-based product pilot for active users"
];
const DEC_KPIS = [
  "Net new funded accounts (active, above minimum balance)",
  "90-day retention rate of newly funded accounts",
  "Average deposit balance per active customer",
  "Cost per acquired funded account (ETB)",
  "Low-cost (CASA) deposit share vs. total deposits"
];

function getDecContext() {
  const year = document.getElementById("globalYear").value;
  const name = document.getElementById("simPreset").value || document.getElementById("depFocus").value;
  const all = getFilteredRows(year, "ALL");
  const focus = all.find(r => r.name === name) || all[0];
  if (!focus) return null;
  const peers = all.filter(r => r.name !== focus.name && r.sector === focus.sector);
  return {
    year, focus, peers,
    pDepG: avgOf(peers, "dep_growth"),
    pDPB: avgOf(peers, "dep_per_branch"),
    pDPC: avgOf(peers, "dep_per_cust"),
    pCustG: avgOf(peers, "cust_growth")
  };
}

function renderDECWorkflow() {
  renderDECDiagnosis();
  renderDECHypotheses();
  renderDECScenarios();
  renderDECActionPlan();
  renderDECKPIs();
}

function renderDECDiagnosis() {
  const ctx = getDecContext();
  const el = document.getElementById("decDiagnosis");
  if (!ctx || !el) return;
  const f = ctx.focus;
  const items = [
    ["Deposit Growth (YoY)", fmtPct(f.dep_growth, 1, true), `Peer avg: ${fmtPct(ctx.pDepG, 1)}`],
    ["Customer Growth (YoY)", fmtPct(f.cust_growth, 1, true), `Peer avg: ${fmtPct(ctx.pCustG, 1)}`],
    ["Deposit / Branch", f.dep_per_branch ? `ETB ${fmtNum(f.dep_per_branch, 0)}M` : "—", `Peer avg: ${ctx.pDPB ? "ETB " + fmtNum(ctx.pDPB, 0) + "M" : "—"}`],
    ["Avg Deposit / Customer", f.dep_per_cust ? `ETB ${fmtNum(f.dep_per_cust, 0)}` : "—", `Peer avg: ${ctx.pDPC ? "ETB " + fmtNum(ctx.pDPC, 0) : "—"}`]
  ];
  const gapNote = (ctx.pDepG !== null && f.dep_growth !== null && f.dep_growth < ctx.pDepG)
    ? `<div class="callout amber" style="margin-top:10px;"><p class="small"><strong>Diagnosis signal:</strong> ${esc(f.name)} deposit growth (${fmtPct(f.dep_growth)}) trails the same-sector peer average (${fmtPct(ctx.pDepG)}). This is a benchmark gap — not guaranteed recoverable deposits. Use the hypotheses below to investigate root causes.</p></div>`
    : `<div class="callout blue" style="margin-top:10px;"><p class="small"><strong>Diagnosis signal:</strong> ${esc(f.name)} is performing at or above peer benchmarks on deposit growth. Focus shifts to retention, concentration risk, and deepening engagement.</p></div>`;
  el.innerHTML = `<div class="grid-4">${items.map(([l, v, s]) => `
    <div style="padding:10px 12px;background:var(--bg-soft);border-radius:8px;">
      <div class="kpi-label">${l}</div>
      <div style="font-size:18px;font-weight:700;margin:3px 0;">${v}</div>
      <div class="small muted">${s}</div>
    </div>`).join("")}</div>${gapNote}
    <p class="small muted" style="margin-top:8px;">Data: ${esc(f.source_title)} ${srcLink(f.name, ctx.year)} · Fiscal year ${esc(ctx.year)} · All figures from the active dataset.</p>`;
}

function renderDECHypotheses() {
  const el = document.getElementById("decHypotheses");
  if (!el) return;
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem("finsight_dec_hypotheses_v1") || "{}"); } catch (e) {}
  el.innerHTML = `<div class="stack" style="gap:8px;">${DEC_HYPOTHESES.map(h => `
    <div style="display:flex;align-items:center;gap:12px;padding:10px 12px;background:var(--bg-soft);border-radius:8px;flex-wrap:wrap;">
      <div style="flex:1;min-width:200px;">
        <strong class="small">${h.title}</strong>
        <div class="small muted">${h.desc}</div>
      </div>
      <select onchange="setDecHypothesisStatus('${h.id}', this.value)" style="padding:4px 8px;border-radius:6px;border:1px solid var(--border);background:var(--bg);color:var(--text);font-size:12px;">
        ${DEC_STATUSES.map(s => `<option value="${s}" ${saved[h.id] === s ? "selected" : ""}>${s}</option>`).join("")}
      </select>
    </div>`).join("")}</div>
    <p class="small muted" style="margin-top:8px;">Statuses are stored in your browser only. Update them as you gather evidence from branch data, customer surveys, or peer benchmarks.</p>`;
}

function setDecHypothesisStatus(id, status) {
  try {
    const key = "finsight_dec_hypotheses_v1";
    const existing = JSON.parse(localStorage.getItem(key) || "{}");
    existing[id] = status;
    localStorage.setItem(key, JSON.stringify(existing));
  } catch (e) {}
}

function computeScenario(baseB, growthPct, retPct, costPct, yldPct, resPct, campM) {
  const grossNewM = baseB * 1000 * (growthPct / 100);
  const retainedM = grossNewM * (retPct / 100);
  const deployableM = retainedM * (1 - resPct / 100);
  const intIncomeM = deployableM * (yldPct / 100);
  const intExpM = retainedM * (costPct / 100);
  const netContribM = intIncomeM - intExpM - campM;
  const roiPct = campM > 0 ? (netContribM / campM) * 100 : null;
  return { grossNewM, retainedM, deployableM, intIncomeM, intExpM, netContribM, roiPct };
}

function renderDECScenarios() {
  const el = document.getElementById("decScenarios");
  if (!el) return;
  const baseB = parseFloat(document.getElementById("simBase").value);
  const growth = parseFloat(document.getElementById("simGrowth").value);
  const ret = parseFloat(document.getElementById("simRet").value);
  const cost = parseFloat(document.getElementById("simCost").value);
  const yld = parseFloat(document.getElementById("simYield").value);
  const res = parseFloat(document.getElementById("simRes").value);
  const campM = parseFloat(document.getElementById("simCamp").value);

  const scenarios = [
    { name: "Conservative", growth: growth * 0.5, ret: Math.max(30, ret - 20), yld: Math.max(5, yld - 3), color: "var(--amber)" },
    { name: "Base", growth: growth, ret: ret, yld: yld, color: "var(--blue)" },
    { name: "Optimistic", growth: growth * 1.5, ret: Math.min(100, ret + 10), yld: Math.min(28, yld + 2), color: "var(--accent)" }
  ];

  const rows = scenarios.map(s => {
    const r = computeScenario(baseB, s.growth, s.ret, cost, s.yld, res, campM);
    return `<tr>
      <td><strong style="color:${s.color};">${s.name}</strong></td>
      <td class="num">${fmtPct(s.growth, 1)}</td>
      <td class="num">${fmtPct(s.ret, 0)}</td>
      <td class="num">${fmtPct(s.yld, 1)}</td>
      <td class="num">${fmtETB(r.retainedM)}</td>
      <td class="num">${fmtETB(r.netContribM)}</td>
      <td class="num" style="color:${r.netContribM >= 0 ? "var(--accent)" : "var(--red)"};font-weight:700;">${r.roiPct !== null ? fmtPct(r.roiPct, 0) : "—"}</td>
    </tr>`;
  }).join("");

  el.innerHTML = `<table>
    <thead><tr>
      <th>Scenario</th><th class="num">Growth</th><th class="num">Retention</th><th class="num">Yield</th>
      <th class="num">Retained Deposits</th><th class="num">Net Contribution</th><th class="num">ROI on Cost</th>
    </tr></thead>
    <tbody>${rows}</tbody>
  </table>
  <p class="small muted" style="margin-top:8px;">All scenarios use the same opening base (ETB ${baseB.toFixed(1)}B), interest cost (${fmtPct(cost, 2)}), reserve buffer (${res}%), and campaign cost (${fmtETB(campM)}). Only growth, retention, and yield vary. These are illustrative assumptions — not forecasts or guaranteed outcomes.</p>`;
}

function renderDECActionPlan() {
  const el = document.getElementById("decActionPlan");
  if (!el) return;
  el.innerHTML = `<ol class="small" style="margin:0;padding-left:20px;line-height:2;">${DEC_ACTION_PLAN.map(a =>
    `<li style="margin-bottom:4px;">${a}</li>`).join("")}</ol>
    <p class="small muted" style="margin-top:8px;">These are investigation steps, not a committed campaign plan. Assign owners and timelines only after founder/management review.</p>`;
}

function renderDECKPIs() {
  const el = document.getElementById("decKPIList");
  if (!el) return;
  el.innerHTML = `<div class="small muted" style="margin-bottom:6px;"><strong>Suggested KPIs to track (descriptive, not causal):</strong></div>
    <ul class="small" style="margin:0;padding-left:18px;line-height:1.8;">${DEC_KPIS.map(k => `<li>${k}</li>`).join("")}</ul>`;
}

// =====================================================================
// 9. VIEW 5: ASK FINSIGHT (OFFLINE DATA ENGINE) & REPORT BUILDER
// =====================================================================
function initChat() {
  const log = document.getElementById("chatLog");
  log.innerHTML = `<div class="msg ai">
    <div class="msg-meta">FinSight Research Engine · Grounded in Active Dataset</div>
    Ask a question or click a prompt above. Every number is computed directly from the loaded records with source links.
  </div>`;
  aiStatus();
}

let chatSeq = 0;
let activeChatId = null;
let pendingChart = null;

function askPreset(q) {
  document.getElementById("chatInput").value = q;
  handleAsk(new Event("submit"));
}

function withChart(html, items, fmt) {
  pendingChart = { items, fmt };
  return html + `<div class="chart-box mt-12" id="${activeChatId}"></div>`;
}

const AI_KEYS = { provider: "finsight_ai_provider", model: "finsight_ai_model", key: "finsight_ai_key" };
function getAISettings() {
  try {
    return {
      provider: localStorage.getItem(AI_KEYS.provider) || "openai",
      model: localStorage.getItem(AI_KEYS.model) || "",
      apiKey: localStorage.getItem(AI_KEYS.key) || ""
    };
  } catch (e) { return { provider: "openai", model: "", apiKey: "" }; }
}
function saveAISettings() {
  const provider = document.getElementById("aiProvider").value;
  const model = document.getElementById("aiModel").value.trim();
  const apiKey = document.getElementById("aiKey").value.trim();
  try {
    localStorage.setItem(AI_KEYS.provider, provider);
    localStorage.setItem(AI_KEYS.model, model);
    if (apiKey) localStorage.setItem(AI_KEYS.key, apiKey);
    else localStorage.removeItem(AI_KEYS.key);
  } catch (e) {}
  const s = getAISettings();
  document.getElementById("aiKey").value = "";
  aiStatus();
  return s;
}
function aiStatus() {
  const s = getAISettings();
  const status = document.getElementById("aiStatus");
  const pill = document.getElementById("aiEnginePill");
  const configured = !!s.apiKey;
  if (status) status.textContent = configured
    ? `AI configured: ${s.provider} / ${s.model || "default model"}. Key stored in this browser only.`
    : "No API key configured — the offline keyword engine is used. Add a key above to enable live AI answers.";
  if (pill) {
    pill.textContent = configured ? `AI: ${s.provider}` : "Keyword Engine";
    pill.className = "pill " + (configured ? "green" : "amber");
  }
}

function handleAsk(e) {
  e.preventDefault();
  const inp = document.getElementById("chatInput");
  const q = inp.value.trim();
  if (!q) return;
  inp.value = "";

  const log = document.getElementById("chatLog");
  log.innerHTML += `<div class="msg user">${esc(q)}</div>`;

  const settings = getAISettings();
  const ds = verifiedDataset();
  if (!settings.apiKey || !ds || !(typeof globalThis !== "undefined" && globalThis.FinSightAI)) {
    askKeyword(q); // graceful fallback: offline keyword engine
    return;
  }
  askAI(q, settings, ds);
}

async function askAI(q, settings, ds) {
  const log = document.getElementById("chatLog");
  const thinkingId = `chat-thinking-${++chatSeq}`;
  log.innerHTML += `<div class="msg ai" id="${thinkingId}"><div class="msg-meta">FinSight AI · ${esc(settings.provider)}</div>Thinking…</div>`;
  log.scrollTop = log.scrollHeight;
  const AI = globalThis.FinSightAI;
  const context = AI.buildContext(q, ds);
  let res;
  try {
    res = await AI.callAI({
      apiKey: settings.apiKey, provider: settings.provider, model: settings.model,
      systemPrompt: AI.buildSystemPrompt(), context, query: q
    });
  } catch (err) {
    res = { ok: false, reason: "network_error", error: String(err && err.message || err) };
  }
  const box = document.getElementById(thinkingId);
  if (res.ok) {
    box.innerHTML = `<div class="msg-meta">FinSight AI · ${esc(res.provider)} / ${esc(res.model)} · grounded in verified dataset</div>${AI.formatResponse(res.text, getInstitutions("ALL"))}`;
  } else {
    box.innerHTML = `<div class="msg-meta">AI unavailable (${esc(res.reason)}: ${esc(res.error || "")}) — falling back to the offline keyword engine</div>`;
    const ans = answerQuery(q);
    log.innerHTML += `<div class="msg ai"><div class="msg-meta">FinSight Research Engine · fallback</div>${ans}</div>`;
    if (pendingChart) {
      renderHBarChart(activeChatId, pendingChart.items, pendingChart.fmt);
      pendingChart = null;
    }
  }
  log.scrollTop = log.scrollHeight;
}

function askKeyword(q) {
  activeChatId = `chatChart-${++chatSeq}`;
  pendingChart = null;
  const log = document.getElementById("chatLog");
  const ans = answerQuery(q);
  log.innerHTML += `<div class="msg ai"><div class="msg-meta">FinSight Research Engine · ${esc(document.getElementById("globalYear").value)}</div>${ans}</div>`;
  if (pendingChart) {
    renderHBarChart(activeChatId, pendingChart.items, pendingChart.fmt);
    pendingChart = null;
  }
  log.scrollTop = log.scrollHeight;
}

function answerQuery(q) {
  const ql = q.toLowerCase();
  const year = document.getElementById("globalYear").value;
  const rows = getFilteredRows(year, "ALL");
  if (!rows.length) return "No records are loaded for the selected fiscal year.";

  // Check if a specific institution is mentioned
  const matched = rows.find(r => ql.includes(r.name.toLowerCase()) || ql.includes(r.name.toLowerCase().split(" ")[0]));
  if (matched) {
    let peerNote = "";
    if (ql.includes("compare") || ql.includes(" vs ") || ql.includes(" versus ")) {
      const peers = rows.filter(x => x.name !== matched.name && x.sector === matched.sector);
      peerNote = `<p class="small muted">Same-sector peer averages (${peers.length} peers): ROA ${fmtPct(avgOf(peers, "roa"), 2)} · ROE ${fmtPct(avgOf(peers, "roe"), 1)} · deposit growth ${fmtPct(avgOf(peers, "dep_growth"), 1)}.</p>`;
    }
    return withChart(`<p><strong>${esc(matched.name)}</strong> (${esc(matched.sector)} · ${esc(year)}) ${srcLink(matched.name, year)}</p>
      <ul style="margin-left:18px;margin-top:4px;">
        <li>Deposits: <strong>${fmtETB(matched.deposits)}</strong> (${fmtPct(matched.dep_growth, 1, true)} YoY)</li>
        <li>Assets: <strong>${fmtETB(matched.assets)}</strong> · Loans: <strong>${fmtETB(matched.loans)}</strong> (LDR ${fmtPct(matched.ldr)})</li>
        <li>Net Profit: <strong>${fmtETB(matched.net_profit)}</strong> · ROA: <strong>${fmtPct(matched.roa, 2)}</strong> · ROE: <strong>${fmtPct(matched.roe, 1)}</strong></li>
        <li>Cost-to-Income: <strong>${fmtPct(matched.cti, 1)}</strong> · Branches: <strong>${fmtNum(matched.branches)}</strong> (ETB ${fmtNum(matched.dep_per_branch, 0)}M/branch)</li>
        <li>Customers: <strong>${fmtNum(matched.customers_k)}K</strong> · Avg Deposit/Customer: <strong>ETB ${fmtNum(matched.dep_per_cust, 0)}</strong></li>
      </ul>${peerNote}`, [
      { label: "Deposits", value: matched.deposits, color: "var(--accent)" },
      { label: "Assets", value: matched.assets, color: "var(--blue)" },
      { label: "Loans", value: matched.loans, color: "var(--purple)" },
      { label: "Net Profit", value: matched.net_profit, color: "var(--amber)" }
    ], v => fmtETB(v));
  }

  if (ql.includes("source") || ql.includes("citation") || ql.includes("nbe")) {
    const verified = RAW_DATA.filter(r => r.status && r.status.includes("Verified")).length;
    const synth = RAW_DATA.filter(r => r.status && r.status.includes("Synthetic")).length;
    return `<p>Currently loaded: <strong>${RAW_DATA.length}</strong> institution-year records (<strong>${verified}</strong> Verified, <strong>${synth}</strong> Synthetic Demo). Open <a style="color:var(--blue);cursor:pointer;text-decoration:underline" onclick="switchView('data')">Data Center &amp; Citations</a> to inspect every source or upload audited NBE, bank, MFI, and cooperative union CSVs.</p>`;
  }

  if (ql.includes("mfi") || ql.includes("microfinance") || ql.includes("coop") || ql.includes("union") || ql.includes("sacco")) {
    const sub = rows.filter(r => r.sector === "MFI" || r.sector === "Coop Union");
    if (!sub.length) return "No MFI or Cooperative Union records are loaded for this year.";
    return withChart(`<p><strong>Microfinance &amp; Cooperative Unions (${esc(year)}):</strong></p>
      <table><thead><tr><th>Institution</th><th>Type</th><th class="num">Deposits</th><th class="num">Loans</th><th class="num">ROA</th></tr></thead>
      <tbody>${sub.map(r => `<tr><td>${esc(r.name)} ${srcLink(r.name, year)}</td><td>${esc(r.sector)}</td><td class="num">${fmtETB(r.deposits)}</td><td class="num">${fmtETB(r.loans)}</td><td class="num">${fmtPct(r.roa, 2)}</td></tr>`).join("")}</tbody></table>
      <p class="small muted mt-12">Note: MFIs and SACCO unions often show higher loan-to-deposit ratios than commercial banks because lending is partly funded by equity, member shares, or wholesale borrowing.</p>`,
      sub.map(r => ({ label: r.name, value: r.deposits, color: "var(--blue)" })), v => fmtETB(v));
  }

  if (ql.includes("branch")) {
    const s = [...rows].sort((a, b) => (b.dep_per_branch || 0) - (a.dep_per_branch || 0));
    return withChart(`<p><strong>Highest Deposit per Branch (${esc(year)}):</strong> <strong>${esc(s[0].name)}</strong> leads at <strong>ETB ${fmtNum(s[0].dep_per_branch, 0)}M</strong>/branch.</p>
      <table><thead><tr><th>Institution</th><th class="num">Branches</th><th class="num">Dep / Branch</th></tr></thead>
      <tbody>${s.slice(0, 6).map(r => `<tr><td>${esc(r.name)} ${srcLink(r.name, year)}</td><td class="num">${fmtNum(r.branches)}</td><td class="num">ETB ${fmtNum(r.dep_per_branch, 0)}M</td></tr>`).join("")}</tbody></table>`,
      s.slice(0, 6).map(r => ({ label: r.name, value: r.dep_per_branch, color: "var(--accent)" })), v => `ETB ${fmtNum(v, 0)}M`);
  }

  if (ql.includes("roa") || ql.includes("roe") || ql.includes("profit")) {
    const s = [...rows].sort((a, b) => (b.roa || 0) - (a.roa || 0));
    return withChart(`<p><strong>Profitability Ranking by ROA (${esc(year)}):</strong></p>
      <table><thead><tr><th>Institution</th><th class="num">Net Profit</th><th class="num">ROA</th><th class="num">ROE</th></tr></thead>
      <tbody>${s.map(r => `<tr><td>${esc(r.name)} ${srcLink(r.name, year)}</td><td class="num">${fmtETB(r.net_profit)}</td><td class="num">${fmtPct(r.roa, 2)}</td><td class="num">${fmtPct(r.roe, 1)}</td></tr>`).join("")}</tbody></table>`,
      s.slice(0, 6).map(r => ({ label: r.name, value: r.roa, color: "var(--purple)" })), v => fmtPct(v, 2));
  }

  if (ql.includes("cost") || ql.includes("efficien") || ql.includes("cti")) {
    const s = [...rows].filter(r => r.cti !== null).sort((a, b) => a.cti - b.cti);
    return withChart(`<p><strong>Cost-to-Income Ranking (lower is better, ${esc(year)}):</strong></p>
      <table><thead><tr><th>Institution</th><th class="num">CTI</th><th class="num">OpEx</th></tr></thead>
      <tbody>${s.map(r => `<tr><td>${esc(r.name)} ${srcLink(r.name, year)}</td><td class="num">${fmtPct(r.cti, 1)}</td><td class="num">${fmtETB(r.opex)}</td></tr>`).join("")}</tbody></table>`,
      s.slice(0, 6).map(r => ({ label: r.name, value: r.cti, color: "var(--amber)" })), v => fmtPct(v, 1));
  }

  // Default: deposit growth ranking
  const s = [...rows].filter(r => r.dep_growth !== null).sort((a, b) => b.dep_growth - a.dep_growth);
  if (!s.length) return "Deposit growth requires at least two fiscal years of data.";
  return withChart(`<p><strong>Deposit Growth Ranking (${esc(year)}):</strong> <strong>${esc(s[0].name)}</strong> ranked #1 at <strong>${fmtPct(s[0].dep_growth, 1, true)}</strong> YoY (group avg: ${fmtPct(avgOf(s, "dep_growth"), 1)}).</p>
    <table><thead><tr><th>Institution</th><th class="num">Deposits</th><th class="num">YoY Growth</th></tr></thead>
    <tbody>${s.map(r => `<tr><td>${esc(r.name)} ${srcLink(r.name, year)}</td><td class="num">${fmtETB(r.deposits)}</td><td class="num">${fmtPct(r.dep_growth, 1, true)}</td></tr>`).join("")}</tbody></table>`,
    s.slice(0, 6).map(r => ({ label: r.name, value: r.dep_growth, color: "var(--accent)" })), v => fmtPct(v, 1, true));
}

function openReportFor(name, type) {
  document.getElementById("repInst").value = name;
  document.getElementById("repType").value = type;
  switchView("research");
}

function renderReport() {
  const year = document.getElementById("globalYear").value;
  const name = document.getElementById("repInst").value;
  const type = document.getElementById("repType").value;
  const all = getFilteredRows(year, "ALL");
  const r = all.find(x => x.name === name);
  const el = document.getElementById("reportSheet");
  if (!r) { el.innerHTML = "<p>No data available.</p>"; return; }

  const peers = all.filter(x => x.name !== name && x.sector === r.sector);
  const pDepG = avgOf(peers, "dep_growth");
  const pROA = avgOf(peers, "roa");
  const pCTI = avgOf(peers, "cti");
  const pDPB = avgOf(peers, "dep_per_branch");

  const titles = {
    exec: "Executive Performance Briefing",
    deposit: "Deposit Mobilization Strategy Memo",
    peer: "Peer Benchmarking Summary"
  };

  // M3: data-quality disclosures + source reference appendix for real data
  let qualitySummary = "Synthetic demo record — figures are illustrative, not audited.";
  const conflictedMetrics = new Set((r.financial_conflicts || []).map(c => c.metric));
  const conflictNotice = conflictedMetrics.size
    ? `<div class="callout" style="border-left:4px solid var(--amber);margin:10px 0;"><strong>Unresolved source conflicts:</strong> ${[...conflictedMetrics].map(esc).join(", ")}. These values are excluded from calculations and peer comparisons; source records below are retained for review.</div>`
    : "";
  let appendix = `<p class="small muted">No field-level observations available for this record (synthetic demo dataset).</p>`;
  if (r.observations && r.observations.length) {
    const counts = {};
    r.observations.forEach(o => { counts[o.verification_status] = (counts[o.verification_status] || 0) + 1; });
    qualitySummary = Object.entries(counts).map(([k, v]) => `${v} × ${k}`).join(" · ");
    appendix = `<div class="table-wrap"><table><thead><tr><th>Field</th><th class="num">Value</th><th>Status</th><th>Citation / derivation</th></tr></thead><tbody>${r.observations.map(o => `<tr>
      <td>${esc(o.metric)}</td>
      <td class="num">${o.value === null ? "—" : fmtNum(o.value, 3)}</td>
      <td>${esc(o.verification_status)}${conflictedMetrics.has(o.metric) ? " · CONFLICT / EXCLUDED" : ""}</td>
      <td class="muted">${esc(o.statement_or_section)} p.${esc(o.printed_page)} (PDF p.${esc(o.pdf_page)})${o.derivation_note ? " · " + esc(o.derivation_note) : ""}${o.notes ? " · " + esc(o.notes) : ""}</td>
    </tr>`).join("")}</tbody></table></div>`;
  }

  el.innerHTML = `
    <div style="border-bottom:2px solid var(--accent);padding-bottom:10px;margin-bottom:12px;">
      <div class="small muted">FINSIGHT ETHIOPIA · ${DATA_MODE === "demo" ? "ILLUSTRATIVE DEMO BRIEF (NOT AUDITED)" : "CUSTOM DATASET BRIEF"}</div>
      <h2>${esc(r.name)} — ${titles[type]}</h2>
      <div class="small muted">Fiscal Year: ${esc(year)} · Sector: ${esc(r.sector)} (${esc(r.tier || "—")}) · Generated: ${new Date().toLocaleDateString()}</div>
    </div>

    <h3>1. Executive Summary</h3>
    <p>In ${esc(year)}, <strong>${esc(r.name)}</strong> recorded total deposits of <strong>${fmtETB(r.deposits)}</strong> (${fmtPct(r.dep_growth, 1, true)} YoY), total assets of <strong>${fmtETB(r.assets)}</strong>, and net profit of <strong>${fmtETB(r.net_profit)}</strong>. Return on average assets stood at <strong>${fmtPct(r.roa, 2)}</strong> (same-sector peer avg: ${fmtPct(pROA, 2)}) with a cost-to-income ratio of <strong>${fmtPct(r.cti, 1)}</strong> (peers: ${fmtPct(pCTI, 1)}).</p>

    <h3>2. Key Performance Indicators</h3>
    <table>
      <thead><tr><th>Metric</th><th class="num">${esc(r.name)}</th><th class="num">Sector Peer Avg</th></tr></thead>
      <tbody>
        <tr><td>Deposit Growth (YoY)</td><td class="num">${fmtPct(r.dep_growth, 1, true)}</td><td class="num">${fmtPct(pDepG, 1, true)}</td></tr>
        <tr><td>Loan-to-Deposit Ratio</td><td class="num">${fmtPct(r.ldr, 1)}</td><td class="num">${fmtPct(avgOf(peers, "ldr"), 1)}</td></tr>
        <tr><td>ROA / ROE</td><td class="num">${fmtPct(r.roa, 2)} / ${fmtPct(r.roe, 1)}</td><td class="num">${fmtPct(pROA, 2)} / ${fmtPct(avgOf(peers, "roe"), 1)}</td></tr>
        <tr><td>Deposit per Branch</td><td class="num">ETB ${fmtNum(r.dep_per_branch, 0)}M</td><td class="num">${pDPB ? "ETB " + fmtNum(pDPB, 0) + "M" : "—"}</td></tr>
        <tr><td>Avg Deposit per Customer</td><td class="num">ETB ${fmtNum(r.dep_per_cust, 0)}</td><td class="num">${avgOf(peers, "dep_per_cust") ? "ETB " + fmtNum(avgOf(peers, "dep_per_cust"), 0) : "—"}</td></tr>
        <tr><td>Digital Penetration</td><td class="num">${fmtPct(r.digital_pen, 1)}</td><td class="num">${fmtPct(avgOf(peers, "digital_pen"), 1)}</td></tr>
      </tbody>
    </table>

    <h3>3. ${type === "deposit" ? "Deposit Mobilization Priorities" : "Strategic Considerations & Next Steps"}</h3>
    <ul>
      <li>${pDepG !== null && r.dep_growth !== null && r.dep_growth < pDepG
        ? `Close the ${(pDepG - r.dep_growth).toFixed(1)} pp deposit-growth gap versus sector peers by diagnosing segment-level inflows and retention.`
        : `Sustain deposit momentum while monitoring funding-cost discipline and top-depositor concentration.`}</li>
      <li>${r.cust_growth !== null && r.dep_growth !== null && r.cust_growth > r.dep_growth + 5
        ? `Address the divergence between customer growth (${fmtPct(r.cust_growth)}) and deposit growth (${fmtPct(r.dep_growth)}) through 30/60/90-day onboarding and salary-account retention.`
        : `Expand average balance per customer (currently ETB ${fmtNum(r.dep_per_cust, 0)}) via goal-based savings and cross-selling.`}</li>
      <li>Review branch productivity (ETB ${fmtNum(r.dep_per_branch, 0)}M across ${fmtNum(r.branches)} branches) alongside digital channel adoption (${fmtPct(r.digital_pen)}).</li>
    </ul>

    <h3>4. Source &amp; Methodology Note</h3>
    <p class="small muted">Source: ${esc(r.source_title)} (${esc(r.source_page || "n/a")}) · Status: <strong>${esc(r.status)}</strong>. ROA and ROE use average opening/closing balances where prior-year data exists. Peer averages are unweighted means of covered same-sector institutions (${peers.length} peers).</p>

    <h3>5. Methodology, Data Quality &amp; Limitations</h3>
    <ul>
      <li>Missing or undisclosed values are <strong>null</strong> (unknown), never zero; averages and charts skip null values.</li>
      <li>Verification statuses: verified_audited (audited IFRS statements) · verified_narrative (Directors'/management narrative) · derived_estimated (algebraically derived or approximate, with derivation note) · extracted_pending_review · synthetic_demo.</li>
      <li>Field-level quality for this record: ${esc(qualitySummary)}</li>
      <li>YoY growth is computed only between consecutive fiscal years; multi-year spans expose CAGR with years_span instead of a misleading 1-year figure.</li>
      <li>Comparability warnings may apply: gross vs net loans, FX/trading income treatment, standalone vs consolidated statements, and restatements flagged by the validator.</li>
      <li>Peer averages are unweighted and cover only institutions in this dataset; they are not industry totals.</li>
    </ul>

    <h3>6. Source Reference Appendix</h3>
    ${conflictNotice}
    ${appendix}
  `;
}

function copyReport() {
  const txt = document.getElementById("reportSheet").innerText;
  if (navigator.clipboard?.writeText) {
    navigator.clipboard.writeText(txt).then(() => alert("Report copied to clipboard."));
  } else {
    const ta = document.createElement("textarea");
    ta.value = txt;
    document.body.appendChild(ta);
    ta.select();
    let ok = false;
    try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    alert(ok ? "Report copied to clipboard." : "Copy not available — select the report text manually.");
  }
}

// =====================================================================
// 10. VIEW 6: DATA CENTER, CSV IMPORT/EXPORT & CITATIONS
// =====================================================================
const CSV_COLS = [
  "name","sector","tier","year","assets","deposits","loans","equity",
  "nii","nonii","opex","net_profit","branches","employees","customers_k",
  "digital_users_k","source_title","source_page","source_url","status"
];

function downloadCSV(filename, cols, rows) {
  const escCell = v => {
    let s = String(v ?? "");
    if (typeof v === "string" && /^[=+\-@\t\r]/.test(s)) s = "'" + s;
    return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  };
  const csv = [cols.join(","), ...rows.map(r => cols.map(c => escCell(r[c])).join(","))].join("\n");
  const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  a.click();
}

function downloadTemplateCSV() {
  const sample = [{
    name: "Example Bank S.C.", sector: "Commercial Bank", tier: "Private Tier-1", year: "2023/24",
    assets: 200000, deposits: 160000, loans: 130000, equity: 25000,
    nii: 14000, nonii: 5000, opex: 9500, net_profit: 6500,
    branches: 600, employees: 12000, customers_k: 7500, digital_users_k: 4000,
    source_title: "Example Bank Audited Annual Report 2023/24",
    source_page: "p. 52, Statement of Financial Position",
    source_url: "https://example.com/report.pdf",
    status: "Verified (Audited)"
  }];
  downloadCSV("finsight_data_template.csv", CSV_COLS, sample);
}

function exportAllCSV() {
  downloadCSV("finsight_dataset_export.csv", CSV_COLS, RAW_DATA);
}

function parseCSV(text) {
  const rows = [];
  let row = [];
  let cur = "";
  let inQ = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (inQ) {
      if (ch === '"') {
        if (text[i + 1] === '"') { cur += '"'; i++; }
        else inQ = false;
      } else cur += ch;
    } else if (ch === '"') inQ = true;
    else if (ch === ",") { row.push(cur); cur = ""; }
    else if (ch === "\n" || ch === "\r") {
      if (ch === "\r" && text[i + 1] === "\n") i++;
      row.push(cur); cur = "";
      if (row.length > 1 || row[0].trim() !== "") rows.push(row);
      row = [];
    } else cur += ch;
  }
  row.push(cur);
  if (row.length > 1 || row[0].trim() !== "") rows.push(row);
  return rows;
}

function handleCSVUpload(event, mode) {
  const file = event.target.files[0];
  if (!file) return;
  const reader = new FileReader();
  reader.onload = e => {
    const rows = parseCSV(e.target.result);
    if (rows.length < 2) { alert("CSV appears empty."); return; }
    const headers = rows[0].map(h => h.trim().toLowerCase());
    const numFields = ["assets","deposits","loans","equity","nii","nonii","opex","net_profit","branches","employees","customers_k","digital_users_k","liabilities","total_operating_income","fee_commission_income","fx_trading_income","other_income","gross_loans","net_loans"];
    const parsed = [];
    const invalidFields = new Set();
    for (let i = 1; i < rows.length; i++) {
      const vals = rows[i];
      const obj = {};
      headers.forEach((h, idx) => obj[h] = vals[idx] ?? "");
      if (!obj.name || !obj.year) continue;
      numFields.forEach(f => {
        const raw = String(obj[f] ?? "").trim();
        // NULL policy: blank or non-numeric means unknown -> null, never 0.
        if (raw === "") { obj[f] = null; return; }
        const n = Number(raw.replace(/,/g, ""));
        if (Number.isFinite(n)) obj[f] = n;
        else { obj[f] = null; invalidFields.add(f); }
      });
      obj.sector = obj.sector || "Commercial Bank";
      obj.status = obj.status || "Pending Review";
      obj.source_title = obj.source_title || file.name;
      parsed.push(obj);
    }
    if (!parsed.length) { alert("No valid rows found. Make sure 'name' and 'year' columns exist."); return; }
    if (mode === "replace") {
      RAW_DATA = parsed;
      SELECTED_PEERS.clear();
    } else {
      parsed.forEach(p => {
        const idx = RAW_DATA.findIndex(r => r.name === p.name && r.year === p.year);
        if (idx >= 0) RAW_DATA[idx] = p; else RAW_DATA.push(p);
      });
    }
    const stored = saveData("custom");
    populateSelectors();
    renderRegistry();
    let msg = stored
      ? `<span style="color:var(--accent);font-weight:600;">✓ Loaded ${parsed.length} rows from ${esc(file.name)} (${mode}). All charts and reports are now updated.</span>`
      : `<span style="color:var(--amber);font-weight:600;">✓ Loaded ${parsed.length} rows from ${esc(file.name)} (${mode}), but browser storage is unavailable — changes will be lost on reload.</span>`;
    if (invalidFields.size) msg += ` <span style="color:var(--amber)">Non-numeric values in ${esc([...invalidFields].join(", "))} were set to null (unknown), not zero.</span>`;
    document.getElementById("importMsg").innerHTML = msg;
    event.target.value = "";
  };
  reader.readAsText(file);
}

function parseNumOrNull(id) {
  const raw = String(document.getElementById(id).value).trim();
  if (raw === "") return null;
  const n = Number(raw.replace(/,/g, ""));
  return Number.isFinite(n) ? n : null;
}

function addSingleRecord(e) {
  e.preventDefault();
  const rec = {
    name: document.getElementById("f_name").value.trim(),
    sector: document.getElementById("f_sector").value,
    tier: document.getElementById("f_tier").value.trim() || "—",
    year: document.getElementById("f_year").value.trim(),
    assets: parseNumOrNull("f_assets"),
    deposits: parseNumOrNull("f_deposits"),
    loans: parseNumOrNull("f_loans"),
    equity: parseNumOrNull("f_equity"),
    nii: parseNumOrNull("f_nii"),
    nonii: parseNumOrNull("f_nonii"),
    opex: parseNumOrNull("f_opex"),
    net_profit: parseNumOrNull("f_profit"),
    branches: parseNumOrNull("f_branches"),
    employees: parseNumOrNull("f_employees"),
    customers_k: parseNumOrNull("f_cust"),
    digital_users_k: parseNumOrNull("f_dig"),
    source_title: document.getElementById("f_src").value.trim(),
    source_page: document.getElementById("f_page").value.trim(),
    source_url: document.getElementById("f_url").value.trim(),
    status: document.getElementById("f_status").value
  };
  const idx = RAW_DATA.findIndex(r => r.name === rec.name && r.year === rec.year);
  if (idx >= 0) RAW_DATA[idx] = rec; else RAW_DATA.push(rec);
  const stored = saveData("custom");
  populateSelectors();
  renderRegistry();
  e.target.reset();
  document.getElementById("importMsg").innerHTML = stored
    ? `<span style="color:var(--accent);font-weight:600;">✓ Saved ${esc(rec.name)} (${esc(rec.year)}).</span>`
    : `<span style="color:var(--amber);font-weight:600;">✓ Added ${esc(rec.name)} (${esc(rec.year)}) in memory, but browser storage is unavailable — changes will be lost on reload.</span>`;
}

function resetDemoData() {
  if (!confirm("Reset back to the original synthetic demo dataset? Any imported rows will be cleared.")) return;
  localStorage.removeItem(STORAGE_KEY);
  localStorage.removeItem(STORAGE_MODE_KEY);
  SELECTED_PEERS.clear();
  setDataMode("demo");
  document.getElementById("importMsg").textContent = "Restored original illustrative demo dataset.";
}

function renderRegistry() {
  document.getElementById("registryCount").textContent = `${RAW_DATA.length} records`;
  const sorted = [...RAW_DATA].sort((a, b) => b.year.localeCompare(a.year) || a.name.localeCompare(b.name));
  document.getElementById("registryTable").innerHTML = `<table>
    <thead><tr><th>Institution</th><th>Sector</th><th>Year</th><th class="num">Deposits</th><th>Source Document</th><th>Page / Note</th><th>Status</th></tr></thead>
    <tbody>${sorted.map(r => {
      const cls = r.status.includes("Verified") ? "green" : (r.status.includes("Pending") ? "blue" : "amber");
      const url = safeUrl(r.source_url);
      return `<tr>
        <td><strong>${esc(r.name)}</strong></td>
        <td>${esc(r.sector)}</td>
        <td>${esc(r.year)}</td>
        <td class="num">${fmtETB(r.deposits)}</td>
        <td>${url ? `<a href="${esc(url)}" target="_blank" rel="noopener" style="color:var(--blue)">${esc(r.source_title)}</a>` : esc(r.source_title)}</td>
        <td class="muted">${esc(r.source_page || "—")}</td>
        <td><span class="pill ${cls}">${esc(r.status)}</span></td>
      </tr>`;
    }).join("")}</tbody>
  </table>`;
}

function loanComparabilityWarnings(r) {
  const w = [];
  const gross = nOrNull(r.gross_loans), net = nOrNull(r.net_loans);
  if (gross !== null && net !== null) w.push("Gross and net loans both disclosed; ratios use net loans.");
  else if (net === null) w.push("No loan value disclosed; gross/net basis unknown — do not mix with peers.");
  else w.push("Loans as reported on the SoFP; gross/net basis may differ across institutions — comparability warning.");
  if (nOrNull(r.fx_trading_income) !== null && nOrNull(r.total_operating_income) === null) {
    w.push("Reported operating income for this institution excludes FX/trading income.");
  }
  return w;
}

function openCitation(name, year) {
  const r = RAW_DATA.find(x => x.name === name && x.year === year);
  if (!r) return;
  const url = safeUrl(r.source_url);
  const A = analytics();
  const e = enrich(r);

  const conflictHtml = r.financial_conflicts && r.financial_conflicts.length
    ? `<div class="callout" style="border-left:4px solid var(--amber);margin:10px 0;"><strong>Conflicting source values — excluded from dashboard calculations and rankings pending review.</strong><ul>${r.financial_conflicts.map(c => `<li>${esc(c.metric)}: ${c.values.map(v => `${fmtNum(v.value, 3)} ETB M (${esc(v.source_document_id)}, PDF p.${esc(v.pdf_page)}${v.is_comparative ? ", comparative" : ", own report"})`).join(" vs ")}</li>`).join("")}</ul></div>`
    : "";
  let verificationHtml = "";
  if (r.observations && r.observations.length) {
    const rowsHtml = r.observations.map(o => {
      const cls = o.verification_status === "verified_audited" ? "green"
        : o.verification_status === "verified_narrative" ? "blue"
        : o.verification_status === "derived_estimated" ? "amber" : "gray";
      return `<tr>
        <td><strong>${esc(o.metric)}</strong></td>
        <td class="num">${o.value === null ? "—" : fmtNum(o.value, 3)}</td>
        <td><span class="pill ${cls}">${esc(o.verification_status)}</span></td>
        <td class="muted">${esc(o.statement_or_section)} p.${esc(o.printed_page)} (PDF p.${esc(o.pdf_page)})</td>
        <td class="muted">${esc(o.derivation_note || o.notes || "")}</td>
      </tr>`;
    }).join("");
    verificationHtml = `<h4 style="margin:14px 0 6px;">Field-level verification &amp; page citations</h4>
      <div class="table-wrap"><table><thead><tr><th>Field</th><th class="num">Value</th><th>Status</th><th>Source</th><th>Derivation / note</th></tr></thead><tbody>${rowsHtml}</tbody></table></div>`;
  }

  let explainHtml = "";
  if (A) {
    const prevY = getPrevYear(r.year);
    const prev = prevY ? RAW_DATA.find(x => x.name === r.name && x.year === prevY) : null;
    const avgA = annualAverageBalance(r.assets, prev ? prev.assets : null, r.year, prevY, !!prev);
    const avgE = annualAverageBalance(r.equity, prev ? prev.equity : null, r.year, prevY, !!prev);
    const expl = [
      A.ratio("roa", nOrNull(r.net_profit), avgA.value, { period_span: r.year, comparability_warnings: avgA.warnings }),
      A.ratio("roe", nOrNull(r.net_profit), avgE.value, { period_span: r.year, comparability_warnings: avgE.warnings }),
      A.ratio("cti", nOrNull(r.opex), e.op_income, { period_span: r.year }),
      A.ratio("ldr", nOrNull(r.loans), nOrNull(r.deposits), { period_span: r.year, comparability_warnings: loanComparabilityWarnings(r) }),
      A.ratio("dep_per_branch", nOrNull(r.deposits), nOrNull(r.branches), { period_span: r.year }),
      A.ratio("dep_per_customer", nOrNull(r.deposits), nOrNull(r.customers_k), { period_span: r.year }),
      A.ratio("digital_penetration", nOrNull(r.digital_users_k), nOrNull(r.customers_k), { period_span: r.year }),
      A.growth("deposits", nOrNull(r.deposits), prev ? nOrNull(prev.deposits) : null, r.year, prevY)
    ];
    explainHtml = `<h4 style="margin:14px 0 6px;">Calculated indicators — formulas, inputs &amp; warnings</h4>` + expl.map(x =>
      `<div class="callout" style="margin-bottom:8px;padding:10px 12px;">
        <strong>${esc(x.label)}</strong>: ${esc(x.formatted)}<br>
        <span class="small muted">${esc(x.formula)} · inputs: ${esc(JSON.stringify(x.inputs))}${x.cagr !== null && x.cagr !== undefined ? ` · CAGR (${x.years_span}y): ${x.cagr.toFixed(1)}%` : ""}</span>
        ${x.comparability_warnings.length ? `<br><span class="small" style="color:var(--amber)">⚠ ${esc(x.comparability_warnings.join(" "))}</span>` : ""}
      </div>`).join("");
  }

  document.getElementById("mTitle").textContent = `${r.name} (${r.year})`;
  document.getElementById("mSub").textContent = `${r.sector} · ${r.tier || ""}`;
  document.getElementById("mBody").innerHTML = `
    <p><strong>Row Status:</strong> <span class="pill ${String(r.status).includes("Verified") ? "green" : "amber"}">${esc(r.status)}</span></p>
    <p><strong>Source Document:</strong> ${esc(r.source_title)}</p>
    <p><strong>Page / Section:</strong> ${esc(r.source_page || "Not specified")}</p>
    <p><strong>Reference URL:</strong> ${url ? `<a href="${esc(url)}" target="_blank" rel="noopener" style="color:var(--blue)">${esc(url)}</a>` : "None (local / demo record)"}</p>
    ${conflictHtml}
    ${verificationHtml}
    ${explainHtml}
    <hr style="border:none;border-top:1px solid var(--border);margin:10px 0;">
    <p class="muted small"><strong>Methodology:</strong> Values stored in ETB Millions (customer/digital counts in thousands). Missing or undisclosed values are <strong>null</strong>, never zero. ROA &amp; ROE use the average of opening and closing balances when the prior fiscal year is present. Cost-to-Income = Operating Expense ÷ (Net Interest Income + Non-Interest Income). YoY growth is computed only between consecutive fiscal years; multi-year spans expose CAGR with years_span instead.</p>
  `;
  document.getElementById("srcModal").classList.add("open");
}
function closeModal() { document.getElementById("srcModal").classList.remove("open"); }
document.addEventListener("keydown", e => { if (e.key === "Escape") closeModal(); });

// =====================================================================
// 11. BOOT
// =====================================================================
try {
  const savedTheme = localStorage.getItem(THEME_KEY);
  if (savedTheme === "light" || savedTheme === "dark") applyTheme(savedTheme);
} catch (e) {}
loadData();
updateBanner();
populateSelectors();
initChat();
renderDashboard();
renderSimulator();


// Reused by ROA/ROE detail views: never average the current year with a
// non-adjacent prior available record. Suppress rather than imply a standard
// annual average; the policy for such gaps remains subject to reviewer approval.
function annualAverageBalance(currentValue, previousValue, currentYear, previousYear, hasPreviousRecord) {
  const current = nOrNull(currentValue);
  if (!hasPreviousRecord) return { value: null, diagnostic_code: 'MISSING_ADJACENT_OPENING_BALANCE', warnings: ['MISSING_ADJACENT_OPENING_BALANCE: no verified adjacent opening balance; ROA/ROE suppressed (null, not zero).'] };
  const previous = nOrNull(previousValue);
  const A = analytics();
  const currentStart = A && A.yearStart ? A.yearStart(currentYear) : null;
  const previousStart = A && A.yearStart ? A.yearStart(previousYear) : null;
  if (currentStart === null || previousStart === null || currentStart - previousStart !== 1) {
    return { value: null, diagnostic_code: 'MISSING_ADJACENT_OPENING_BALANCE', warnings: [`MISSING_ADJACENT_OPENING_BALANCE: fiscal years are not adjacent (${previousYear} -> ${currentYear}); ROA/ROE suppressed.`] };
  }
  if (current === null || previous === null) return { value: null, diagnostic_code: 'MISSING_ADJACENT_OPENING_BALANCE', warnings: ['MISSING_ADJACENT_OPENING_BALANCE: opening or closing balance missing; ROA/ROE suppressed (null, not zero).'] };
  return { value: (current + previous) / 2, warnings: [] };
}
