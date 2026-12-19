# FinSight Ethiopia — Project Status

Last verified: 2026-12-19 UTC · Maintained on the current Arena session branch.

## Executive status

FinSight is an Ethiopian financial data, research/advisory, and AI decision-support project. Its static browser application, M3 structured dataset, deterministic analytics, and optional AI research engine are present. PR #7 merged the current M3 reconciliation and M4 readiness scaffolding. M4/M5 work remains incomplete; no claims of live AI validation or customer-ready 2023/24 sector research should be made.

## Repository facts at this session

| Item | Verified value |
|---|---|
| Repository | https://github.com/vouge2017/finsight-ethiopia |
| Session branch | arena/e1a3b4c0-finsight-ethiopia |
| Session HEAD at status creation | eb01ff24610cbb9b4b8cdb42df5fa9cdac9b3933 |
| Remote main at status creation | eb01ff24610cbb9b4b8cdb42df5fa9cdac9b3933 (PR #7 merge) |
| PR #5 / #6 / #7 | Merged |
| Canonical observations / source documents | 262 / 30 |
| Institution-year groups | 20 |
| Institutional entries | 10 (including CBE, NBE, and directory entries without observations) |
| AI engine | `js/ai_engine.js` present; optional client-side provider calls, not independently live-validated here |
| Tests | 45 groups pass on the reconciled checkout |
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
- Validator and calculations are implemented; validator surfaces six conflicting metric cases across CBO 2023/24 and Zemen 2024/25, plus three duplicate-document candidate groups. These remain warnings, not errors, and have not been resolved.
- Operational observations for CBE/CBO/Zemen/NIB are not in the structured dataset; NBE industry aggregate values remain null.
- Only three institutions have some populated operational fields (Dashen, Wegagen, BOA; coverage is incomplete/varies by year).
- DF-01 local inventory utility is now implemented against synthetic fixtures; this is not financial extraction, OCR, or review. No founder PDFs are in the workspace or Git history.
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
| EXT-007 five-document extraction pilot | BLOCKED | Wait for five representative reports and review references |

## Immediate blockers

1. The founder's 212 candidate documents are not available in this repository workspace.
2. The M3 dataset has incomplete operational measures and no verified NBE industry aggregates.
3. Live AI calls have not been evaluated against a document retrieval context and gold answers.
4. GitHub Pages is not configured.

## Update policy

Update after each substantial accepted task. Record factual state, dated commit, test output, limitations, and next executable task. Do not infer completion from a previous conversation or a placeholder file.
