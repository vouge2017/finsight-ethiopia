# FinSight Ethiopia — implementation and data audit

**Snapshot date:** 2026-12-19 UTC
**Repository:** <https://github.com/vouge2017/finsight-ethiopia>
**Audit scope:** current local checkout at `db573e1` plus authoritative remote `main` at `e8ffa7757f92b2e87052ca5e8b5ffb143b5eeebd`; canonical dataset hash `814ad6ed6df25eae2b605184226c3cba97d6158bc0f0669d635863f0d5d82d7b`.
**Limitations:** no founder PDFs or acquisition log were available; no native Windows/browser session, production deployment, real-document extraction, or human financial review was conducted. This is an implementation audit, not assurance on the underlying audited reports.

## Current-state supplement — after PR #11 / today's DEC-001 work

This supplements the historical audit below; it does not retroactively convert its fixture checks into real-document validation. Latest fetched `main` is `cc72c2aa3ea310ff689d3f324f204b3484acaa6c`; PR #9, #10, and #11 are merged and no open PRs were listed before today's edits. PR #11 checks passed. The Arena branch was safely fast-forwarded to main before work.

- **DEC-001 vertical slice:** `index.html`, `js/deposit_campaign.js`, and `js/deposit_campaign_ui.js` extend the existing Scenario Simulator with an aggregate retail campaign case: hypothesis/evidence notes, segment/initiative/proposition/channel plan, editable assumptions, conservative/base/optimistic stresses, deterministic unit economics, action and monitoring tables, human decision/risk record, and draft JSON export. A clearly labeled synthetic example is included. This is not linked to customer data or auto-verified bank evidence; it is not a complete decision-intelligence workflow or validated forecast. Before/after monitoring is explicitly not causal impact.
- **FIN-002 guard:** `js/app.js` suppresses ROA/ROE values when the previous available balance is non-adjacent and includes a warning. Adjacent years still use average balances. First-observation closing-balance proxy remains a documented policy item for reviewer confirmation. No canonical values changed.
- **Windows launcher compatibility:** DF-01/DF-02 `.bat` launchers now fall back from `py -3` to `python`, and local instructions recommend project/output placement on D: where C: is constrained. This is statically reviewed only; neither Windows execution nor the private PDF collection was available to the coding environment.
- Latest synthetic verification at time of supplement: 61 JavaScript test groups, 17 Python DF-01/02 fixture tests; dataset regression passes at 262 observations/30 sources/10 directory institutions; canonical validator has zero hard errors and retains existing source-conflict/duplicate warnings. Browser E2E, native-Windows, and real-document validation remain unperformed.

## 1. Executive findings

- The product is a working static browser dashboard with a canonical long-format dataset, deterministic client calculations, CSV import/export, localStorage and optional client-side LLM calls (OpenAI/Mistral/Gemini). It is **not** a multi-user hosted financial intelligence service; no server, authentication, subscription or API exists.
- P0 integrity is comparatively strong in the canonical M3 dataset: 262 observations, 30 source documents, 20 bank-year groups and 10 directory entities. The validator passes with zero hard errors but still reports six comparative-value conflicts and three duplicate-document candidate groups. A passing validator means internal checks passed, not source-level financial review.
- 208 observations are reported audited, 22 narrative, 26 under combined `derived_estimated`, and 6 pending-review nulls. Of the 26 combined derived/estimated, 24 are derived and 2 explicitly estimated in existing project notes. The six null pending observations have no raw value; six source documents have no URL. All observations have source-document IDs, PDF-page values, printed-page values and a verbatim line item; those fields being present does not establish citation correctness.
- A significant model gap remains: 26 `derived_estimated` observations lack explicit input observation IDs in the canonical schema. Current validator checks a derivation note, not machine-verifiable lineage for every derived result.
- Six CBO/Zemen conflict pairs remain unresolved. This session updated `buildRowsFromDataset()` to retain both source records in observation metadata while suppressing differing metric values from the dashboard calculations/rankings; the detail view displays the compared values and pages. Ask FinSight excludes conflicting observation keys from retrieved evidence and reports them in `excluded_conflicts`. This code-level gate is regression-tested, but financial reviewer resolution is still required.
- Ask FinSight is not just a mock: provider integrations and retrieval over the structured dataset are implemented. But live AI has not been run, no narrative-document retrieval/RAG index exists, and the approved evidence set/answer accuracy remains unvalidated. Tests use mocked provider transport and heuristic guardrails.
- DF-01 exists on remote main through merged PR #8. It is an inventory and coverage utility only. This session added an initial DF-02 native text-extraction slice with per-page text, source hash/ID, resumable outputs, error isolation and synthetic tests; OCR, table/financial extraction and real-report quality remain future work.
- OSS-001 was source-inspected at its pinned commit and its report is present. No other listed open-source repos were evaluated here; no third-party code was integrated.
- No publication center, research engagement workspace, PowerPoint/Excel output factory, validated customer deliverable, or customer validation evidence is present.

