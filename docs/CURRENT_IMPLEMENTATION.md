# FinSight Ethiopia — Current Implementation

Assessment date: December 2026. Branch assessed: `vibe/restructure-962742`.
This document describes what exists **today**, based on repository inspection and
functional testing. It does not describe planned features.

## 1. Current Implementation Summary

FinSight Ethiopia is currently a **single-page, zero-dependency web application** that
runs entirely in the browser. It provides an executive dashboard, peer benchmarking,
deposit intelligence, a scenario simulator, a rule-based research Q&A panel, a report
builder, and a local data/citation management center.

It includes:

- A synthetic demonstration dataset (8 fictional institutions × 5 fiscal years = 40 records)
- A citation registry of 24 real Ethiopian annual-report/NBE publications (`data/sources.csv`)
- A canonical verified dataset (`data/verified_dataset.json`, M2) with per-field page-level
  citations and per-metric verification statuses for **Dashen Bank**, **Wegagen Bank**, and
  **Bank of Abyssinia** — loaded by default, with a top-bar toggle to the synthetic demo
- An automated trust & accounting validator (`js/validator.js`) and explainable
  ratio/growth engine (`js/analytics.js`)
- An automated test suite (36 test groups, including M4 schema and AI-runner self-tests) and GitHub Actions CI

It does **not** currently include a backend, a server database, user accounts,
an AI/LLM integration, or in-app PDF ingestion.

## 2. Existing Application Architecture

```
index.html          App shell and all six views (static markup)
css/styles.css      Themes, layout, components, print styles
js/app.js           Data, ratios, SVG charts, views, CSV import/export, Q&A engine
tests/run.js        Node test suite with DOM stub (no dependencies)
.github/workflows/  GitHub Actions CI (runs tests on push and PR)
*.csv               Data products: demo template, source registry, verified bank data
```

- **Technology:** HTML, CSS, vanilla JavaScript, browser `localStorage`, inline SVG charts
- **Rendering:** string-built HTML/SVG inserted via `innerHTML`
- **State:** in-memory JavaScript variables plus `localStorage`
- **Backend:** none
- **Database server:** none
- **AI/LLM:** none
- **Hosting:** source on GitHub; static hosting possible via GitHub Pages (not yet enabled)

Views: Executive Dashboard, Compare & Benchmark, Deposit Intelligence, Scenario
Simulator, Ask FinSight & Reports, Data Center & Citations.

## 3. Existing Database Structure

There is no database server. The effective data store is:

### 3.1 Browser storage

| Key | Contents |
|---|---|
| `finsight_eth_demo_v1` | JSON array of institution-year records (`RAW_DATA`) |
| `finsight_eth_mode_v1` | `demo` or `custom` dataset mode |
| `finsight_eth_theme_v1` | `dark` or `light` theme |

### 3.2 Record schema (20 CSV columns)

`name, sector, tier, year, assets, deposits, loans, equity, nii, nonii, opex,
net_profit, branches, employees, customers_k, digital_users_k, source_title,
source_page, source_url, status`

- Monetary fields: **ETB millions**
- `customers_k`, `digital_users_k`: **thousands**
- `year`: fiscal year label such as `2024/25`
- `status`: `Synthetic Demo`, `Pending Review`, or `Verified (Audited)`
- Citations are embedded **on each record** (`source_title`, `source_page`, `source_url`)
  rather than stored as separate source-document entities

### 3.3 Repository data products

- `data/verified_dataset.json` — canonical M2 dataset (institutions, source_documents, observations)
- `data/sources.csv` — 24 citation-only rows (financial fields blank → imported as `null`)
- `data/dashen.csv` — Dashen Bank 2024/25 and 2025/26, generated from the canonical dataset
- `data/wegagen.csv` — Wegagen Bank 2021/22, 2024/25, 2025/26, parent-bank separate statements
- `data/boa.csv` — Bank of Abyssinia 2024/25 (comparatives) and 2025/26

## 4. Working Features (Implemented and Tested)

Verified by `node tests/run.js` (36 groups, also run in CI) and an 11-check smoke test
of every view:

- All six views render and switch correctly
- Executive dashboard: KPIs, ratio cards, trend and ranking SVG charts, automated
  signals, institution snapshot table
- Compare & Benchmark: peer selection, side-by-side metric table, peer averages,
  position pills, comparison chart, automated gap explanation, comparison CSV export
