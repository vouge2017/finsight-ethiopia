# Changelog

## 2026-12-19 — DF-02 quality reporting and selected-page EXT-002

- Added a per-document text-quality report from existing DF-02 JSON (good/little/no-text page indices, likely balance sheet/income statement candidates, OCR-review candidates) and a short copyable aggregate summary.
- Added selected-page and quality-report-driven batch mode to EXT-002. It scans only indicated pages, isolates per-document failures, and writes explicitly unreviewed candidates plus a batch summary; no canonical data writes.
- Added common `--input` flags to table extraction, reconciliation, gold evaluation, advisor reports, and quality reporting while retaining prior option names; `--output` remains consistent.
- Verification: 67 JS groups, 60 Python tests (one expected skip), dataset regression PASS. Synthetic fixtures only; founder's ongoing full-collection outputs not accessible here.

## 2026-12-19 — Windows launcher startup syntax repair

- Reworked `START_FINSIGHT_DATA_FACTORY.bat` startup/menu routing to avoid nested multi-line `IF (...)` blocks and use labels plus `CHOICE` for selection, preventing cmd.exe parse failures after Python detection.
- Added static regression tests in Node and the Windows CI PowerShell check for fragile IF blocks and expected CHOICE menu routing.
- Verified JavaScript tests and dataset regression locally. Native interactive `.bat` execution still requires Windows CI/founder verification.

## 2026-12-21 — DF-REPORT-001 advisor reports and EXT-002 candidate prototype (PR #17)

