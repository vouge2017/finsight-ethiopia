# FinSight Ethiopia — Project Status

vibe/dec-001-workflow-341f72
Last verified: 2026-12-20 UTC · PR #11 merged to `main` at `cc72c2aa3ea310ff689d3f324f204b3484acaa6c`. DEC-001 deposit-mobilization decision workflow vertical slice implemented (diagnosis strip, hypothesis tracker, scenario comparison, action plan, impact-evaluation guardrails). Data Factory `.bat` launchers fixed to auto-detect `python` when `py` launcher is unavailable.
Last verified: 2026-12-20 UTC · Latest `main` is `cc72c2aa3ea310ff689d3f324f204b3484acaa6c` (PR #11 merge). PRs #9, #10 and #11 are merged. Today's DEC-001/FIN-002/DF-WIN-001 changes are submitted in PR #13 (open; Tests and GitGuardian passed on the implementation commit; a documentation follow-up was pushed afterward) from `arena/e1a3b4c0-finsight-ethiopia`; native browser/Windows pilots are not yet performed.
 main

## Executive status

FinSight is an Ethiopian financial data, research/advisory, and AI decision-support project. Its static browser application, M3 structured dataset, deterministic analytics, and optional AI research engine are present. PR #7 merged the current M3 reconciliation and M4 readiness scaffolding. M4/M5 work remains incomplete; no claims of live AI validation or customer-ready 2023/24 sector research should be made.

## Repository facts at this session

| Item | Verified value |
|---|---|
| Repository | https://github.com/vouge2017/finsight-ethiopia |
| Session branch | arena/e1a3b4c0-finsight-ethiopia |
| Branch aligned before today's edits | `cc72c2aa3ea310ff689d3f324f204b3484acaa6c` (fast-forwarded to main) |
| Latest remote main | `cc72c2aa3ea310ff689d3f324f204b3484acaa6c` (PR #11 merge) |
| PR #5 / #6 / #7 / #8 / #9 / #10 / #11 | Merged |
| Open PRs before today's edits | None |
| Current PR | #13 open: https://github.com/vouge2017/finsight-ethiopia/pull/13 |
| CI on PR #9 / #10 / #11 | Tests and GitGuardian checks passed |
| Canonical observations / source documents | 262 / 30 |
| Institution-year groups | 20 |
| Institutional entries | 10 (including CBE, NBE, and directory entries without observations) |
| AI engine | `js/ai_engine.js` present; optional client-side provider calls, not independently live-validated here |
| Tests at current implementation checkpoint | 61 JavaScript groups pass; 17 Python DF-01/02 synthetic tests pass; dataset validator 0 hard errors with existing conflict/duplicate warnings |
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
- DF-01 inventory and DF-02 native page-text candidate extraction are implemented/tested against synthetic fixtures. DF-02 does not extract financial values, OCR, review, or publish. No founder PDFs are in the workspace or Git history.
- OSS-001 Hire-Your-McK report exists at `docs/architecture/OPEN_SOURCE_EVALUATION.md`; repo pinned code/license inspected, no adoption approved.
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
| DOC-001 founder's 212-report acquisition | BLOCKED / founder-owned | Source folder/manifest not accessible to this workspace; provide folder or manifest for reconciliation |
| DOC-002 DF-01 inventory utility | IMPLEMENTED / REVIEW_REQUIRED | `data_factory/inventory.py`; CLI and Tk folder picker; outputs tested with synthetic fixtures; Windows acceptance pending |
| DOC-003 PDF integrity/duplicate assessment | IMPLEMENTED / REVIEW_REQUIRED | Header/parser/encryption status, checksums, page/text availability, OCR estimate; no OCR run |
| DOC-004 institution/year coverage | IMPLEMENTED / REVIEW_REQUIRED | Filename candidates plus coverage/exception CSV; classifications are provisional; human review pending |
| DF-01 composite | IMPLEMENTED — REAL DOCUMENT PILOT TESTING PENDING | Ten synthetic-fixture tests pass; founder Windows run on actual financial documents is required before acceptance |
| EXT-001 / DF-02-001 native text extraction | TESTED / REVIEW_REQUIRED | `data_factory/extract_text.py`; seven synthetic tests, pypdf v6.21.4 in temporary venv; real Windows/PDF pilot pending |
| FIN-001 conflict suppression | TESTED / REVIEW_REQUIRED | conflicting metric values excluded from app calculation/ranking rows and AI retrieval; six conflicts remain for human resolution |
| REP-003 dataset regression gate | IMPLEMENTED / REVIEW_REQUIRED | `scripts/check_dataset_regression.js`, `data/dataset_regression_baseline.json`, CI step and adversarial tests; initial snapshot approval remains outstanding |
| ADV-005 evidence packet QA | IMPLEMENTED / TESTED | `scripts/validate_advisory_evidence.js`; 2 test groups cover invalid citations, value-source mismatch/conflict exposure, coverage drift, pending and synthetic evidence |
vibe/dec-001-workflow-341f72
| DEC-001 retail deposit decision workflow | IMPLEMENTED — VERTICAL SLICE / REVIEW_REQUIRED | Simulator view extended with diagnosis strip, 5-hypothesis evidence tracker (SUPPORTED/CONTRADICTED/INCONCLUSIVE/INFORMATION REQUIRED), conservative/base/optimistic scenario comparison, 5-step action plan, and impact-evaluation guardrails. 5 new test groups pass (58 total). Customer/campaign inputs remain synthetic; no causal claims. Founder review of workflow design required. |
| DEC-001 retail deposit decision workflow | IMPLEMENTED / TESTED / REVIEW_REQUIRED (vertical slice) | Interactive scenario case builder under `Scenario Simulator`; fixture-tested math and UI integration. Need evidence-cited diagnosis bridge, business reviewer/pilot, improved monitoring and impact analysis before operational use |
| FIN-002 non-adjacent ROA/ROE | IMPLEMENTED / REVIEW_REQUIRED | `annualAverageBalance` suppresses gap-spanning averages with warning; adjacent and non-adjacent cases tested; first-year closing-balance proxy still needs policy acceptance |
| DF-WIN-001 Python launcher compatibility | IMPLEMENTED / STATICALLY REVIEWED | `.bat` launchers accept `py -3` or `python`; docs guide D: placement/output; real Windows shell execution remains untested |
 main
| OSS-001 Hire-Your-McK assessment | REVIEW_REQUIRED | Report committed/pushed at `db573e1`; founder/advisor review before any code adoption |
| EXT-007 five-document extraction pilot | BLOCKED | Wait for five representative reports and review references |

## Immediate blockers

1. The founder's 212 candidate documents are not available in this repository workspace.
2. The M3 dataset has incomplete operational measures and no verified NBE industry aggregates.
3. Live AI calls have not been evaluated against a document retrieval context and gold answers.
4. GitHub Pages is not configured.

## Update policy

Update after each substantial accepted task. Record factual state, dated commit, test output, limitations, and next executable task. Do not infer completion from a previous conversation or a placeholder file.
