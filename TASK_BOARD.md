# FinSight Ethiopia — Task Board

Updated: 2026-12-19 UTC. Founder reports a prepared D:\FinSight workspace, 18 folders, an approximately 200-report collection and preliminary inventory/copy CSVs. These local inputs are not accessible here; actual counts and PDF quality remain unknown. Status labels reflect observed progress, not aspiration.

**Status vocabulary:** `NOT_STARTED` · `READY` · `IN_PROGRESS` · `BLOCKED` · `IMPLEMENTED` · `TESTED` · `REVIEW_REQUIRED` · `ACCEPTED` · `RELEASED` · `DEFERRED`. Existing historic rows may retain legacy labels pending reconciliation.

## P0 — Project control and evidence pipeline

| ID | Task | State | Depends on | Acceptance criteria |
|---|---|---|---|---|
| REP-001 | Reconcile M3 data against GitHub PR history | ACCEPTED | — | PR #5/#6/#7 verified; main and PR #6 counts measured; discrepancy explained. PR #7 merged. |
| GOV-001 | Establish five project control documents | IMPLEMENTED / REVIEW_REQUIRED | — | Root master plan, agent instructions, status, task board, and linked Data Factory plan exist; current repository facts are accurate. |
| DF-01 | Local PDF inventory, integrity and coverage pilot tool | IMPLEMENTED — REAL DOCUMENT PILOT TESTING PENDING | DOC-002/003/004 | Synthetic fixture suite passes; actual Windows pilot pending. No user reports processed remotely. |
| DF-WIN-001 | Support founder Python command and non-C: output | IMPLEMENTED / STATICALLY REVIEWED | Windows local pilot | Both `.bat` launchers prefer `py -3` but fall back to `python`; CLI accepts quoted paths; README/guide recommend project/output on D: where C: space is limited. Native Windows execution remains untested. | Founder runs launcher and reports only aggregate result/status; no PDF upload needed. |
| DF-01-PILOT | Founder runs scanner against a small authorized PDF sample on Windows | PILOT REPORTED / REVIEW REQUIRED | DF-01 | Founder reports 5/5 PDFs valid, 5/5 native text extracted, 0 errors; each has some likely-OCR pages and all 5 need classification review. The 198-PDF run is ongoing. Outputs are not available to this repo for independent review. |
| DOC-001 | Complete founder's acquisition of approximately 200 reported document candidates | BLOCKED / founder-owned | User's Windows acquisition | Manifest and execution log reconcile every candidate; files remain outside public Git. Do not claim documents were downloaded or scanned until supplied. |
| DOC-002 | Implement local PDF inventory utility | IMPLEMENTED / REVIEW_REQUIRED | — | Folder picker/CLI, recursive scan, stable IDs/checksums, pypdf metadata, CSV+JSON exports; tested with synthetic fixtures. Windows execution remains user validation. |
| DOC-003 | Assess PDF validity and text/OCR needs | IMPLEMENTED / REVIEW_REQUIRED | DOC-002 | Corrupt/empty/encrypted/readable files reported; page text availability estimate; OCR is not performed. |
| DOC-004 | Generate institution/year coverage and exceptions | IMPLEMENTED / REVIEW_REQUIRED | DOC-002 | Provisional filename candidates, coverage CSV, and exceptions generated; user must review ambiguous classifications. |
| REP-003 | Add dataset regression gate | IMPLEMENTED / REVIEW_REQUIRED | Current canonical M3 snapshot | `scripts/check_dataset_regression.js`, `data/dataset_regression_baseline.json`, CI and tests detect missing/changed institutions, sources, observations, and coverage; additions allowed. Initial measured baseline is explicitly marked owner-review-required, not approved. |

## P1 — Extraction and review (do not start bulk publishing before pilot)