- Added DF-REPORT-001: sanitized advisor/developer summaries (clipboard independent of PNG, terminal, PNG summary, paginated PNG coverage and error reports, self-contained HTML, open-folder) integrated as unified-launcher menu option 6. Default output D:\FinSight\18_Advisor_Reports. Aggregate-only sanitization; NOT_AVAILABLE for unmeasured metrics; processing is never presented as financial verification.
- Declared Pillow for PNG rendering (permissive HPND license, justified in requirements.txt); clipboard/terminal/HTML degrade gracefully without it.
- Added EXT-002 lightweight financial-table candidate prototype (optional, MIT-licensed pdfplumber via requirements-table.txt): parentheses/trailing-minus negatives, dash-vs-zero distinction, ETB unit detection, note references; JSON/CSV candidates with page/row/column evidence; candidates are never promoted to canonical data.
- Added gold-page evaluation workflow computing detection, row, period-association, transcription, unit, missing/false-extraction and correction-effort metrics against reviewer-annotated pages only.
- Added a native windows-latest CI job (Python 3.12, matching the founder's line): byte-compiles all Data Factory modules, runs the Python suite on Windows, and statically checks the launcher's Python fallback and menu entries. The interactive .bat menu itself remains a founder pilot step and is not claimed as verified.
- 24 new synthetic-fixture tests (advisor aggregation/sanitization/renderers/CLI; amount/unit/note parsing; gold evaluation; pdfplumber gate). No real PDFs were accessed, processed, or claimed.
- Fixed two CI-found defects: an import-breaking bracket-order SyntaxError in the PNG fallback expressions of advisor_reports.py (it broke module import on Linux and Windows byte-compilation), and non-idempotent test fixture builders (FileExistsError in test_cli_end_to_end). PNG-drawn text is hardened against typographic dashes when the bitmap fallback font is used.
- Verified: the full suite (51 Python tests, 1 expected skip; node suites; dataset regression) passes on ubuntu-latest (Python 3.11) and natively on windows-latest (Python 3.12). The interactive .bat menu itself remains a founder pilot step.

## 2026-12-19 — Data Factory pilot hardening (working branch)

- Improved read-only preliminary registry reconciliation with GUI folder/file selection, DF-01 SHA-256/path comparison, traversal safeguards, and source/output separation.
- Added synthetic tests for official hash mismatch and output-under-source rejection.
- Unified Windows launcher now asks before installing the declared PDF dependency and opens reconciliation pickers.
- DF-01 and DF-02 print sequential per-file progress; extraction atomic temporary files remain beside the selected output folder, so choose outputs on the workspace drive.
- Updated founder instructions for the reported D: workspace and five-document pilot.
- Added an empty gold-page annotation template and preliminary pdfplumber dependency/license assessment; no table extractor adopted and no accuracy claims made.
- Verification: 66 JS groups, 27 Python Data Factory tests, dataset regression PASS. Native Windows and founder PDFs not tested/processed.

## 2026-12-20 — Data Factory unified launcher and registry adapter (main)

- Added menu-driven Windows launcher, preliminary registry adapter, and repaired merge-corrupted launcher/docs/application files.
- See `data_factory/README.md` and `FOUNDER_OPERATING_GUIDE.md` for supported behavior and limits.

## 2026-12-23 — FIN-002 strict adjacent balances, DEC-001 campaign modeling, DF-03 isolation

- FIN-002 now suppresses ROA/ROE when no verified adjacent opening balance exists, including first available year, and emits `MISSING_ADJACENT_OPENING_BALANCE`; verified consecutive-year means remain valid. Existing operating-income/opex/CTI null handling is unchanged and regression-tested.
- Extended deterministic DEC-001 helpers for CASA/term deposit mix and blended funding cost, branch/digital targets, DiD and pre/post estimates, executive dashboard schema, and advisory output with assumptions and non-causal caveats.
- Added DF-03 to isolate encrypted PDFs and page-level extraction errors from saved DF-02 outputs into manual-review JSON/CSV; malformed outputs do not interrupt the scan. Does not attempt passwords/OCR or modify PDFs.
- Founder reports the full 198-PDF run: 193 fully extracted, 2 encrypted/quarantined, 3 with minor page errors; quality/page indexing in progress. This report is not independently verified here.
- Verification: 68 JS groups, 61 Python tests (1 expected skip), dataset regression PASS (262 observations, 30 source documents, 10 institution records), compilation and diff checks PASS. Synthetic fixtures only; real PDFs unavailable in this workspace.

## 2026-12-23 — EXT-002 directory batch/resume, normalizer, and DEC-001 demo runner

- Extended selected-page table extraction to consume DF-02 quality JSON or CSV, include balance-sheet/income-statement/cash-flow candidate pages, and resume by skipping already-written per-document JSONs. Single-PDF mode remains.
- Added review-only `normalize_tables.py` for heuristic statement classification, fiscal date/restatement header normalization, and ETB unit-scale hints; writes normalized JSON and an isolated error summary to an operator-selected directory.
- Added a Python CLI demonstration runner with explicit synthetic defaults for CASA/term mix, blended cost-of-funds, branch/digital mix, and three deterministic scenarios.
- Added synthetic Python tests; no real PDF data was accessed. Founder-reported 198-document triage counts are recorded as unverified context only.

## 2026-12-23 — HUMAN-001 verification gate and campaign exports

- Added human candidate-verification CLI with report-only batch validation and explicit per-row interactive approval, reviewer ID/timestamp, PDF SHA-256 recomputation under a provided root, citation requirements, scale cross-check, balance-sheet identity, and adjacent-opening diagnostics.
- Added additive-only canonical ingestion, dry-run default, existing-value conflict rejection, registered source/institution requirement, and regression checks before and after apply; canonical writes require explicit `--apply`; targets are checked against the historical baseline, with generated app exports rebuilt for the repository canonical file.
- Added CSV, standalone HTML, and Pillow PNG export support for the deterministic DEC-001 CLI, directed to an operator-selected `18_Advisor_Reports` folder.
- Local review outputs/PDFs were not available. No canonical data was ingested or modified during implementation.

## 2026-12-24 — DATA-003 line-item alignment, RESEARCH-001 benchmarking and launcher workflow

- Added explainable Ethiopian-bank IFRS line-item aliases (canonical metric ID, match confidence, method); normalization exports suggestions and verification uses them. Batch validation can pass mapped rows only when citation, scale and applicable accounting gates pass; it never treats a batch pass as human approval. Interactive prompts show suggested key/confidence.
- Added cross-bank benchmark engine for covered-bank deposit share/growth, strict-adjacent ROA/ROE and CTI; ambiguous/mixed-basis values are excluded. CASA/term funding mix/cost and NIM remain explicit nulls without canonical source inputs.
- Added executive HTML/Markdown brief and JSON benchmarks with coverage/caveats plus synthetic DEC-001 scenario table.
- Expanded Windows launcher direct entries for Table Extract, Normalize, Verify, Ingest, Benchmark, Campaign and Executive Brief, retaining inventory/extraction/reconciliation/advisor/tests. Ingest presents dry-run then requests explicit apply confirmation.
- Founder reports 12,653 candidate rows across 173 documents with zero passes before aliases. Console transcript shows the local checkout had only PR #21 (missing PR #22 files/options) and pdfplumber was not installed; this was not a real-document accuracy finding.
- Verification uses synthetic fixtures and canonical regression only; no local Windows PDFs were accessed. Canonical data remains unchanged.

## 2026-12-19 — PR #24 institutional workspace and candidate triage

- Replaced the static executive brief HTML with a self-contained embedded-data workspace: fiscal-year selection, ETB M/B scale, sorting, dark/light theme, print styles, coverage-aware league table, inline SVG sparkline/share bars, positioning chart, ratio range strips, bank detail/audit drawer, and null/coverage caveats. The Markdown output remains.
- Reworked the campaign HTML export into an offline ALCO sensitivity workspace with live synthetic assumption controls, funding/spread/payback/cost metrics, two-way sensitivity matrix, scenario summary and explicit DiD readiness caveat. No inputs are presented as observed data or a recommendation.
- Added read-only candidate diagnostics for exact unmapped-label frequencies, unit-scale detection and fiscal-year header parsing; expanded Ethiopian IFRS aliases and cached repeat PDF hashes during candidate validation; grouped balance-sheet equality check remains a validation gate.
- Added `--dataset` as alias for `--input` to benchmarking CLI. Canonical dataset was not changed; real candidate PDFs/CSVs were not present.
- Verification: 83 Data Factory tests pass (1 expected Pillow skip) in a temporary venv with pypdf; 68 JS test groups pass; Python compile passes; generated inline JS passes Node syntax checks; dataset regression passes at 262 observations / 30 sources / 10 institutions. This is fixture/software verification, not real-document extraction accuracy.

## 2026-12-19 — PR #25 review fixes: campaign economics, peer coverage, and candidate parsing

- Set the campaign model default asset yield to 13.5% and calculate net interest contribution from asset yield less blended CASA/term funding cost; synchronized the standalone HTML calculator. Scenarios now vary funding conversion at 0.70x / 1.00x / 1.25x and retention at 0.90x / 1.00x / 1.10x (with the existing scenario holding-period factors).
- Reorganized the 13 live controls into funnel, product/rates, and costs groups; added formatted ETB displays, semantic KPI colors, labeled ROI bar, and a holding-month sensitivity axis with CASA mix stated once.
- Corrected peer coverage classification to use any displayed metric, moved zero-metric bank-years to pending coverage, defaulted year selection to highest active-bank coverage, and added counts, clear status badges, CSV export, padded/labeled scatter axes and chart legend/range layout.
- Added text scale parsing for Birr/ETB thousands and millions, date/year parsing for 30 June and June 30 headings, Gregorian year ranges and standalone years; Gregorian pairs preserve accompanying Ethiopian-calendar-year notes rather than misreading the EC year.
- Added common “Total Capital” and “Saving” labels, and tagged IFRS 9 ECL movement / quarterly-bulletin noise separately in line matching and candidate diagnostics.
- Verified balance-sheet identity across distinct page numbers within the same document/period group; source-document boundaries remain strict to prevent mixing reports.
- User-reported prior diagnostic figures (12,653 rows, 1,514 mapped, 17.7% year parsing and 59.4% scale detection) were not independently reproduced: no candidate CSV, diagnostic JSON, or source PDF was present in this checkout. No canonical observations were changed.
