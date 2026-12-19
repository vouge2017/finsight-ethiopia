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

`NOT_STARTED` · `IN_PROGRESS` · `BLOCKED` · `IMPLEMENTED` (acceptance pending) · `TESTED` · `REVIEW_REQUIRED` · `ACCEPTED` · `RELEASED` · `DEFERRED`.
A task is accepted only when its deliverables, acceptance criteria, tests/evidence, limitations, and status are recorded in `TASK_BOARD.md` and `PROJECT_STATUS.md`.

## 5. Execution sequence

### Phase 0 — Repository and data control (reconciliation complete; ongoing regression control)
Verify the authoritative branch/history, dataset versions, source counts, tests, and releases. Prevent unexplained data loss. See the M3 reconciliation in PR #7 and current state in `PROJECT_STATUS.md`.

### Phase 1 — Document acquisition and inventory (current execution focus)
Complete the founder's report acquisition outside Git; retain URL manifest and outcomes. Build DF-01 to scan a selected folder, validate PDFs, detect exact duplicates, record page/text availability, identify candidate institution/year, and export CSV/JSON inventory and exception reports. The local founder folder is not accessible to cloud agents; test with fixtures and clearly report that limitation.

### Phase 2 — Extraction pilot
Select five representative reports. Implement page-mapped text/table extraction, selective OCR where necessary, and candidate financial/operational/narrative extraction. Measure accuracy and page citation fidelity against reviewed examples before scaling.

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

1. GOV-001: establish five primary control documents (this task).
2. REP-001: repository reconciliation (completed in PR #7; recheck when baseline changes).
3. DOC-001: complete and reconcile founder's bulk acquisition manifest (founder-owned; files not available in this workspace).
4. DOC-002/003/004: DF-01 inventory, PDF integrity, and coverage reports (implement/test with fixtures; do not claim founder files scanned).
5. EXT-007: five-report extraction pilot after documents are supplied.
6. Review and accept evidence pipeline before bulk extraction or new AI claims.

## 7. Definition of done

A completed task has a stable task ID, implementation, expected files, acceptance criteria, tests actually run, results, limitations, and updated status. Financial tasks additionally require evidence and reviewer approval. A file existing is not proof a workflow works. CI passing is not proof the extracted financial information is true.

## 8. Existing authority

- Business/product: `docs/PRODUCT_VISION.md`, `docs/COMMERCIALIZATION_PLAN.md`.
- Current software: `docs/CURRENT_IMPLEMENTATION.md`, `docs/FEATURE_GAP_ANALYSIS.md`.
- Data and calculations: `docs/DATA_ARCHITECTURE.md`, `docs/FINANCIAL_INDICATOR_DICTIONARY.md`.
- AI: `docs/AI_ARCHITECTURE.md`.
- Milestones: `docs/DEVELOPMENT_ROADMAP.md`.
- Data Factory: `docs/data_factory/DATA_FACTORY_MASTER_PLAN.md`.

## 9. Change control

The founder approves business priorities, material methodology changes, publication of financial data, paid infrastructure, and disclosure of restricted information. Agents must surface contradictions and ask rather than invent decisions. Maintain a decision log when decisions become material; do not create speculative empty documentation trees.
