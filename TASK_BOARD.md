# FinSight Ethiopia — Task Board

Updated: 2026-12-19 UTC. Status labels reflect observed progress, not aspiration.

**Status:** `TODO` · `IN_PROGRESS` · `BLOCKED` · `IMPLEMENTED` · `REVIEW_REQUIRED` · `ACCEPTED` · `DEFERRED`.

## P0 — Project control and evidence pipeline

| ID | Task | State | Depends on | Acceptance criteria |
|---|---|---|---|---|
| REP-001 | Reconcile M3 data against GitHub PR history | ACCEPTED | — | PR #5/#6/#7 verified; main and PR #6 counts measured; discrepancy explained. PR #7 merged. |
| GOV-001 | Establish five project control documents | IMPLEMENTED / REVIEW_REQUIRED | — | Root master plan, agent instructions, status, task board, and linked Data Factory plan exist; current repository facts are accurate. |
| DF-01 | Local PDF inventory, integrity and coverage pilot tool | IMPLEMENTED — REAL DOCUMENT PILOT TESTING PENDING | DOC-002/003/004 | Ten fixture tests pass; real-document and founder Windows pilot pending. Do not mark accepted until founder successfully runs actual reports. |
| DF-01-PILOT | Founder runs scanner against a small authorized PDF sample on Windows | BLOCKED / FOUNDER TEST | DF-01 | Confirm launcher, input/output selection, reports, non-sensitive summary, error handling, and original-file preservation on real PDFs. |
| DOC-001 | Complete founder's acquisition of 212 document candidates | BLOCKED / founder-owned | User's Windows acquisition | Manifest and execution log reconcile every candidate; files remain outside public Git. Do not claim documents were downloaded or scanned until supplied. |
| DOC-002 | Implement local PDF inventory utility | IMPLEMENTED / REVIEW_REQUIRED | — | Folder picker/CLI, recursive scan, stable IDs/checksums, pypdf metadata, CSV+JSON exports; tested with synthetic fixtures. Windows execution remains user validation. |
| DOC-003 | Assess PDF validity and text/OCR needs | IMPLEMENTED / REVIEW_REQUIRED | DOC-002 | Corrupt/empty/encrypted/readable files reported; page text availability estimate; OCR is not performed. |
| DOC-004 | Generate institution/year coverage and exceptions | IMPLEMENTED / REVIEW_REQUIRED | DOC-002 | Provisional filename candidates, coverage CSV, and exceptions generated; user must review ambiguous classifications. |
| REP-003 | Add dataset regression gate | TODO | — | CI detects unexplained observation/source/coverage losses against an approved manifest. |

## P1 — Extraction and review (do not start bulk publishing before pilot)

| ID | Task | State | Acceptance criteria |
|---|---|---|---|
| EXT-001 | Page-mapped native PDF text extraction | BLOCKED on sample PDFs | Page references remain traceable to source PDF; errors logged. |
| EXT-002 | Financial/operational table extraction pilot | BLOCKED on sample PDFs | Compare against reviewer-annotated gold samples; report value, unit, period, and citation accuracy. |
| EXT-003 | Selective OCR | TODO | Only image pages processed; confidence and review warnings retained. |
| VAL-001 | Financial standardization and validation | IN_PROGRESS / existing validator | Preserve raw/normalized values, nulls, statement basis, restatements, and warnings. |
| VAL-008 | Human review workflow | TODO | Side-by-side source/evidence review and auditable approve/correct/reject history. |
| EXT-007 | Five-document evaluation pilot | BLOCKED | Five representative reports and reviewed reference values available; accuracy and review effort reported. |

## P1 — AI and customer validation

| ID | Task | State | Acceptance criteria |
|---|---|---|---|
| AI-001 | Assess local model hardware fit | BLOCKED on founder hardware specs | Model candidates tested for accuracy, speed, memory, licensing, and review cost; no hardware assumptions. |
| AI-002 | Validate live research AI with retrieval context | BLOCKED | Golden evidence set, citation matching, factual answer tests, abstention tests, and human review; provider smoke tests alone do not qualify. |
| RES-002 | Produce first customer-ready research publication | BLOCKED on comparable reviewed data | Coverage/methodology/citations, no unsupported sector claims, financial review and release approval. |
| COM-001 | Interview prospective bank users | TODO | Document buyer, workflow, baseline time, trust needs, and pilot success measures before broad feature expansion. |

## P2 — Later, after evidence and customer demand

- Expand shared SaaS workspaces, authentication, APIs, subscriptions, industry-wide analytics, and regional coverage only after security, demand, and cost decisions.
- Create additional planning documents only when corresponding work is approved and relevant.

## Current execution queue

1. DF-01-PILOT — founder runs the Windows launcher on a small user-selected sample (do not upload reports to public Git); review behavior and summary before acceptance.
2. DOC-001 — founder makes the manifest and downloaded source folder available locally; reconcile outcomes without committing PDFs.
3. Fix any Windows usability findings, then obtain a five-report reviewed sample for EXT-007.
4. Begin extraction only after source reports and human-reviewed reference pages are available.

## Task completion record

For each task record: code/files, fixture/source inputs actually used, test command/results, limitations, reviewer/approval needs, and date. Scaffolding, empty schemas, or a plan alone never satisfies acceptance.