- Deposit Intelligence: KPIs, growth-vs-peer trend chart, benchmark gap sizing,
  rule-based investigation recommendations, simulator handoff
- Scenario Simulator: seven assumption sliders, retained/deployable funds, interest
  income/expense, net contribution, break-even yield, institution presets
- Ask FinSight: six preset queries and institution-specific queries return computed
  answers with source links and charts
- Report Builder: executive brief, deposit memo, and peer benchmarking report;
  print/PDF and copy actions
- Data Center: CSV replace/append import, single-record entry, citation registry,
  CSV template download, full dataset export, demo reset
- Citation modal with verification status and methodology note
- Light/dark theme toggle with persistence
- Security helpers: inline-handler escaping, `http(s)`-only citation URLs,
  CSV formula-injection protection
- Calculation tests: ratio engine, simulator economics, CSV parsing, year sorting

## 5. Partially Working Features

- **Financial institution directory** — selectors and registry exist; no dedicated directory
- **Bank profiles** — report and Q&A profile cards exist; no dedicated profile page
- **Historical database** — local storage and CSVs exist; no server database, versioning,
  or restatement history
- **Financial data explorer** — filters and metric selectors exist; no ad-hoc query builder
- **Financial ranking engine** — rankings exist for selected metrics only
- **Retail banking intelligence** — rule-based suggestions only; no dedicated retail analytics
- **Digital banking intelligence** — digital penetration ratio exists; no dedicated digital module
- **Competitor intelligence** — peer comparison exists; no competitor news/strategy tracking
- **Regulatory research** — NBE publications are registered; no regulatory research workspace
- **Document library** — citation registry exists; no in-app document storage or viewer
- **Saved comparisons/watchlists** — peer selection exists in memory only; not persisted
- **Document ingestion** — CSV ingestion works; PDF ingestion/extraction is not in the app

## 6. Mock or Placeholder Features

- **Demo dataset** — 40 records of fictional institutions, clearly labeled `Synthetic Demo`
- **Ask FinSight "AI"** — deterministic keyword/rule engine, **not an AI or LLM**; it does
  not retrieve documents or generate language-model interpretations
- **Report templates** — fixed structured templates, not customizable publications
- **Simulator** — simplified one-year steady-state model with user assumptions, not a
  full financial model
- **Recommended investigations/actions** — rule-based text suggestions, not advisory workflows

## 7. Missing Business Capabilities

- Banking product intelligence
- Macroeconomic intelligence
- Strategic advisory workspace
- Research and publication center
- Customer research request center
- User accounts and research workspaces
- Real AI/LLM research assistant and document retrieval
- In-app PDF document ingestion and extraction
- Multi-user administration and publishing review
- Subscriptions, data licensing, and data APIs

## 8. Recommended Improvements

1. Fix data-model issues first: missing values must be `null`, not `0`; separate source
   documents from observations; preserve original units and statement basis
2. Complete verified data coverage for the remaining banks and NBE publications
3. Add institution directory, bank profiles, saved comparisons, and watchlists
4. Add in-app document library and ingestion workflows
5. Introduce the AI research assistant in stages with evaluation tests
6. Add the missing intelligence modules and commercial workspaces
7. Complete the premium design/accessibility pass

Detailed mapping: `FEATURE_GAP_ANALYSIS.md`. Data target model: `DATA_ARCHITECTURE.md`.
AI target design: `AI_ARCHITECTURE.md`.

## 9. Dependencies and Recurring Service Costs

**Current:** no runtime package dependencies; Node.js only for tests; GitHub for source
and CI. Recurring cost is approximately zero while hosted as a static site.

**Future (required by the vision):**

- Backend hosting and a managed database
- Object storage for source documents
- LLM API usage (per query/token)
- PDF/OCR document-processing service or library infrastructure
- Authentication, email, and monitoring services

See `COMMERCIALIZATION_PLAN.md` for the cost and revenue model.

## 10. Prioritized Development Milestones

Summary: **(M0) foundation — done; (M1) verified data extraction — in progress;
(M2) data architecture — next; (M3) remaining data; (M4) core intelligence modules;
(M5) document library; (M6) AI assistant; (M7) remaining intelligence modules;
(M8) commercial workspaces; (M9) monetization; (M10) launch/polish.**
Full milestones and exit criteria: `DEVELOPMENT_ROADMAP.md`.
