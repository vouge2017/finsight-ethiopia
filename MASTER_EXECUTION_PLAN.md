# FinSight Ethiopia — Master Execution Plan

Version: 1.0 · Status: Operating baseline · Owner: Founder
Repository: https://github.com/vouge2017/finsight-ethiopia

## 1. Purpose

Build a commercially useful Ethiopian financial intelligence business that turns financial disclosures into trusted data, decision-support software, and professional research. This plan is the shared execution order for the founder and any coding/research agent. Existing approved vision and architecture docs remain authoritative for their subject areas; this file coordinates work rather than replacing them.

## 2. Business pillars

1. **FinSight Data:** standardized historical financial and operational data, indicators, benchmarks, exports, and future licensed data/API products.
2. **FinSight Research & Advisory:** competitive intelligence, industry reports, tailored research, and advisory services.
3. **FinSight AI:** source-grounded research, document intelligence, analytics, and decision-support tools.
4. **Shared Data Factory:** document acquisition, inventory, extraction, validation, review, and publication serving all three pillars.

## 3. Operating principles

- No invented figures, URLs, quotations, or page references.
- Null means unknown/undisclosed, not zero.
- Preserve raw evidence, units, fiscal period, basis, transformations, and review history.
- Keep facts, deterministic calculations, interpretations, hypotheses, and recommendations distinct.
- Incomplete coverage must be visible; covered-sample values are not industry totals.
- Human financial review precedes publication of extracted data.
- Protect confidential documents and credentials; public Git must not contain raw source PDFs.
- Preserve existing functionality and work. Do not call plans or scaffolding completed features.
- Prioritize validated data and customer value over feature count.

## 4. Status definitions

`NOT_STARTED` · `READY` · `IN_PROGRESS` · `BLOCKED` · `IMPLEMENTED` (acceptance pending) · `TESTED` · `REVIEW_REQUIRED` · `ACCEPTED` · `RELEASED` · `DEFERRED`.
A task is accepted only when its deliverables, acceptance criteria, tests/evidence, limitations, and status are recorded in `TASK_BOARD.md` and `PROJECT_STATUS.md`.

## 5. Execution sequence

### Phase 0 — Repository and data control (reconciliation complete; ongoing regression control)
Verify the authoritative branch/history, dataset versions, source counts, tests, and releases. Prevent unexplained data loss. See the M3 reconciliation in PR #7 and current state in `PROJECT_STATUS.md`.

### Phase 1 — Document acquisition and inventory (tool implemented; real pilot pending)
DF-01 inventory is implemented and fixture-tested. Founder reports a prepared D: workspace, 18 folders, an approximately 200-report collection, and preliminary CSV/JSON registration artifacts; none are remotely accessible. Run a five-report local Windows pilot first, retain acquisition outcomes, and review sanitized summary/errors before scaling up. Never infer valid/readable PDFs or claim processing until actual output is reviewed. Prevent accidental output overwrites.

### Phase 2 — Extraction pilot (native-text slice implemented; table/financial extraction pending)
DF-02 native page-text extraction is implemented with per-document hashes, page mapping, resume, failure isolation and synthetic fixtures. Next: pilot with authorized real reports; inspect text and page fidelity; compare table extractors on annotated gold pages; select OCR only if required. Candidate financial/operational/narrative extraction must be measured against reviewed examples and remain unpublished until approved.

### Phase 3 — Standardization, validation, and human review
Normalize values while retaining source units; validate accounting relationships and comparability; maintain conflict/restatement history; build review/approval gates. Candidate extractions remain unpublished until approved.

### Phase 4 — Trusted data products
Expand institution and period coverage, operational metrics, NBE aggregates, market denominators, exports, profiles, and benchmarking only with reviewed sources and disclosed coverage.

### Phase 5 — Grounded AI and analytics
Use deterministic code for calculations; evaluate AI on evidence retrieval, cited claims, uncertainty, abstention, latency, and cost. Protect secrets and confidential data. Live model use requires explicit configured credentials and documented human review.

