# FinSight Ethiopia — Data Architecture

## 1. Current State

The application has **no database server**. Data lives in:

- Browser `localStorage` (JSON records)
- Repository CSV files used as importable data products

Each record combines institution, fiscal-year financials, operational metrics, and
citation fields in one 20-column row. Calculated indicators (ROA, ROE, CTI, growth rates,
etc.) are computed in the browser by deterministic functions in `js/app.js`.

### Current record fields

| Field | Meaning | Unit |
|---|---|---|
| `name` | Institution name | text |
| `sector` | Commercial Bank / MFI / Coop Union / Central Bank | classification |
| `tier` | Ownership/tier note | text |
| `year` | Fiscal year label | e.g. `2024/25` |
| `assets` | Total assets | ETB millions |
| `deposits` | Customer deposits | ETB millions |
| `loans` | Loans & advances (bank-specific inclusion) | ETB millions |
| `equity` | Total equity | ETB millions |
| `nii` | Net interest income | ETB millions |
| `nonii` | Non-interest income | ETB millions |
| `opex` | Operating expenses (excludes impairments) | ETB millions |
| `net_profit` | Profit after tax | ETB millions |
| `branches` | Branch count | count |
| `employees` | Staff (definition varies by bank) | count |
| `customers_k` | Account holders / depositors | thousands |
| `digital_users_k` | Digital/mobile subscribers | thousands |
| `source_title` | Source document title | text |
| `source_page` | Page/section reference | text |
| `source_url` | Source URL | URL |
| `status` | Synthetic Demo / Pending Review / Verified (Audited) | status |

## 2. Current Data Products