## 2. Repository and delivery state

| Item | Observed state |
|---|---|
| Remote default branch | `main` |
| Latest remote `main` | `e8ffa7757f92b2e87052ca5e8b5ffb143b5eeebd` (PR #8 merge) |
| Current branch | `arena/e1a3b4c0-finsight-ethiopia` |
| Current local HEAD (audit start) | `db573e1cb89c28af3e8c56e2373a3ca9612770cf` (OSS-001 report commit); branch ahead of `main`, remote branch tracked |
| Working tree at audit start | Clean; a preservation stash remains because untracked files from PR #8 were already present as tracked files after remote rebase. No stash content was dropped. |
| Open PRs at lookup | None. PR #8 was merged 2026-12-19 21:23 UTC. |
| Recent merged PRs | #8 governance/DF-01; #7 M3 reconciliation/M4 scaffolding; #6 M3 real-data/AI assistant; #5 M2 data architecture; #1–4 earlier app/test work. |
| Release | `gh release list` returned no release entries. |
| CI | Latest branch Actions run for the OSS-001 documentation commit succeeded. Earlier PR #8 merge and push runs succeeded. Current-session DF-02 changes require a new run after push. |
| GitHub Pages | `GET /pages` returned 404: Pages not configured. No hosted app URL confirmed. |
| Working app | Local static app: open `index.html` or run `python -m http.server`; no production URL verified. |
| Deployment | No deployment workflow/Pages endpoint found; no active hosted deployment verified. |
| Non-PR development branches | No current active non-merged development PR found. Remote refs visible locally were `main` and this Arena branch. Full orphaned branch audit was not performed. |

The branch note says PR-open status, but GitHub API at audit time showed **no open PR**; PR #8 is merged. Do not assume an active PR solely from the branch note.

## 3. Implementation status by original and expanded module

Status is based on source inspection, current tests and artifacts, not navigation labels. Test references: `node tests/run.js` (45 test groups), `node js/validator.js data/verified_dataset.json`, Python `unittest` in `data_factory/tests` (17 fixture tests after this session's changes). Windows and real financial files were not tested.

| ID | Module | Actual implementation / source evidence | Status and next actionable task |
|---|---|---|---|
| 01 | Executive intelligence dashboard | `js/app.js` computes/display KPIs, coverage, trend and narrative signals over loaded rows | IMPLEMENTED AND TESTED; unresolved metric conflicts are now suppressed and exposed in detail view; improve covered-sample scope; FIN-001 |
| 02 | Institution directory | Directory data in canonical JSON; selectors and filtering in app | PARTIALLY IMPLEMENTED; expand classifications, profile navigation and institution metadata; FIN-002 |
| 03 | Institution profiles | Basic selected institution comparisons, no full source-backed profile page | PARTIALLY IMPLEMENTED; build a profile view with years, statements basis, source coverage and caveats; FIN-002 |
| 04 | Historical financial database | `data/verified_dataset.json`, generated bundle/CSVs; 7 observed banks | IMPLEMENTED; data coverage is narrow and conflicts unresolved; EXT-007/RES-002 |
| 05 | Financial data explorer | Dashboard/comparison views and CSV exports; no generalized query interface | PARTIALLY IMPLEMENTED; typed filters/export with reconciliation; FIN-003 |
| 06 | Peer benchmarking | `renderCompare()` and deterministic ratios | IMPLEMENTED AND TESTED for available measures; definitions and inclusion eligibility need per-indicator gates; FIN-001 |
| 07 | Financial rankings | Selected dashboard/Q&A rankings | PARTIALLY IMPLEMENTED; conflicting metric values now suppressed; still expose covered-set denominator and reviewer-approved eligibility; FIN-001 |
| 08 | Deposit intelligence | `renderDeposits()` and scenario handoff | IMPLEMENTED AND TESTED; operational breadth is sparse and customer/account definitions vary; FIN-004 |
| 09 | Retail banking intelligence | Rule-based prompts/action suggestions only | PARTIALLY IMPLEMENTED; no retail segmentation, account cohort or product data; FIN-004 |
| 10 | Digital banking intelligence | Six digital-user and six customer observations across three banks; ratio in `js/app.js` | PARTIALLY IMPLEMENTED; active vs registered definitions and coverage are incomplete; EXT-002 |
| 11 | Competitive intelligence | Peer analysis and directional comparisons | PARTIALLY IMPLEMENTED; no market moves/news/product intelligence, small sample; RES-002 |
| 12 | Banking product intelligence | No product-level source model/data | NOT STARTED; defer pending demand and lawful source data; COM-001 |
| 13 | Macroeconomic intelligence | Null-only `data/industry_aggregates.json` scaffold | DOCUMENTED BUT NOT IMPLEMENTED; extract/review NBE series; EXT-008 |
| 14 | Regulatory research | NBE citations/source registry only | PARTIALLY IMPLEMENTED; no directive library, amendments or alerting; FIN-005 |
| 15 | Financial document library | `source_documents` and links/citations; no viewer or local file library | PARTIALLY IMPLEMENTED; keep PDFs local, provide authorized metadata/page links; EXT-001 |
| 16 | AI financial research assistant | `js/ai_engine.js`, provider adapters, structured-dataset context, citations/fallback | IMPLEMENTED BUT NOT FULLY TESTED; conflicting metric keys now excluded from retrieved context; live test not run, no narrative retrieval; AI-002 |
| 17 | Strategic advisory workspace | None | NOT STARTED; define engagement workflow and evidence checkpoint; ADV-001 |
| 18 | Financial scenario simulator | One-year deposit campaign model in app | IMPLEMENTED AND TESTED; excludes credit loss, tax, servicing; review assumptions before client use; FIN-006 |
| 19 | Research publication center | No publication catalog/workflow | NOT STARTED; separate from user report generation; RES-001 |
| 20 | Management report generator | Printable report types in `js/app.js` | IMPLEMENTED AND TESTED as browser print output; not a professional editable PPTX/workbook; ADV-003 |
| 21 | Customer research request center | None | NOT STARTED; validate demand before backend work; COM-001 |
| 22 | User research workspace | None; app is local/browser storage | NOT STARTED; avoid SaaS infrastructure before validation; COM-002 |
| 23 | Saved comparisons/watchlists | Peer selection is in-memory only | PARTIALLY IMPLEMENTED; persistence/alerts absent; FIN-003 |
| 24 | Data administration/verification | CSV replace/append, quick add, local registry, validator | IMPLEMENTED AND TESTED locally; no reviewer identity/history/publish gate; VAL-008 |
| 25 | Document ingestion/extraction | CSV import; PDF inventory; new page-text candidate extractor | PARTIALLY IMPLEMENTED; no financial table extraction, OCR or canonical ingestion; EXT-002 |
| 26 | FinSight Data Factory | Plan and tools only; no single integrated application | PARTIALLY IMPLEMENTED; staged local CLI tools; EXT-001/VAL-008 |
| 27 | Automated document inventory | `data_factory/inventory.py`, CLI/Tk and batch launcher | IMPLEMENTED AND TESTED on synthetic PDFs; founder Windows pilot absent; DF-01-PILOT |
| 28 | PDF integrity/duplicate detection | Header/parser/encryption/checksum/duplicates in inventory | IMPLEMENTED AND TESTED on fixtures; complex malformed PDFs need real-world pilot; DOC-003 |
| 29 | Historical document coverage | Filename-based provisional coverage CSV | PARTIALLY IMPLEMENTED; no expected-acquisition reconciliation beyond exact filename manifest; DOC-001 |
| 30 | Financial table extraction | No cell/table extraction from reports | NOT STARTED; EXT-002 after sample/gold set |
| 31 | OCR processing | Inventory estimates likely OCR needs only | DOCUMENTED BUT NOT IMPLEMENTED; choose one OCR stack after sample/license/hardware review; EXT-003 |
| 32 | Narrative intelligence extraction | No source narrative index/extraction | NOT STARTED; page text now available as candidate foundation; EXT-004 |
| 33 | Human financial review/approval | Status flags, no approval workflow/audit trail | NOT STARTED; VAL-008 |
| 34 | Local AI models | No local model runtime integration | NOT STARTED / BLOCKED on hardware/license fit; AI-001 |
| 35 | Financial knowledge base/RAG | Structured dataset context only; no narrative-doc index | PARTIALLY IMPLEMENTED; AI-003 after extraction/citations |
| 36 | Open-source technology evaluation | OSS-001 report at `docs/architecture/OPEN_SOURCE_EVALUATION.md` | SOURCE INSPECTED / LICENSE VERIFIED for target code only; founder/advisor review needed; no other repos assessed |
| 37 | FinSight Advisory Studio | No standalone workflow; report builder is not an engagement studio | NOT STARTED; ADV-001 |
| 38 | Professional PowerPoint generation | None in FinSight; OSS renderer inspected only | NOT STARTED; ADV-003 isolated deterministic prototype |
| 39 | Excel source/calculation workbook | CSV export only; no evidence workbook | NOT STARTED; ADV-004 |
| 40 | Professional research QA | Validator is dataset-oriented, no output QA/reviewer checklist | PARTIALLY IMPLEMENTED; ADV-005 |
| 41 | Release versioning/regression protection | Generated bundle sync and validator; no explicit approved baseline CI test | PARTIALLY IMPLEMENTED; REP-003 |
| 42 | Commercial/customer readiness | No customer validation, subscriptions, paid products or verified full-coverage product | NOT STARTED; COM-001 and product-specific evidence gates |

**Business importance / dependencies:** P0 data integrity, review workflow and evidence traceability are gating for all three pillars. P1 retrieval/output layers can proceed against synthetic data or approved canonical snapshots but cannot bypass review. Subscriptions, accounts and enterprise infrastructure are correctly deferred.

## 4. Canonical dataset measured state

Computed from `data/verified_dataset.json` (not copied from the former status summary):

- 10 institution directory records (7 banks with observations plus Hibret, Awash and NBE entries with no bank-year observations).
- 20 institution-year groups; 262 observation records; 256 populated values and 6 null pending-review values.
- 30 source-document records; 24 have URLs and 6 have no URL. All 262 observations have a source document ID, `pdf_page`, `printed_page`, and `verbatim_line_item` field populated in the JSON; presence is not evidence that citation matching or printed-page accuracy has been independently confirmed.
- Verification states: 208 `verified_audited`, 22 `verified_narrative`, 26 `derived_estimated` (existing notes distinguish 24 derived and 2 estimated), 6 `extracted_pending_review`. No synthetic observations are present in this canonical observation list.
- No NBE industry aggregate financial data is populated in the null-only scaffold. Macro coverage is therefore zero for usable observations.
- Financial reporting observations are concentrated in core balance-sheet/income metrics; operational indicators have 6 each for branches, employees, customers_k and digital_users_k. These six observations are from Dashen (2), Wegagen (3), and BOA (1 each); CBE/CBO/NIB/Zemen operational values are absent.
- No exact duplicate document content was re-hashed from source PDFs in this audit; the validator's three groups are candidate multi-document same institution/year cases, not proven byte-identical files.

### Institution × fiscal year coverage (group observation count)

| Institution | 2021/22 | 2022/23 | 2023/24 | 2024/25 | 2025/26 | Total |
|---|---:|---:|---:|---:|---:|---:|
| Bank of Abyssinia | — | — | — | 14 | 14 | 28 |
| CBE | 11 | 11 | 11 | — | — | 33 |
| Cooperative Bank of Oromia | 11 | 11 | 16* | 9 | — | 47 |
| Dashen Bank | — | — | — | 16 | 17 | 33 |
| NIB International Bank | 11 | 11 | — | — | — | 22 |
| Wegagen Bank | 16 | — | — | 16 | 16 | 48 |
| Zemen Bank | — | 11 | 14 | 13* | 13 | 51 |

`*` Includes alternate comparative-source records; counts are observation records, not unique metrics. Empty cells mean no observations, not zero financial activity. Fiscal-year naming uses available repository labels.

### Institution × indicator populated-value coverage

| Institution | Assets | Liabilities | Deposits | Equity | Net loans | NII | OpEx | Net profit | Total operating income | Branches | Employees | Customers k | Digital users k |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BOA | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 1 | 1 | 1 | 1 |
| CBE | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 0 | 0 | 0 | 0 | 0 |
| CBO | 4 | 4 | 4 | 4 | 4 | 4 | 5* | 4 | 5* | 0 | 0 | 0 | 0 |
| Dashen | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 |
| NIB | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 | 0 | 0 |
| Wegagen | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 3 | 0 | 3 | 3 | 3 | 3 |
| Zemen | 5* | 5* | 5* | 4 | 4 | 4 | 4 | 4 | 4 | 0 | 0 | 0 | 0 |

`*` Includes comparative duplicate records; coverage counts include both own-report and comparative-source observations. Additional income components are sparse (other income 18 records, fee/commission 17, FX trading 14, noninterest income 3, gross loans 1); no standalone integrated macro series. See the canonical JSON for exact source, status, period, and value.

### Missing-source and lineage coverage

- Six of 30 source documents have no URL.
- Six null observations are pending review; raw values are absent as expected for these nulls.
- All observation records include document IDs and page/line fields; statement basis is stored on source document records but has incomplete coverage and must be validated bank-by-bank.
- `input_observation_ids` is not present on the observation schema; 26 combined derived/estimated observations consequently lack machine-linked input lineage. Derivation notes exist for estimated values but are not a substitute for input IDs.
- Financial data completeness is not simply “core fields filled”: CBE has no structured total operating income, and some financial fields/periods use distinct presentation choices. Dashboard-derived `nonii` may be assembled from components; the exact derivation/source should remain labeled.

### Conflicts that remain unresolved

The validator emits 0 errors and 6 warnings for the following pairs. Values are ETB millions, normalized from raw `Birr'000`; both sources are recorded `verified_audited`, but comparative records are not a financial restatement determination.

| Institution / metric | Own report and page | Later report comparative and page | Difference (ETB M) | Current status |
|---|---|---|---:|---|
| CBO 2023/24 other_income | 2,868.482; `doc_cbo_2023_24`, PDF p.39 / printed p.9, “Other operating income” | 1,380.826; `doc_cbo_2024_25`, PDF p.41 / printed p.9, “Other operating income (2024 comparative)” | 1,487.656 | Unresolved reclassification/restatement candidate; net profit noted unchanged in record. |
| CBO 2023/24 total_operating_income | 13,290.979; same own-report page | 11,803.323; same comparative page | 1,487.656 | Likely related to other-income presentation, but exact bridge not established. |
| CBO 2023/24 opex | 10,193.662; same own-report page, “Total Operating Expense” | 8,706.006; same comparative page, “Total Operating Expense (2024 comparative)” | 1,487.656 | Same numeric shift as income; investigate classification/expense presentation; no source-to-source bridge reviewed. |
| Zemen 2024/25 assets | 88,597.686; `doc_zemen_2024_25`, PDF p.42, “Total assets” | 88,366.839; `doc_zemen_2025_26`, PDF p.22, “Total assets (2025 comparative)” | 230.847 | Unresolved comparative difference; possible restatement/reclassification, not proven. |
| Zemen 2024/25 liabilities | 70,163.568; same own-report page, “Total liabilities” | 69,932.721; same comparative page, “Total liabilities (2025 comparative)” | 230.847 | Same assets/liabilities movement with equity and loans unchanged in notes; investigate classification. |
| Zemen 2024/25 deposits | 64,439.347; same own-report page, “Deposits from customers (Net)” | 64,208.501; same comparative page, “Deposits from customers (Net) (2025 comparative)” | 230.846 | Difference within 0.001 ETB M rounding of 230.847; likely linked, still unresolved. |

Possible causes include reclassification, scope/presentation change, correction/restatement, or extraction error. Available JSON metadata alone cannot distinguish them. No evidence inspected here resolves them, so no conflicting values were overwritten or declared resolved. Current app's row mapping prefers own-report noncomparative values; the unresolved comparative records are still available in the record bundle. Add explicit conflict flags and safe eligibility rules before publishing affected rankings or reports (FIN-001/VAL-002).

## 5. Financial methodology and trust findings

**Positive evidence:** `js/analytics.js` is deterministic, exposes formulas/inputs/warnings, suppresses missing/zero-denominator results, avoids treating nonadjacent growth as YoY and exposes CAGR only for positive starting/ending values. `js/app.js` uses average opening/closing assets/equity when a prior row exists, closing balance for first available years, suppresses missing ratios, uses net loans for LDR, and uses customers in thousands consistently for deposit/customer calculation. Scenario calculations are deterministic and UI assumptions are editable.

**Gaps / cautions requiring work:**

1. The app's `getPrevYear()` selects the previous available record. Growth engine suppresses nonadjacent YoY, but ROA/ROE average balance code may still use a stale nonadjacent year as the opening balance (for example Wegagen 2021/22 to 2024/25). Decide within existing methodology whether to use current closing balance plus a comparability warning or suppress the ratio where the opening balance is not adjacent; add tests before changing methodology.
2. This session corrected `enrich()` to require both NII/non-interest income components or fall back to a complete reported total; incomplete income now suppresses operating income/CTI instead of zero-filling a missing component. Regression tests cover both the suppressed and reported-total paths.
3. `buildRowsFromDataset()` now detects differing values for the same institution/year/metric and suppresses them from calculation rows; `js/ai_engine.js` excludes the same conflict keys from model evidence context. The raw observations remain visible with source IDs/pages in the detail view. Re-audit any future export path so it applies the same conflict gate.
4. `peer_share` is a covered-set share, not industry market share. The app shows selected records; public-facing labels/copy must not suggest sector-wide share without compatible NBE denominator and period.
5. Staff, customers/accounts, digital-user definitions and statement bases differ across institutions. Current explanation/caveats are partly in docs/data notes; comparability warnings are not returned consistently with every UI indicator.
6. Operational observations' reported vs derived status and definitions need individual review before customer claims. No active-vs-registered digital distinction is established.
7. Six derived/estimated values lack input observation IDs. Add explicit graph edges and tests before treating formula provenance as complete.
8. Canonical JSON has fields for raw and normalized monetary values, periods, document IDs and page references; some null/status/source fields and statement-basis semantics remain uneven. No append-only revision lineage or approval history exists.
9. `scripts/build_data.js` generates CSVs and browser bundle; tests check synchronization and schema. No approved observation-count/source-count regression baseline is checked by CI.
10. Scenario model expressly omits credit loss, tax and ongoing servicing costs; not a complete bank profitability forecast.

No canonical values or financial indicator definitions were changed in this session. Implemented non-methodology safeguards: null-safe operating income and suppression/flagging of disputed cross-source metrics. A financial reviewer still needs to decide average-balance ROA/ROE behavior across missing/non-adjacent fiscal years.

## 6. Data Factory and document processing status

| Release | State | Actual capability | Remaining work / acceptance |
|---|---|---|---|
| DF-01 inventory | IMPLEMENTED / fixture-tested / real pilot pending | recursive file scan, SHA-256/stable IDs, PDF header/parser/encryption/page/text checks, exact duplicates, filename candidate institution/year, optional exact filename manifest, CSV/JSON registry/coverage/errors/summary, CLI/Tk launcher | 10 original synthetic test cases; Windows and founder-reported local collection not tested. Improve output overwrite protection, expected-year coverage, acquisition failure reconciliation and progress UX. |
| DF-02 native text | IMPLEMENTED / 6 synthetic tests passed in this session | `data_factory/extract_text.py`, per-source-hash page JSON, PDF page index, explicit printed-page footer candidate, keyword section candidates, native text quality label, per-file failure isolation, resume by hash/relative path, CSV errors, run log; no model/network/OCR | Real selectable-text bank PDFs, table structures/financial values, printed page accuracy and Windows test pending. Text is sensitive local output and never canonical. |
| DF-03 observation extraction | NOT STARTED | No financial/operational candidate records produced | five-document reviewed gold set; value/unit/period/line/page precision/recall and review effort; candidate-only staging. |
| DF-04 review | NOT STARTED | No candidate approval UI or immutable correction history | human approval identity/date, approve/correct/reject, conflict resolution and audit trail. |
| DF-05 canonical publish | NOT STARTED | No controlled staged-to-canonical promotion | explicit approval, schema, deterministic build, regression manifest, rollback/version history. |
| DF-06 AI extraction | NOT STARTED | No local model/OCR AI integration | establish native baseline, hardware, commercial licensing, accuracy and time saved before model. |

### Technology selection outcome (proportionate)

- **pypdf**: already declared in `data_factory/requirements.txt`, BSD-3-Clause; used for DF-01/DF-02 metadata/native text. Sufficient for initial extraction baseline, not table structure/OCR.
- **pdfplumber**: CANDIDATE ONLY, not installed or evaluated in this session. A table-layout comparison may be appropriate once actual table pages/gold annotations exist.
- **Docling, PaddleOCR, Tesseract, MinerU, Camelot, MarkItDown**: not evaluated/installed. No quality or license claims made. Select only against fixture and real page requirements.
- No individual PDFs were uploaded, downloaded, committed, or processed. The founder-reported approximately 200 documents are not confirmed as usable PDFs.

## 7. AI and open-source assessment

- Implemented provider set in `js/ai_engine.js`: OpenAI, Mistral, Gemini request paths; browser-held provider key/settings and keyword fallback. API requests are user-authorized, but localStorage/browser compromise risks still exist. No server-side secret vault.
- Tests validate mock provider success/failure and heuristic prompt/citation formatting; `docs/AI_LIVE_TEST_RESULTS.md` explicitly records zero live calls. No narrative retrieval index, grounded document QA set, or citation recall evaluation exists.
- Local inference: none. AI-001 is blocked pending hardware details; no models were downloaded.
- OSS-001: Hire-Your-McK source inspected at `2b393bc611f60e5f052c3ccb0157936045c11f8b`; MIT repo license verified; renderer and workbook concept can run on manually authored JSON without model call; root agents require Anthropic API; native/editable renderer claims are source-visible, but no execution test was performed. Read `docs/architecture/OPEN_SOURCE_EVALUATION.md`.
- No other requested OSS repository was source-inspected, licensed, prototyped or integrated in this session. The broader list remains candidate backlog, not an evaluated catalogue.

## 8. Commercial output readiness

| Proposed product | Current available evidence/capability | Missing/blockers | Earliest credible scope |
|---|---|---|---|
| Ethiopian Banking Competitive Intelligence Report | selected bank audited fields, comparisons, source references | broad sample, NBE aggregates, unresolved conflicts, narrative research, reviewer approval | narrow multi-bank financial brief with explicit coverage and disputed-data exclusion after review |
| Retail Banking & Deposit Performance Monitor | limited deposit and sparse branches/customer fields; simulator | operational coverage, customer definition, pricing/product/customer data | synthetic or institution-authorized pilot with no unsupported peers |
| Individual Bank Intelligence Profile | institution/year financial data and source metadata | full profile history, narrative/risks, document viewer | selected bank profile sourced to reviewed periods |
| Selected Bank Benchmarking Report | deterministic comparisons for some common metrics | comparability review, conflict gate, scope/coverage and professional output | restricted comparable observations with caveat matrix |
| Banking Industry Statistical Workbook | CSV data products and null-only NBE scaffold | verified aggregate denominators, output workbook, reconciled sector series | selected-bank workbook (not industry-wide) |
| Customer-specific Research Report | printable browser report builder | engagement workflow, client-specific approved sources, audit/review and commercial terms | manually reviewed demonstration brief |
| Executive Management Presentation | browser print/PDF only | editable PPTX renderer, evidence adapter, QA and workbook | ADV-003 prototype against approved/synthetic input |
| Scenario/business-case workbook | in-app one-year simulator | no formula workbook; incomplete costs and assumptions | sensitivity spreadsheet only after financial review |

There are no verified original publications/customer deliverables in this audit. `docs/research/ethiopian-banking-competitive-intelligence-pilot-2023-24.md` is an explicitly non-distributable readiness memo, not a published report.

## 9. Proposed 10-task execution queue

| ID | Priority / dependency | Specific next work and output | Acceptance evidence |
|---|---|---|---|
| EXT-001/DF-02-001 | P0; implemented slice | Windows pilot on authorized sample; validate hashes/pages/resume and log; keep output private | founder confirms run, original hashes unchanged, summary/error review |
| REP-003 | P0; independent | checked-in approved baseline and CI regression for obs/docs/groups/coverage | intentional data reduction fails CI; approved baseline update is explicit |
| FIN-001/VAL-002 | P0; financial reviewer on disputes | conflict flags/eligibility for six pairs; prevent unqualified ranking/export/AI use | tests prove disputed points suppressed/caveated; reviewer decision logged |
| FIN-002 | P1; policy clarification | resolve ROA/ROE average-balance behavior across missing/non-adjacent prior years, then test | approved treatment and comparability warning are documented and tested; do not change formula before review |
| VAL-008 | P0; schema | local candidate review queue + approve/correct/reject history | no unapproved observation reaches canonical export; reviewer/date required |
| EXT-002 | P0; five gold examples | table extraction candidate comparison (pypdf baseline vs one table tool) | field accuracy by metric/value/unit/period/page against annotated pages |
| EXT-007 | P1; five reports + reviewers | controlled five-report pilot | report quality, extraction accuracy, review time, error taxonomy logged |
| ADV-001/002 | P1; independent synthetic phase | presentation spec and read-only approved-evidence adapter | each reported/calculated value maps to a dataset observation/calculation ID |
| ADV-003/004/005 | P1; OSS/legal gate for reused dependencies | deterministic editable PPTX/XLSX + QA prototype, preferably a clean independent implementation | native chart editability; exact figure/citation/formula reconciliation; no unresolved points |
| AI-002/AI-003 | P1; golden evidence before live | structured retrieval + abstention/citation evaluation | exact source IDs/pages, no unsupported numbers, human-reviewed gold set |

**Founder-only actions currently required:** run DF-01/DF-02 on their Windows source folder; confirm actual acquisition outcomes; provide (or select locally) five representative source reports and reviewed reference pages; give local hardware details only if/when local model study is desired; financial reviewer decides the six conflict cases. These can be batched; no PDF upload to public Git is needed.

## 10. Decisions that require review

1. **Conflict policy:** whether disputed own-report values may remain usable with labels or must be excluded until source reconciliation; do not change silently.
2. **ROA/ROE comparability for missing adjacent fiscal years:** use ending balance, suppress, or permitted stale-opening interpretation; current code's average may span multiple years.
3. **Financial operating income:** whether to require NII and non-interest income components vs use a reported total for CTI, especially where NBE/bank definitions differ.
4. **OSS adoption:** whether founder/advisor authorizes any isolated third-party renderer prototype; OSS-001 report alone is not adoption permission.
5. **Publication scope:** first deliverable audience, data cut-off, assurance language and reviewer sign-off.

## 11. Audit work performed in current session

- Inspected repository controls, product/architecture/methodology docs, application analytics/validator, canonical dataset, CI/task records, DF-01 code/tests and OSS-001 report.
- Verified remote PR status and current main SHA; PR #8 is merged and no open PR exists at lookup. GitHub Pages is not configured (Pages API 404); no release entries found.
- Ran `node tests/run.js`: 45 test groups pass.
- Ran `node js/validator.js data/verified_dataset.json`: 262 observations, 20 balance-sheet checks, 232 unit checks, 14 profit checks, 60 growth checks, six conflict warnings, three duplicate-case warnings, 0 errors.
- Initial Python test run with system Python failed because `pypdf` was absent (PEP 668 prevented system installation). Created temporary `/tmp/finsight-venv`, installed only the already-declared `pypdf` requirement there (no project runtime/environment files added), then ran `python -m unittest discover -s data_factory/tests -v`: 17 tests passed (10 inventory + 7 native extraction synthetic tests).
- No real PDFs, live AI providers, browser, Windows, PowerPoint or Excel were tested. CI must be rechecked after the current DF-02 changes are pushed.

## 12. Source-of-truth files

- Product and controls: `README.md`, `AGENTS.md`, `MASTER_EXECUTION_PLAN.md`, `PROJECT_STATUS.md`, `TASK_BOARD.md`, `docs/PRODUCT_VISION.md`, `docs/COMMERCIALIZATION_PLAN.md`.
- Data/method: `data/verified_dataset.json`, `data/verified_dataset.js`, `data/sources.csv`, `js/analytics.js`, `js/validator.js`, `docs/DATA_ARCHITECTURE.md`, `docs/FINANCIAL_INDICATOR_DICTIONARY.md`.
- AI: `js/ai_engine.js`, `docs/AI_ARCHITECTURE.md`, `docs/AI_LIVE_TEST_RESULTS.md`.
- Data Factory: `data_factory/inventory.py`, `data_factory/extract_text.py`, `data_factory/tests/`, `docs/data_factory/DATA_FACTORY_MASTER_PLAN.md`.
- Third-party target: `docs/architecture/OPEN_SOURCE_EVALUATION.md`.
