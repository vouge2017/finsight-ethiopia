# FinSight Ethiopia — Project Status

Last verified: 2026-12-19 UTC. Founder reports 198 real PDF extractions on Windows: 18,839 good-text pages across 198 documents; 1,940 balance-sheet candidate pages across 172 documents; 1,141 income-statement candidate pages across 133 documents; 5 files isolated (2 encrypted, 3 page-error documents). Quality outputs reportedly saved under D:\\FinSight\\04_Document_Inventory\\Text_Quality_001. These production statistics and private local outputs are founder-reported, not independently inspected here. PR #19, #20, and #21 are merged. PR #22 is merged. Founder reports 12,653 extracted candidate rows across 173 documents and zero validation passes before alias mapping. The supplied Windows transcript pulled main at `9997e42` (PR #21 merge), before PR #22 merge `5f2c648`, explaining missing HUMAN-001 commands/options; table extraction also lacked optional pdfplumber. Current DATA-003/RESEARCH-001 work adds line-item aliases, strict source-aware peer benchmarks, executive briefs, and launcher integration. Local candidate files remain inaccessible; canonical data was not modified.

## Executive status

FinSight is an Ethiopian financial data, research/advisory, and AI decision-support project. Its static browser application, M3 structured dataset, deterministic analytics, and optional AI research engine are present. PR #7 merged the current M3 reconciliation and M4 readiness scaffolding. M4/M5 work remains incomplete; no claims of live AI validation or customer-ready 2023/24 sector research should be made.

## Repository facts at this session