| ID | Task | State | Acceptance criteria |
|---|---|---|---|
| EXT-001 / DF-02-001 | Page-mapped native PDF text extraction | FOUNDER PILOT REPORTED / REVIEW_REQUIRED | Founder reports 5/5 native-text extracted and 0 errors; full 198 run underway. Real outputs not available here; image/no-text page flags need review. |
| EXT-002 | Financial/operational table extraction pilot | BLOCKED on sample PDFs | Compare against reviewer-annotated gold samples; report value, unit, period, and citation accuracy. |
| EXT-003 | Selective OCR | TODO | Only image pages processed; confidence and review warnings retained. |
| VAL-001 | Financial standardization and validation | IN_PROGRESS / existing validator | Preserve raw/normalized values, nulls, statement basis, restatements, and warnings. |
| HUMAN-001 / VAL-008 | Human review workflow | IMPLEMENTED / REVIEW_REQUIRED | Batch validations plus explicit interactive approval and guarded additive ingest; analyst must still verify real extraction, source registrations, and financing judgments. |
| DF-REPORT-001 | Advisor/developer report generator (clipboard, terminal, PNG, HTML) | IMPLEMENTED / SYNTHETIC-TESTED / REVIEW_REQUIRED | DF-01/DF-02/reconciliation outputs | Sanitized aggregate-only summaries; clipboard independent of PNG; NOT_AVAILABLE for unmeasured metrics; launcher option 6; PNG needs declared Pillow. | Founder reviews sanitization contract; run after the five-report pilot; never presents processing as financial verification |
| EXT-007 | Five-document evaluation pilot | READY FOR LOCAL PILOT / REVIEW_REQUIRED | Founder reports local reports and workspace prepared; select five representative reports. Need reviewed gold references and measured accuracy/review effort; no real PDFs processed by repository session. |

## P1 — AI and customer validation

| ID | Task | State | Acceptance criteria |
|---|---|---|---|
| AI-001 | Assess local model hardware fit | READY / DEFERRED behind data reliability | Founder supplied Windows 64-bit, i5-1135G7 (4C/8T), 7.8 GB RAM, Iris Xe, C: 6.4 GB free, D: 237.6 GB free. Evaluate license/fit only if local AI becomes priority; do not install a model or block Data Factory work. |
| AI-002 | Validate live research AI with retrieval context | BLOCKED | Golden evidence set, citation matching, factual answer tests, abstention tests, and human review; provider smoke tests alone do not qualify. |
| RES-002 | Produce first customer-ready research publication | BLOCKED on comparable reviewed data | Coverage/methodology/citations, no unsupported sector claims, financial review and release approval. |
| COM-001 | Interview prospective bank users | TODO | Document buyer, workflow, baseline time, trust needs, and pilot success measures before broad feature expansion. |

## P2 — Later, after evidence and customer demand

- Expand shared SaaS workspaces, authentication, APIs, subscriptions, industry-wide analytics, and regional coverage only after security, demand, and cost decisions.
- Create additional planning documents only when corresponding work is approved and relevant.

## Additional executable workstreams (2026-12-19)

