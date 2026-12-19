# FinSight Ethiopia

![Tests](https://github.com/vouge2017/finsight-ethiopia/actions/workflows/test.yml/badge.svg)

A zero-dependency, offline-ready financial intelligence dashboard for Ethiopian banks, MFIs, and SACCO/cooperative unions. All figures are illustrative synthetic demo data (ETB millions) — not audited bank numbers. Import your own audited NBE / bank / MFI CSVs to replace them.

## Project control and navigation

- `AGENTS.md` — standing operating instructions for coding/research agents.
- `MASTER_EXECUTION_PLAN.md` — approved project sequence and completion rules.
- `PROJECT_STATUS.md` — dated, evidence-based snapshot of current capabilities and blockers.
- `TASK_BOARD.md` — task IDs, states, dependencies, and acceptance criteria.
- `docs/data_factory/DATA_FACTORY_MASTER_PLAN.md` — Data Factory workflow, evidence rules, and DF-01–DF-06 scope.
- `docs/PROJECT_IMPLEMENTATION_AUDIT.md` — measured implementation, dataset and delivery audit.
- `FOUNDER_OPERATING_GUIDE.md` — Windows instructions for the features that exist today.
- `docs/architecture/OPEN_SOURCE_EVALUATION.md` — pinned OSS-001 assessment; no adoption approved.
- Existing domain references: `docs/PRODUCT_VISION.md`, `docs/CURRENT_IMPLEMENTATION.md`, `docs/DATA_ARCHITECTURE.md`, `docs/AI_ARCHITECTURE.md`, `docs/FINANCIAL_INDICATOR_DICTIONARY.md`, and `docs/DEVELOPMENT_ROADMAP.md`.

At the start of a substantial agent session, read the control files first, inspect the current branch/commit/worktree and verify repository facts before acting.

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

The current branch includes M3 from `main` (262 observations across 20 institution-year groups and 30 source documents) plus M4 readiness work. 2023/24 observations exist for CBE, CBO, and Zemen, but that is not a broad peer sample; operational coverage is incomplete and NBE industry aggregates remain unextracted. Do not interpret these records as full-market coverage or publish industry market shares. See `docs/M4_DATA_COVERAGE.md` and the explicitly non-distributable pilot readiness report at `docs/research/ethiopian-banking-competitive-intelligence-pilot-2023-24.md`.

- `data/industry_aggregates.json` is a null-only NBE extraction scaffold; null means unextracted, not zero.
- `data/m4_official_source_urls.csv` registers CBE report URLs found on its official publication page; this is source registration, not extracted/validated bank data.
- `tests/ai_live_questions.json` and `scripts/test_live_ai.js` provide seven provider-agnostic live AI prompts and heuristic safety checks. No provider call is made by CI. Live evaluation requires an authorized API key via environment variables; never commit credentials. Heuristic checks do not prove factual grounding.
- `docs/AI_LIVE_TEST_RESULTS.md` records that live AI testing has not yet run.

## Running tests

Requires Node.js (no packages to install):

```bash
node tests/run.js
```

The suite boots `js/app.js` against a small DOM stub and checks security helpers, CSV parsing/import/export, ratios, simulations, M3 dataset integrity, AI guardrails, and M4 scaffolding. GitHub Actions runs this JavaScript suite on pushes and pull requests.

DF-01's local-only PDF inventory tests use generated temporary fixtures:

```bash
python3 -m pip install -r data_factory/requirements.txt
python3 -m unittest discover -s data_factory/tests -v
```

On Windows, DF-01 inventory and the initial DF-02 page-text candidate extractor have guided launchers at `data_factory/run_inventory.bat` and `data_factory/run_extract_text.bat`; operating instructions are in `data_factory/README.md`. DF-02 preserves per-page text locally but does not perform OCR, financial table/value extraction, review or publication. Neither tool has processed the founder's local document collection.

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

## M3 capabilities (2026-12-19)

- **Real data expansion:** 7 banks with verified data — Dashen, Wegagen, Bank of Abyssinia, Commercial Bank of Ethiopia (2021/22–2023/24, consolidated), Cooperative Bank of Oromia (2021/22–2024/25), Zemen Bank (2022/23–2025/26), NIB International Bank (2021/22–2022/23). 20 institution-year records, 262 observations, 30 source documents. Core audited indicators (assets, liabilities, equity, deposits, net loans, NII, opex, net profit) are complete for every record; operational metrics (branches/employees/customers/digital) for the new banks are still pending and remain `null`.
- **Optional live AI research assistant:** *Ask FinSight* supports OpenAI, Mistral and Gemini through **AI settings** in the research view. The API key is entered by the user and stored only in their browser. A trust-compliant system prompt forces dataset-only answers, per-number citations, formula display and explicit "insufficient data" responses. Without a key (or on any API failure) the app automatically falls back to the offline keyword engine.
- **Validator enhancements:** restatement detection (same institution/year/metric with differing values across reports), duplicate-document flags, >200% YoY growth sanity checks, and a per-institution-year coverage completeness report. The validator currently flags 6 restatement candidates and 3 duplicate-document cases found in the source reports (e.g. CBO 2023/24 and Zemen 2024/25 comparatives).
- **Demo enhancements:** comparison table shows **Best/Worst in group** highlights and per-metric **coverage %**; generated reports include **Methodology, Data Quality & Limitations** and a **Source Reference Appendix** with field-level citations; the banner shows institution count and last-updated date.
- **Tests:** 35 test groups pass, including AI context building, prompt trust rules, citation formatting, API error/fallback handling (mocked transport), restatement flags and report disclosures.