### Phase 6 — Research and customer validation
Publish a report only when evidence and comparison scope support its claims. Validate workflows with banking professionals, measure time/value, and use feedback to prioritize commercial platform work.

### Phase 7 — Production platform and expansion
Consider shared accounts, backend, APIs, pricing, and regional expansion only after customer demand, security needs, and operating costs are validated.

## 6. Current order of work

1. **REP-003:** active baseline gate measures fingerprints, metadata and source/observation/coverage; initial snapshot is review-required, not approved. CI fails on removals and silent edits.
2. **FIN-001 / VAL-002:** preserve suppression of conflicting CBO/Zemen values from calculations/rankings/AI evidence; financial reviewer determines the six source conflicts before changing data.
3. **ADV-001/002:** deterministic local candidate-evidence JSON adapter implemented and tested; reviewer must confirm output/eligibility labels. No publication, PPTX or XLSX claimed.
4. **ADV-005:** candidate evidence packet quality/source reconciliation implemented and tested; require human approval for publication.
5. **DEC-001:** first interactive campaign decision-case slice implemented in the existing simulator: editable aggregate assumptions, transparent deterministic scenario economics, action/KPI planning, human decision record and export. Synthetic example only; not institution-data-grounded or impact-validated.
6. **DEC-002:** connect selected bank-level diagnosis to campaign case with source citations, fiscal coverage/comparability and unresolved-conflict warnings; do not convert peer gap to recoverable target.
7. **FIN-002:** app suppresses gap-spanning ROA/ROE averages; confirm policy including first-year proxy with reviewer.
8. **DF-WIN-001:** launchers fall back to `python` when `py` is absent and documentation guides D: storage. Validate on founder Windows machine.
9. **DF-01-PILOT / DOC-001:** founder runs local Windows inventory on actual acquisition folder and reconciles candidate counts; PDFs remain local.
10. **EXT-001 / DF-02-001:** founder runs page-text extraction on authorized local sample and reviews quality/errors.
11. **EXT-002 / EXT-007:** obtain five authorized reports and gold pages for financial/table extraction accuracy and review-effort pilot.
12. **VAL-008:** implement candidate approval/history before any extracted observations enter canonical data.
13. **AI-002/AI-003:** evidence retrieval and citation/abstention tests before live provider claims.

## 7. Definition of done

A completed task has a stable task ID, implementation, expected files, acceptance criteria, tests actually run, results, limitations, and updated status. Financial tasks additionally require evidence and reviewer approval. A file existing is not proof a workflow works. CI passing is not proof the extracted financial information is true.

## 8. Existing authority

- Business/product: `docs/PRODUCT_VISION.md`, `docs/COMMERCIALIZATION_PLAN.md`.
- Current software: `docs/CURRENT_IMPLEMENTATION.md`, `docs/FEATURE_GAP_ANALYSIS.md`.
- Data and calculations: `docs/DATA_ARCHITECTURE.md`, `docs/FINANCIAL_INDICATOR_DICTIONARY.md`.
- AI: `docs/AI_ARCHITECTURE.md`.
- Milestones: `docs/DEVELOPMENT_ROADMAP.md`.
- Data Factory: `docs/data_factory/DATA_FACTORY_MASTER_PLAN.md` and `data_factory/README.md`.
- Audit and current feature inventory: `docs/PROJECT_IMPLEMENTATION_AUDIT.md`.
- Founder Windows workflow: `FOUNDER_OPERATING_GUIDE.md`.
- Open-source assessment (no adoption approval): `docs/architecture/OPEN_SOURCE_EVALUATION.md`.

## 9. Change control

The founder approves business priorities, material methodology changes, publication of financial data, paid infrastructure, and disclosure of restricted information. Agents must surface contradictions and ask rather than invent decisions. Maintain a decision log when decisions become material; do not create speculative empty documentation trees.