| ID | Objective / business value | State / priority | Dependencies / responsible party | Deliverables and acceptance criteria | Blocker / next action |
|---|---|---|---|---|---|
| EXT-001 / DF-02-001 | Page-mapped native PDF text extraction; local searchable evidence foundation | TESTED / P0 | Python + declared pypdf; coding agent; founder for Windows pilot | Per-document JSON with source hash, page index/text, candidate printed pages/sections, quality label; resumable; failure isolation; synthetic tests pass; no canonical write | Run launcher on authorized local sample; then review errors/text quality |
| DF-03 | Isolated review of encrypted and page-error extraction outputs | IMPLEMENTED / TESTED / P1 | Existing local DF-02 outputs | `data_factory/isolate_errors.py` produces JSON/CSV manual-review summary; malformed outputs isolated; no password attempts, OCR, or source mutation | Run against completed local extraction and manually review findings |
| FIN-001 / VAL-002 | Detect and suppress unresolved cross-source financial conflicts from calculations, rankings and AI evidence | IMPLEMENTED / REVIEW_REQUIRED / P0 | Canonical observations; coding agent; financial reviewer for resolution | UI/AI suppress conflicting institution-year-metric values; detail/report view preserves both source IDs/pages; regression test passes; reviewer reviews all six differences | Review CBO/Zemen source pages and record decisions; ensure future exports reuse eligibility gate |
| FIN-002 | Clarify and test ROA/ROE average-balance behavior across missing/non-adjacent fiscal years | IMPLEMENTED / REVIEW_REQUIRED / P1 | Existing financial indicator dictionary | App averages only verified adjacent-year balances; when the opening balance is absent (including first available year) or non-adjacent, ROA/ROE are null with diagnostic `MISSING_ADJACENT_OPENING_BALANCE`. Missing line items remain null for operating income, opex and CTI; no historical balance fallback. | Financial reviewer to confirm policy; verified comparative restatement columns can qualify as opening balance when provenance and adjacency are confirmed. |
| EXT-002 | Financial/operational table extraction pilot | PROTOTYPE / REAL-PAGE EVALUATION BLOCKED / P0 | Five local PDFs + reviewer-annotated gold pages; local originals need not be uploaded | Optional pdfplumber extractor accepts one PDF or a directory with DF-02 JSON/CSV report; extracts listed BS/P&L/cash-flow pages, resumes by skipping existing outputs, preserves evidence and emits `candidate_not_verified`; normalizer creates review-only date/unit/statement hints; synthetic tests only. | Run selected-page batch on local reports, review candidates and annotate gold pages; no real-document accuracy claim yet |
| EXT-003 | Selective OCR | READY / P1 | DF-02 text quality and licensed OCR choice | Optional OCR only for chosen no-text pages, coordinates/confidence logged; verify language/hardware/license; text/native-vs-OCR provenance | Technology/license review before dependency addition |
| HUMAN-001 / VAL-008 | Human-in-the-loop verification and guarded ingestion | IMPLEMENTED / TESTED / REVIEW_REQUIRED / P0 | Candidate CSV, local source PDFs, canonical registry, reviewer | `verify_candidates.py` validates accounting, scale, adjacency and source evidence; batch pass is not an approval, interactive requires reviewer ID; additive ingest is dry-run by default and regression-gated on apply | Run on authorized local candidates; register new sources and review checks before apply |
| DATA-003 | Ethiopian bank statement line-item alignment | IMPLEMENTED / TESTED / REVIEW_REQUIRED / P1 | Local candidate rows and reviewer | Explainable alias mapping to canonical metrics with confidence; low-confidence/unknown rows stay review-only | Review alias suggestions against local bank report terminology and tune via fixtures |
| RESEARCH-001 | Cross-bank benchmark/advisory report | IMPLEMENTED / TESTED / REVIEW_REQUIRED / P1 | Verified canonical observations; no customer data | Same-year covered-bank rankings/percentiles, adjacent-only ROA/ROE, CTI; CASA/term and NIM remain null if source inputs absent; HTML/Markdown brief labels synthetic campaign examples | Financial/editorial reviewer validates comparability, coverage caveats, and labels before external use |
| REP-003 | Dataset regression baseline | IMPLEMENTED / REVIEW_REQUIRED / P0 | Canonical dataset; owner acceptance of initial snapshot still pending | `scripts/check_dataset_regression.js`, initial measured manifest and CI check; fails on removals/silent edits; additions allowed; update requires explicit reason | Founder/reviewer accepts or revises initial baseline policy; continue using the gate meanwhile |
| OSS-001 | Hire-Your-McK technical/license evaluation | REVIEW_REQUIRED | Completed report pinned to commit | Founder/advisor decision recorded before reuse; report itself does not approve adoption | Review `docs/architecture/OPEN_SOURCE_EVALUATION.md` |
| ADV-001 | Advisory output specification | IMPLEMENTED / REVIEW_REQUIRED / P1 | Canonical schema and existing trust rules | JSON schema contract is implemented in `scripts/build_advisory_evidence.js`; candidate artifact, provenance, conflicts, nulls, estimates and publication guardrails are explicitly modeled | Financial/editorial reviewer approves labels and required output fields before client publication |
| ADV-002 | Financial evidence adapter | IMPLEMENTED / REVIEW_REQUIRED / P1 | Canonical observations; no external package | `scripts/build_advisory_evidence.js` creates deterministic, cited JSON packets; conflicts are null/excluded, pending/estimated states labeled, no market share; synthetic and canonical tests pass | Financial reviewer confirms output labels and source-eligibility policy; no publication/PPTX claims |
| ADV-003 | Editable PowerPoint generation | READY / P1 | ADV-001/002; license decision for renderer | Deterministic no-LLM PPTX; native editable charts; machine-checked values/source mapping | Isolated prototype; no copied external code pending approval |
| ADV-004 | Excel sources/calculations workbook | READY / P1 | ADV-001/002 | Formula/source workbook reconciles exactly with calculation engine and report spec | Bundle workbook only after tests |
| ADV-005 | Financial presentation QA | IMPLEMENTED / TESTED / P1 | ADV-001/002 candidate evidence packet | `scripts/validate_advisory_evidence.js` checks packet structure, coverage, citations and source-to-value consistency; rejects exposed conflicts and requires review guardrails; tests include corrupt citations, coverage drift, conflicts, pending and synthetic candidates | Extend only if new presentation formats are introduced; human publication review still required |
| DEC-001 | Retail deposit mobilization decision workflow | IMPLEMENTED — VERTICAL SLICE / REVIEW_REQUIRED / P1 | Existing bank-level public data; customer/campaign data is synthetic until authorized | Simulator view extended with: diagnosis strip (peer comparison + gap signal), 5-hypothesis evidence tracker with status dropdowns, conservative/base/optimistic scenario comparison with ROI, 5-step investigation action plan, and impact-evaluation guardrails (before-and-after ≠ causal). 5 new test groups pass. | Founder/SME review of workflow design and hypothesis list required before operational use; statuses stored in browser localStorage only |
| AI-001 | Local model hardware fit | BLOCKED / P1 | Founder hardware specification | Candidate evaluation includes license, speed, memory, accuracy, reviewer effort | Founder provides specs only when convenient; deterministic work continues |
| DEC-001 | Retail deposit mobilization decision workflow | IMPLEMENTED / TESTED / REVIEW_REQUIRED / P1 (vertical slice) | Existing application/simulator; no customer data dependency | Scenario Simulator now has a decision-case builder for hypotheses/evidence notes, user-selected initiative, proposition/channel draft, editable aggregate assumptions and three stress cases, contribution/cost/ROI/break-even, action owners/dates/budgets, KPI targets/actuals, decision/risk record and JSON export. Synthetic example is explicitly marked. Automated math/validation/HTML tests pass. | DEC-002: attach verified bank-level diagnosis and citations directly, show coverage/comparability and source conflicts; business pilot/reviewer validation remains needed. Current notes typed by user are not citation-validated. |
| AI-001 | Local model hardware fit | READY / DEFERRED / P2 | Founder supplied Windows/i5-1135G7/7.8 GB/Iris Xe and C:/D: free-space details | Candidate evaluation would require license, speed, memory, accuracy and reviewer-effort assessment | Do not install models now; reconsider only if local AI is prioritized; other work continues independently |
| AI-002 | Grounded AI evaluation | BLOCKED / P1 | Golden cited evidence set, retrieval and authorized API | factual/citation/abstention tests + human review | Prepare retrieval fixtures independently; live calls not run |
| RES-002 | First customer-ready research publication | BLOCKED / P1 | Comparable reviewed data and scope | Coverage, sources, caveats, expert review and explicit release approval | Do not repurpose non-distributable pilot readiness memo as publication |
| COM-001 | Customer validation | READY / P1 | Interview access | Buyer/workflow, baseline, trust needs and pilot metric documented | Schedule advisor/customer interviews |