- `data/verified_dataset.json` — **canonical M2 dataset**: `institutions`, `source_documents` (24 citations) and long-format `observations` with per-field page-level citations and per-metric `verification_status`
- `data/verified_dataset.js` — generated browser bundle of the canonical dataset (do not edit by hand)
- `data/sources.csv` — generated citation registry; financial fields blank (`null`)
- `data/dashen.csv` — generated Dashen Bank 2024/25, 2025/26 (each year's own audited report)
- `data/wegagen.csv` — generated Wegagen Bank 2021/22, 2024/25, 2025/26 (parent-bank separate statements)
- `data/boa.csv` — generated Bank of Abyssinia 2024/25 comparatives and 2025/26
- `scripts/build_data.js` — regenerates all derived files from the canonical JSON (single source of truth)
- `js/validator.js` — automated trust & accounting validator (CLI: `node js/validator.js data/verified_dataset.json`)
- `js/analytics.js` — explainable ratio & growth engine (`{value, formatted, formula, inputs, period_span, comparability_warnings, cagr, years_span}`)

Extraction convention: values were converted from reported `Birr'000` to ETB millions
at extraction time; `raw_value` and `raw_unit` are preserved per observation.
Accounting identities (Assets = Liabilities + Equity) and unit-scale checks are
enforced automatically by the validator.

## 3. Gaps Against the Required Data Principles

| Required principle | Current gap |
|---|---|
| Separate financial observations from source documents | Citations are embedded on each record; no source-document entity |
| Preserve original values and reporting units | Original `Birr'000` values are not stored; only converted millions |
| Support fiscal years and exact reporting dates | Fiscal-year label only; no exact period-end date field |
| Support standalone and consolidated statements | No statement-basis field (Wegagen uses separate; basis not recorded for others) |
| Preserve historical restatements and data versions | No versioning; reclassifications (e.g., Dashen deposits) are not tracked |
| Maintain page-level source citations | Page references exist as free text; no structured document/page model |
| Separate reported figures from calculated figures | Reported and calculated values share one record; no explicit flag model |
| Store missing information as null, never invented zero | CSV imports now normalize blanks/invalid numerics to `null` and tests enforce null handling; derived calculations still require complete inputs (see `js/app.js` and `js/analytics.js`) |
| Separate synthetic demonstration data from verified data | Status field exists, but demo and verified data can be mixed in one store |
| Support multiple institution classifications | Single `sector`/`tier` fields; no classification model |
| Record indicator definitions and formulas | Formulas exist in code; no published indicator dictionary in the data layer |
| Administrator review before publishing | Single-user local status field; no review/publish workflow |
| Avoid mixed or incompatible denominators | Mostly ETB millions, but bank-specific definitions (loans, employees, deposits) need documentation |

## 4. Target Data Model

### 4.1 `institutions`

- `id`, `name`, `sector`, `tier/ownership`
- Additional classification fields (bank type, ownership, listing status)

### 4.2 `source_documents`

- `id`, `institution_id`, `title`, `document_type` (annual report, NBE bulletin, etc.)
- `url`, `fiscal_year`, `period_end_date`
- `statement_basis` (`standalone` or `consolidated`)
- `verification_status`, `uploaded_by`, `uploaded_at`

### 4.3 `financial_observations`

One row per institution-year-source-version, with:

- `institution_id`, `source_document_id`, `fiscal_year`, `period_end_date`
- Reported metrics (assets, deposits, loans, equity, NII, non-II, opex, net profit, etc.)
- `original_value` and `original_unit` (as reported)
- `normalized_value_etb_millions` (standardized)
- `is_reported` flag (reported vs calculated)
- `version` and `supersedes_version` for restatements
- `review_status` (`draft`, `review`, `published`)
- Missing values stored as **NULL**

### 4.4 `calculated_indicators`

Computed deterministically at read time using shared functions; definitions published in
`FINANCIAL_INDICATOR_DICTIONARY.md`. Not hand-entered.

### 4.5 `indicator_definitions`

- Indicator name, formula, unit, direction (higher/lower is better), and caveats

## 5. Data Quality Rules

1. Missing = NULL, never invented zero
2. Synthetic demo data stored separately from verified data
3. Every published observation links to a source document and page
4. Accounting identities validated at ingestion (income − impairments − opex = PBT;
   PBT − tax = profit; assets = liabilities + equity)
5. Original values and units preserved alongside normalized values
6. Restatements create new versions; old versions remain auditable
7. Administrator review required before publishing to users

## 6. Migration Path

- **Phase 1 (no backend):** upgrade CSV/JSON schema to the target fields, fix NULL
  handling, add statement basis and version fields, keep browser storage
- **Phase 2 (backend):** move to a managed relational database (e.g., PostgreSQL) with
  the same model when multi-user features are required
- **Phase 3:** document storage and ingestion workflows connected to `source_documents`

No backend migration is part of the current approved scope.

## 7. M2 Governance Rules (Approved Additions)

These rules are mandatory in code and tests when M2 is implemented.

### 7.1 No Raw Heavy PDFs in Git
- Raw PDFs are never committed to `main`.
- Git stores only `source_registry` metadata: title, URL, SHA-256 hash, fiscal period.
- Structured extracted records are stored; local `raw_pdfs/` is listed in `.gitignore`.

### 7.2 Trust Gates
- Strict NULL vs 0: missing information is NULL, never invented zero.
- Mandatory `verification_status`: `unverified` | `pending` | `reviewed` | `verified`, plus `synthetic_demo` for demonstration data. Legacy app labels map: `Verified (Audited)` → `verified`, `Pending Review` → `pending`.
- Automated accounting sanity checks: `Assets ≈ Liabilities + Equity`; `NII = Interest Income − Interest Expense`; unit-scale checks for ETB vs ETB'000 vs ETB millions.

### 7.3 Explainable Ratios
Every calculated metric (ROA, ROE, CTI, LDR, YoY growth, peer share) returns a structured `explanation` object containing:
- exact formula
- exact input values and their observation IDs
- fallback/comparability warnings (closing vs average balance; standalone vs consolidated)

### 7.4 Recoverable Citations
Every reported observation stores the complete citation and review record:
- institution name, indicator name and definition, fiscal year, reporting date
- `document_id`, `source_document_title`, `source_url`
- `pdf_page` (exact page in the PDF), `printed_page` (page number printed on the page)
- `statement_or_section` / `source_table_or_section`
- `verbatim_line_item`, `raw_value`, `raw_unit` (`original_value_with_unit`)
- `normalized_value_etb_millions`
- `verbatim_quote` for qualitative strategy/regulatory claims
- `extraction_method` (automated / manual / reported / calculated)
- `verification_status` (see §7.2), `verified_by`, `verified_date`, `last_reviewed_date`
- `restatement_status` (original / restated), `accounting_basis` (standalone / consolidated / not_specified)
