# FinSight Ethiopia

![Tests](https://github.com/vouge2017/finsight-ethiopia/actions/workflows/test.yml/badge.svg)

A zero-dependency, offline-ready financial intelligence dashboard for Ethiopian banks, MFIs, and SACCO/cooperative unions. All figures are illustrative synthetic demo data (ETB millions) — not audited bank numbers. Import your own audited NBE / bank / MFI CSVs to replace them.

## What FinSight is

- **A financial data company** — creating standardized historical financial information: audited, citation-linked datasets in consistent units, validated against accounting identities
- **A banking research and advisory company** — interpreting that information into peer benchmarking, gap analysis, and professional research reports
- **An AI software company** — automating the discovery, analysis, and delivery of intelligence (rule-based engine today; LLM + RAG pipeline planned)

## Features

- **Executive Dashboard** — KPIs, multi-year trends, institution rankings, automated signals
- **Compare & Benchmark** — side-by-side peer analysis with gap explanations
- **Deposit Intelligence** — growth trends, branch productivity, benchmark gap sizing
- **Scenario Simulator** — what-if economics for deposit mobilization campaigns
- **Ask FinSight** — offline rule-based Q&A over the loaded dataset, with charts in the answers
- **Report Builder** — printable executive briefings (print / save as PDF)
- **Data Center** — CSV import/export, single-record entry, citation registry

## Project structure

```
├── index.html        # App shell (markup only)
├── css/
│   └── styles.css    # All styling, themes, print styles
├── js/
│   └── app.js        # Data, ratio engine, SVG charts, views, CSV import/export
├── tests/
│   └── run.js        # Node test suite (no dependencies)
└── README.md
```

No build step, no framework, no runtime dependencies.

## Getting started

Open `index.html` directly in a browser, or serve the folder:

```bash
python3 -m http.server 8000
# then visit http://localhost:8000
```

Data is stored in your browser's `localStorage`; nothing leaves your machine.

## M4 readiness work (in progress)

This checkout does **not** yet contain the seven-bank M3 data described in the M4 request: the canonical verified dataset currently has three banks with observations, and no 2023/24 bank-year data. M4 must not publish 2023/24 rankings or industry market shares until that gap is closed. See `docs/M4_DATA_COVERAGE.md` and the explicitly non-distributable pilot readiness report at `docs/research/ethiopian-banking-competitive-intelligence-pilot-2023-24.md`.

- `data/industry_aggregates.json` is a null-only NBE extraction scaffold; null means unextracted, not zero.
- `data/m4_official_source_urls.csv` registers CBE report URLs found on its official publication page; this is source registration, not extracted/validated bank data.
- `tests/ai_live_questions.json` and `scripts/test_live_ai.js` provide seven provider-agnostic live AI prompts and heuristic safety checks. No provider call is made by CI. Live evaluation requires an authorized API key via environment variables; never commit credentials. Heuristic checks do not prove factual grounding.
- `docs/AI_LIVE_TEST_RESULTS.md` records that live AI testing has not yet run.

## Running tests

Requires Node.js (no packages to install):

```bash
node tests/run.js
```

The suite boots `js/app.js` against a small DOM stub and checks the escaping helpers, URL filtering, CSV parser, CSV export sanitization, year sorting, ratio engine math, simulator economics, and end-to-end CSV import. A GitHub Actions workflow (`.github/workflows/test.yml`) runs the same suite on every push and pull request.

## Data format

CSV imports use these columns (amounts in ETB millions, customers/digital users in thousands):

`name, sector, tier, year, assets, deposits, loans, equity, nii, nonii, opex, net_profit, branches, employees, customers_k, digital_users_k, source_title, source_page, source_url, status`

Download a template from the Data Center view. Every record carries a source citation with verification status (`Verified (Audited)`, `Pending Review`, or `Synthetic Demo`).

A ready-made [`data/sources.csv`](data/sources.csv) is included: 24 Ethiopian annual-report and NBE publication citations (Dashen, Bank of Abyssinia, Wegagen, NIB, Zemen, Cooperative Bank of Oromia, Hibret, Awash, and the National Bank of Ethiopia). Import it via **Data Center → Upload CSV (Replace)**. It contains citations only — financial fields are blank (`null`, i.e. unknown) pending extraction from the reports.

The canonical dataset is [`data/verified_dataset.json`](data/verified_dataset.json) (M2): long-format `observations` with per-field page-level citations, raw values/units, normalized ETB millions, and per-metric `verification_status` (`verified_audited`, `verified_narrative`, `derived_estimated`, `extracted_pending_review`, `synthetic_demo`). It is the **single source of truth**; `node scripts/build_data.js` regenerates the browser bundle (`data/verified_dataset.js`) and the clean RFC-4180 CSV exports below. The app **boots into the verified Ethiopian dataset by default** and can be switched to the synthetic demo via the top-bar dataset selector.

[`data/dashen.csv`](data/dashen.csv) contains audited figures extracted from Dashen Bank's 2024/25 and 2025/26 annual reports (amounts in ETB millions; loans include IFB financing; employees are permanent staff at year-end; digital users are Super App subscribers). Row-level status is `mixed` because operational fields are narrative and some subtotals are derived — see the JSON for field-level statuses.

[`data/wegagen.csv`](data/wegagen.csv) contains parent-bank (separate, non-consolidated) audited figures for Wegagen Bank for 2021/22, 2024/25 and 2025/26. Notes: Wegagen's statements exclude Net Trading Income from reported operating income (followed as reported; `fx_trading_income` is stored separately); deposits are customer deposits only (excluding interbank deposits); the 2021/22 → 2024/25 span is three years, so YoY growth is suppressed and CAGR with `years_span` is exposed instead.

[`data/boa.csv`](data/boa.csv) contains audited figures for Bank of Abyssinia for 2024/25 and 2025/26 from the 2025/26 annual report. Notes: the 2023/24 report URL returned HTTP 502 at extraction time; 2024/25 figures are the report's comparative column and its operational metrics are **null** (not disclosed, never zero); deposits include interest-free customer deposits; loans are net of provision; 2025/26 customer and mobile-user counts are `derived_estimated` with derivation notes.

## Security notes

- Dynamic values in inline event handlers are JS-escaped then HTML-escaped (`inlineArg`)
- Citation links allow only `http(s)` URLs (`safeUrl`)
- CSV exports neutralize formula-injection cells
- All rendered dataset values pass through HTML escaping

## Roadmap

- Backend integration with shared datasets and user accounts
- LLM + RAG research assistant over uploaded NBE directives and audited PDFs
- Full accessibility pass (keyboard navigation, screen-reader labels beyond chart titles)