## Current execution queue

1. **FIN-001 / VAL-002:** human review of six CBO/Zemen conflict pairs; no cloud access to original PDFs, so the app suppresses them pending source decision.
2. **REP-003 review:** owner/advisor reviews the measured baseline policy; acceptance is not inferred. The CI gate is active meanwhile.
3. **DEC-001 review:** founder/SME reviews the implemented vertical slice (diagnosis, hypotheses, scenarios, action plan, guardrails) in the Deposit Decision Workflow view; provide feedback on hypothesis list and workflow design.
4. **DEC-002:** connect the campaign case builder to selected institution/year bank-level deposit/customer/branch evidence with citations and coverage/comparability warnings; never translate a peer gap directly into a campaign target.
5. **DF-01-PILOT / DOC-001:** founder runs inventory on the local collection using the unified `START_FINSIGHT_DATA_FACTORY.bat` launcher; reconciles actual acquisition outcomes; keep PDFs/registry private.
6. **EXT-001/DF-02-001:** founder reviews DF-02 page text on an authorized local sample using the fixed `.bat` launcher.
7. **FIN-002:** decide ROA/ROE average-balance treatment when the prior available year is not adjacent before changing formulas.
8. **EXT-002/EXT-007:** compare table extraction against five authorized reports and reviewer-annotated gold values.
9. **VAL-008:** design reviewable candidate-observation workflow without changing canonical records.
10. **ADV-003/004:** evaluate approved/licensed paths for editable PPTX and audited source/calculation workbook.
11. **AI-002/003:** build evidence-backed golden Q&A fixtures and abstention tests before live provider evaluation.