| Item | Verified value |
|---|---|
| Repository | https://github.com/vouge2017/finsight-ethiopia |
| Session branch | `arena/e1a3b4c0-finsight-ethiopia` (PR #18 merged; this task is being prepared for PR #19) |
| Latest remote main | `e85b029721439fc9ce70cd2122cd1c73f7a87159` (PR #18 merge) |
| PRs #9–#18 | Merged; PR #12 Tests checks failed at merge; PR #17 Ubuntu/Windows tests and PR #18 checks passed |
| Open PRs before this task | None |
| PR #11 final checks | Tests (two jobs) and GitGuardian passed |
| Canonical observations / source documents | 262 / 30 |
| Institution-year groups | 20 |
| Institutional entries | 10 (including CBE, NBE, and directory entries without observations) |
| AI engine | `js/ai_engine.js` present; optional client-side provider calls, not independently live-validated here |
| Current local sprint verification | 68 JS groups; 81 Python DF/research tests (1 expected skip); Python compilation; dataset regression passes at 262 observations / 30 sources / 10 institutions. New alias, benchmarking, and report fixtures are synthetic; no real candidate rows were ingested. |
| PDF files available in this workspace | 0; founder's local Windows collection not accessible here |
| GitHub Pages | Not configured (Pages API returned 404 when checked); hosted application URL did not resolve |

The branch/HEAD values are a dated snapshot; verify them at each session start. No local PDF collection was processed.

## Product pillars

- **FinSight Data:** structured, cited financial and operational data.
- **FinSight Research & Advisory:** evidence-based reports and professional analysis.
- **FinSight AI:** explainable analysis and source-grounded research tools.
- **Shared Data Factory:** acquire, inventory, extract, validate, review, and publish source information.

## Current capability and limitations

- Single-page browser app: executive dashboard, comparisons, deposit intelligence, scenario simulator, Ask FinSight/report builder, data center.
- Canonical M3 data: 262 observations, 30 source documents; seven institutions with financial observations across 20 institution-year groups. The JSON SHA-256 (`814ad6ed6df25eae2b605184226c3cba97d6158bc0f0669d635863f0d5d82d7b`) matches the PR #6 head dataset exactly.
- Observation statuses: 208 verified-audited (reported numeric), 22 verified-narrative, 24 derived, 2 explicitly approximate/estimated (both are included under the schema's combined `derived_estimated` status), and 6 extracted-pending-review with null values.
- Validator and calculations are implemented; validator surfaces six conflicting metric cases across CBO 2023/24 and Zemen 2024/25, plus three duplicate-document candidate groups. They remain unresolved warnings. Current app calculations/rankings and AI retrieval now suppress conflicting metric keys and show the compared source records in detail; human financial review is still required.
- Operational observations for CBE/CBO/Zemen/NIB are not in the structured dataset; NBE industry aggregate values remain null.
- Only three institutions have some populated operational fields (Dashen, Wegagen, BOA; coverage is incomplete/varies by year).
- DF-01 and DF-02 are implemented/tested against synthetic fixtures. Founder reports a real five-report pilot with 5/5 valid PDFs, 5/5 extracted, 0 errors; some pages in each are OCR-review candidates and all five need institution/period classification review. The 198-document run is in progress. These real-run counts are founder-reported, not independently inspected here.
- `data_factory/text_quality_report.py` summarizes per-document good/little/no-text pages and heuristic balance-sheet/income-statement page candidates from DF-02 JSON. `table_extract.py` can run in directory mode using this CSV to extract only indicated pages; outputs remain candidates. Canonical dataset is not written.
- OSS-001 Hire-Your-McK report exists at `docs/architecture/OPEN_SOURCE_EVALUATION.md`; repo pinned code/license inspected, no adoption approved. EXT-002 candidate note at `docs/architecture/PDF_TABLE_EXTRACTION_EVALUATION.md` preliminarily reviews pdfplumber's MIT status/dependency footprint; it is not installed or adopted. An empty gold annotation template exists at `data_factory/gold_pages/annotation_template.csv`; no real-report gold pages or accuracy results exist.
- REP-003 regression gate now snapshots stable institution/source/observation fingerprints, dataset metadata, and institution-year/metric coverage. CI rejects removals or silent edits; additions are allowed. Initial baseline remains `initial_measured_snapshot_review_required` pending owner acceptance.
- ADV-001/002 local evidence adapter emits a deterministic, source-cited candidate JSON packet by fiscal year; unresolved conflicts stay null with alternatives preserved, pending/synthetic observations are not selected, estimated values are explicitly labeled, and publication approval is required. No PPTX/XLSX generation or financial-data changes.
- ADV-005 validator checks evidence packet structure, source references, selected-value provenance, coverage reconciliation, and conflict/pending guardrails. PR #11 merged; publication still requires financial/editorial human review.
- DEC-001 now has an interactive campaign decision-case vertical slice within the existing Scenario Simulator: hypotheses/evidence notes, initiative/segment/proposition/channel plan, editable aggregate assumptions, three scenario sensitivities, ETB-year-based contribution/cost/ROI/break-even, action owners/dates/budgets, target-vs-actual KPIs, management decision and limitations, JSON export. A synthetic example is explicitly labeled; user-entered evidence text is not citation-verified. This is not an end-to-end institution-data-grounded recommendation engine.
- FIN-002 guard: ROA/ROE now suppress when previous available balance is non-adjacent and expose a warning; adjacent-year average calculations remain. First-year closing-balance proxy remains documented and review-required.
- DF-WIN-001: inventory/extraction batch launchers support `py -3` or fallback to `python`; user guide directs project/environment and outputs to D: where needed. Static review/fixture tests only; no Windows execution or real-PDF pilot occurred.
- Full source/data audit is in `docs/PROJECT_IMPLEMENTATION_AUDIT.md`; Windows instructions are in `FOUNDER_OPERATING_GUIDE.md`.
- Current `data/industry_aggregates.json` is a null-only scaffold, not extracted industry data.
- `scripts/test_live_ai.js` is an opt-in evaluation harness; live calls are not evidence of grounded quality without retrieved evidence and human review.
- PR7 pilot readiness document is not a customer-ready competitive intelligence publication.

## Current execution

| Task | State | Evidence / next action |
|---|---|---|
| REP-001 M3 repository reconciliation | ACCEPTED | PR #7 merged; main and PR #6 both measured at 262 observations |
| GOV-001 five project control docs | IMPLEMENTED / REVIEW_REQUIRED | Control files and README navigation created; verify against current repository before acceptance |
| DOC-001 founder's reported document collection | BLOCKED / founder-owned | Source folder/manifest not accessible to this workspace; provide folder or manifest for reconciliation |
| DOC-002 DF-01 inventory utility | IMPLEMENTED / REVIEW_REQUIRED | `data_factory/inventory.py`; CLI and Tk folder picker; outputs tested with synthetic fixtures; Windows acceptance pending |
| DOC-003 PDF integrity/duplicate assessment | IMPLEMENTED / REVIEW_REQUIRED | Header/parser/encryption status, checksums, page/text availability, OCR estimate; no OCR run |
| DOC-004 institution/year coverage | IMPLEMENTED / REVIEW_REQUIRED | Filename candidates plus coverage/exception CSV; classifications are provisional; human review pending |
| DF-01 composite | IMPLEMENTED — REAL DOCUMENT PILOT TESTING PENDING | Ten synthetic-fixture tests pass; founder Windows run on actual financial documents is required before acceptance |
| EXT-001 / DF-02-001 native text extraction | TESTED / REVIEW_REQUIRED | `data_factory/extract_text.py`; seven synthetic tests, pypdf v6.21.4 in temporary venv; real Windows/PDF pilot pending |
| FIN-001 conflict suppression | TESTED / REVIEW_REQUIRED | conflicting metric values excluded from app calculation/ranking rows and AI retrieval; six conflicts remain for human resolution |
| REP-003 dataset regression gate | IMPLEMENTED / REVIEW_REQUIRED | `scripts/check_dataset_regression.js`, `data/dataset_regression_baseline.json`, CI step and adversarial tests; initial snapshot approval remains outstanding |
| ADV-005 evidence packet QA | IMPLEMENTED / TESTED | `scripts/validate_advisory_evidence.js`; 2 test groups cover invalid citations, value-source mismatch/conflict exposure, coverage drift, pending and synthetic evidence |
| DEC-001 retail deposit decision workflow | IMPLEMENTED — VERTICAL SLICE / REVIEW_REQUIRED | Simulator view extended with diagnosis strip, 5-hypothesis evidence tracker (SUPPORTED/CONTRADICTED/INCONCLUSIVE/INFORMATION REQUIRED), conservative/base/optimistic scenario comparison, 5-step action plan, and impact-evaluation guardrails. 5 new test groups pass (58 total). Customer/campaign inputs remain synthetic; no causal claims. Founder review of workflow design required. |
| DEC-001 retail deposit decision workflow | IMPLEMENTED / TESTED / REVIEW_REQUIRED (vertical slice) | Interactive scenario case builder under `Scenario Simulator`; fixture-tested math and UI integration. Need evidence-cited diagnosis bridge, business reviewer/pilot, improved monitoring and impact analysis before operational use |
| FIN-002 non-adjacent ROA/ROE | IMPLEMENTED / REVIEW_REQUIRED | `annualAverageBalance` suppresses gap-spanning averages with warning; adjacent and non-adjacent cases tested; first-year closing-balance proxy still needs policy acceptance |
| DF-WIN-001 Data Factory Windows launcher | IMPLEMENTED / SYNTHETIC-TESTED / WINDOWS-REVIEW-PENDING | Unified menu supports inventory, native text, preliminary reconciliation, folder opening, tests; Python fallback and project venv. Native Windows/Python 3.12.10 remains untested.
| OSS-001 Hire-Your-McK assessment | REVIEW_REQUIRED | Report committed/pushed at `db573e1`; founder/advisor review before any code adoption |
| EXT-007 five-document extraction pilot | READY FOR FOUNDER PILOT / REVIEW_REQUIRED | Founder reports a local collection and workspace; pick five representative reports into `03_Pilot_Documents`; real run and gold references remain pending |
| DF-REPORT-001 advisor and developer reports | IMPLEMENTED / SYNTHETIC-TESTED / REVIEW_REQUIRED | Sanitized clipboard/terminal/PNG/HTML summaries from existing Data Factory outputs; unified-launcher option 6; aggregate-only sharing contract; default output `D:\FinSight\18_Advisor_Reports` | Founder review of the sanitization contract; first real pilot run; PNG rendering requires the newly declared Pillow dependency |
| EXT-002 financial table extraction | PROTOTYPE / SYNTHETIC-TESTED / REVIEW_REQUIRED | `table_extract.py` candidate extractor (optional pdfplumber, MIT, isolated in requirements-table.txt) plus `evaluate_gold_pages.py` metric workflow; dash-vs-zero, negatives, units, note references tested on synthetic fixtures | Founder-run extraction on the five pilot reports; reviewed gold-page annotations; measured metrics before any accuracy statement; no canonical writes |

## Immediate blockers

1. Founder-local reports and registration artifacts remain inaccessible to this repository; share sanitized summaries only after running the pilot.
2. The M3 dataset has incomplete operational measures and no verified NBE industry aggregates.
3. Live AI calls have not been evaluated against a document retrieval context and gold answers.
4. GitHub Pages is not configured.

## Update policy

Update after each substantial accepted task. Record factual state, dated commit, test output, limitations, and next executable task. Do not infer completion from a previous conversation or a placeholder file.


## Update — 2026-12-19 Windows launcher parse repair

- Replaced nested multi-line batch `IF (...)` blocks with label-based control flow and `CHOICE` menu routing in `START_FINSIGHT_DATA_FACTORY.bat`; this prevents cmd.exe from parsing Python's inline conditional-expression parentheses as batch block syntax.
- Added a JS static regression check requiring no multi-line IF blocks, block-closing parentheses, valid startup labels, and choice routing.
- Local tests: 67 JS groups pass; dataset regression passes. Windows workflow will byte-compile/test Python and statically inspect the launcher; no interactive cmd.exe session is available in this workspace.

## Update — 2026-12-19 local Data Factory hardening

- Updated preliminary registry reconciliation: interactive picker mode, official DF-01 path/hash cross-check, absolute/traversal path blocking, and rejection of report output inside the source collection. Added two synthetic regression tests.
- DF-01 and DF-02 now show sequential per-file console progress; extraction isolates file failures and uses atomic temp files beside the selected outputs.
- Unified launcher now asks before dependency installation and launches reconciliation in picker mode.
- Founder guide documents the `D:\FinSight` pilot workflow, expected outputs, optional registry reconciliation, resume limitations and sanitization.
- Validated in this environment: 66 JS groups, 27 Python tests, dataset regression pass, `py_compile` and `git diff --check`. No native Windows or real-PDF run.

## Update — 2026-12-19 — PR #24 implementation status

- The current worktree adds the executive benchmark terminal and interactive campaign-economics HTML exports, a candidate diagnostics CLI, broader IFRS aliases, grouped balance-sheet validation and the benchmarking `--dataset` alias.
- Verification observed: 83 Data Factory tests pass (one expected Pillow skip), 68 JS groups pass, Python compilation and generated inline-JS syntax checks pass, and the canonical dataset regression gate passes at 262 observations / 30 sources / 10 institutions. Local real-document candidate files/PDFs were not available; no real rows were processed and no canonical data changed.
- Interactive finance workspaces are synthetic/output interfaces over benchmark inputs; they do not infer uncovered financial observations, approve candidates, or establish causality. The campaign model carries explicit planning/DiD guardrails.
- PR creation and CI review remain pending.

## Update — PR #25 candidate/UI review fixes

- Implemented user-reported review findings on the active FinSight branch: campaign yield-versus-funding-cost math and scenario multipliers; clearer grouped controls and sensitivity labels; active-metric coverage routing, highest-coverage default year, chart tick labels/legends, status badges and active table CSV export; richer unit/date normalization and noise tags.
- Cross-page balance check is explicitly scoped to Assets/Liabilities/Equity observations from different PDF pages within the same source document, institution and normalized period. It does not combine different source documents.
- Local checkout contained no `candidate_diagnostics.json`, candidate CSV, or PDF. The 12,653/1,514/17.7%/59.4% figures remain user-reported and were not recalculated here. All parsing additions are heuristic review candidates, not approval or extraction accuracy claims.