## Completion evidence — 2026-12-19

- PR #10 merged to `main` at `6edeb024da1c14d8fdaa0562e742fba0332472a9`; PR #11 merged at `cc72c2aa3ea310ff689d3f324f204b3484acaa6c`. Tests and GitGuardian passed on both. PR #10 contains REP-003/ADV-001/002 and a separate standalone EthioPayroll concept; no EthioPayroll integration into FinSight.
- **REP-003:** `node scripts/check_dataset_regression.js` passes on 262 observations, 30 source documents and 10 institutions. Unit tests cover unchanged baseline, additions allowed, removals, edits and metadata changes. Initial measured manifest remains review-required; no owner approval asserted.
- **ADV-001/002:** deterministic evidence packet tested on CBO 2023/24; three conflicting metrics were null/excluded with alternatives retained. No customer-ready publication or canonical financial update was produced.
- **ADV-005:** packet validator checks structure, coverage, citations, conflict exclusion and selected-value/source reconciliation. PR #11 merged to main; pending/synthetic fixture data cannot become selected evidence.

## Completion evidence — 2026-12-20

- **DEC-001 vertical slice (PR #12):** Simulator view renamed to "Deposit Decision Workflow" and extended with: (1) diagnosis strip showing deposit growth/customer growth/deposit-per-branch/deposit-per-customer vs. peer averages with gap signal callout; (2) 5-hypothesis evidence tracker with SUPPORTED/CONTRADICTED/INCONCLUSIVE/INFORMATION REQUIRED status dropdowns persisted to localStorage; (3) conservative/base/optimistic scenario comparison table with ROI on cost; (4) 5-step investigation action plan; (5) impact-evaluation guardrails callout warning that before-and-after ≠ causal impact, plus suggested KPI list.
- **Deposit campaign case builder (PR #13):** Added "Retail Deposit Mobilization — Campaign Case Builder" to the simulator view. Calculates expected reached/responding/funded cohorts, balance exposure in ETB-years, contribution, incentives/fixed costs, net contribution, ROI and break-even margin; compares conservative/base/optimistic stress multipliers; captures hypothesis/evidence notes, initiative/segment/proposition/channels, action owners/dates/budgets, aggregate KPI target/actual, human decision and JSON draft export. No customer record storage, automatic recommendation, source-text verification or causal estimate.
- **FIN-002 (PR #13):** gap-spanning ROA/ROE denominators now suppressed with a warning; adjacent opening/closing balances averaged. First-year closing-balance proxy is explicitly labeled in warnings and methodology docs; approval remains with financial reviewer.
- **Data Factory launcher fix (PR #12):** `run_inventory.bat` and `run_extract_text.bat` now auto-detect Python — try `py -3` first, fall back to `python` on PATH.
- **Unified Data Factory launcher (this session):** New `START_FINSIGHT_DATA_FACTORY.bat` provides a menu-driven interface (Inventory, Extract Text, Reconcile Registry, Open Folder, Run Tests). Automatically detects Python, sets up venv, installs pypdf.
- **Registry reconciliation adapter (this session):** New `reconcile_registry.py` reads preliminary registry CSVs (e.g. `FinSight_Document_List.csv`), validates columns, resolves paths, recalculates SHA256, identifies MATCHED/CHANGED/MISSING files, optionally cross-references official DF-01 inventory. Read-only; never promotes preliminary IDs to canonical.
- **Merge corruption repair (this session):** Fixed git merge artifacts (branch names embedded as literal text) in `js/app.js`, `index.html`, `PROJECT_STATUS.md`, `TASK_BOARD.md`, `data_factory/README.md`, `FOUNDER_OPERATING_GUIDE.md`, and both `.bat` launchers. Restored correct function placement for `renderCampaignCase()`.
- **Verification:** 66 JS test groups pass; 25 Python DF-01/02/reconcile tests pass (pypdf in venv); dataset regression check passes (262 observations, 30 sources, 10 institutions). All synthetic/fixture-based — no real PDFs processed, no native-Windows testing performed.

## Update — 2026-12-19

PRs #9–#15 are merged. `origin/main` is `3395b3ca029b74a4e28f8b985c3de7ba1f560b0e`; no PR was open at latest check. PR #12 merged despite failed Tests checks; PR #11 Tests (two jobs) and GitGuardian passed. PR #14 and #15 both delivered the unified launcher/reconciliation work; their duplicate implementation was subsequently in main.

This working branch adds reconciliation hardening and founder guidance: official inventory SHA-256 comparison; path traversal and output-under-source safeguards; picker mode; install consent; synthetic regressions. Validation: 66 JS test groups, 27 Python tests, dataset regression PASS, Python compile and whitespace checks PASS. No Windows or real PDF tests.

Founder reports D:\\FinSight preparation, 18 folders, approximately 200 reports and preliminary CSV/JSON artifacts. This is founder-reported state only; exact counts, document identities and readability are unknown until the local pilot results are reviewed.

## Update — 2026-12-19 — Windows launcher bug report

- User reported cmd.exe message `is was unexpected at this time.` immediately after Python detection.
- Rewriting startup/menu branching to avoid parenthesized multi-line IF blocks, which can misparse parentheses in inline Python expressions; uses labels and CHOICE.
- Added Node and Windows CI static regression checks. Linux tests pass; Windows job checks Python modules and launcher text patterns but does not execute the interactive batch menu. Native batch execution still needs founder verification.

## Update — current audit, 2026-12-19

PRs #14–#18 are merged; latest main is `e85b029721439fc9ce70cd2122cd1c73f7a87159`. PR #18's cmd.exe startup repair passed Ubuntu tests, Windows Python 3.12/static launcher checks, and GitGuardian. The present branch work adds DF-02 quality reporting, selected-page EXT-002 batch mode, and CLI alias consistency; PR #19 is to be created after checks. Founder reports the 5-document pilot succeeded with 0 errors; no PDFs were accessed by this repository environment and no canonical data changed.

## Update — 2026-12-19 — DF-02 quality triage and selected-page EXT-002

- Founder reports pilot 5/5 valid, 5/5 extracted, 0 errors; likely-OCR pages exist in all five and classification review remains for all five. Full 198 run is in progress, not independently verified.
- Added `text_quality_report.py` (per-document page counts/page numbers, statement-page keyword candidates, OCR-review candidates, and concise copyable aggregate).
- Extended EXT-002 to select 1-based page lists or batch-run only likely balance-sheet/income-statement page candidates from the text-quality CSV. Results are `candidate_not_verified`; no canonical dataset changes.
- Aligned `--input`/`--output` where applicable while retaining prior flags (`--pdf`, `--documents`, `--candidates`, `--extraction`).
- Fixture tests verify quality categories, statement page candidates, selected-page-only behavior, errors for invalid page selection and CLI compatibility. Native Windows data was not accessible.

## Task completion record

For each task record: code/files, fixture/source inputs actually used, test command/results, limitations, reviewer/approval needs, and date. Scaffolding, empty schemas, or a plan alone never satisfies acceptance.

## PR #24 — review pending

| ID | Task | State | Evidence / remaining limitation |
|---|---|---|---|
| RESEARCH-002 | Institutional benchmark and campaign workspaces | IMPLEMENTED / REVIEW_REQUIRED | Self-contained HTML/CSS/inline JS; static generation, JS syntax, existing app tests pass. Browser interaction/accessibility and stakeholder design review remain needed. |
| DATA-004 | Candidate label and validation diagnostics | IMPLEMENTED / REVIEW_REQUIRED | Alias matcher, grouped 1% balance identity, hash-cached PDF verification, read-only CSV diagnostics; synthetic fixtures only, real candidate data inaccessible. |
| RESEARCH-003 | Benchmark CLI dataset alias | TESTED | `--dataset` accepted as alias for `--input`; CLI fixture uses canonical dataset. |

## PR #25 — review fixes in progress

| ID | Task | State | Evidence / remaining limitation |
|---|---|---|---|
| RESEARCH-002-R | Campaign model and institutional terminal review corrections | IMPLEMENTED / TESTING | Yield/spread math, scenario multipliers, grouped controls, active coverage, labeled chart ranges, export and statuses; generated browser workspaces need stakeholder re-review. |
| DATA-005 | Candidate scale/date/noise diagnostics | IMPLEMENTED / TESTING | Birr/ETB scale variants, Gregorian/date headers and EC notes, IFRS 9/quarterly noise tags; no actual candidate CSV was available for recalculating founder-reported rates. |
| DF-BS-XPAGE | Cross-page statement identity | TESTED / REVIEW_REQUIRED | Reconciles different PDF pages grouped within one document/institution/period; never aggregates across source documents. |
