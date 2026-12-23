# FinSight Data Factory — Master Plan

Version 1.0 · Status: proposed operating baseline · Owner: Founder

## 1. Mission

Convert public financial publications into standardized, cited, reviewable data for FinSight Data, Research & Advisory, and AI. Original PDFs are evidence; extracted records are candidates until a financial reviewer accepts them.

## 2. Target workflow

Acquisition manifest → local immutable source library → inventory and integrity checks → institution/period classification → page-mapped text/table extraction → selective OCR → candidate financial, operational, and narrative records → deterministic validation → human review → versioned publication → analytics/research/AI retrieval.

## 3. Design constraints

- Initial operator uses Windows and should not need to write code or upload documents one at a time.
- The founder's local folder is not visible to cloud coding agents. Build and test with fixtures; never claim the founder's corpus was processed until it is actually supplied to an accessible run.
- No paid APIs or AI model are required for inventory and integrity assessment.
- Raw source PDFs stay outside public Git. Store metadata, checksums, reviewed observations, and lawful source references in Git.
- Preserve immutable originals and acquisition URLs/logs. Do not silently rename, overwrite, or delete files.
- Scan failures are per-file; one corrupt document must not stop the batch.

## 4. DF-01 scope (first executable release)

### Inputs

- User-selected root folder, recursively scanned.
- Optional CSV manifest containing original URL, intended institution/year, and download outcome.
- Supported extensions: PDF; other files listed as ignored/unrecognized rather than opened as PDFs.

### Per-file inspection

- Relative path and original filename.
- Stable ID derived from SHA-256; full checksum and byte size.
- PDF validity/readability, encryption status, page count, parser exception.
- Per-page text availability estimate and total pages with extractable text.
- Exact duplicate group by checksum; possible similarity is not an auto-duplicate.
- Filename-derived institution/year candidates with provisional status and evidence string.
- OCR requirement estimate only; no OCR is performed in DF-01.

### Outputs

Write into a user-selected output folder, never into or over source files:

- `document_registry.csv` and `.json`.
- `coverage_matrix.csv` (institution candidate × fiscal year candidate × count/status).
- `exact_duplicates.csv`.
- `inventory_errors.csv`.
- `inventory_summary.json`.
- Run manifest with tool version and timestamp.

### Interface

Provide both a command line and a Windows `.bat` launcher. On Windows with Tk available, launch a folder chooser; allow command-line path arguments for repeatable/automated use. Show progress and final output location. Instructions must be understandable without Python expertise.

## 5. Classification rules

1. Filename parsing produces candidates only, never verified document identity.
2. Maintain an editable alias map for institutions. Do not infer an institution from an ambiguous substring.
3. Parse fiscal-year patterns conservatively (e.g. `2023-24`, `2023_2024`, `2023/24`, and Ethiopian FY labels only with explicit matching); keep the raw matched text and confidence.
4. Do not confuse publication year, calendar year, comparative period, or fiscal year.
5. Uncertain/unmatched records remain unresolved and appear in exception outputs.
6. Source manifest match requires explicit URL or stable input key; do not invent URLs.

## 6. Data lifecycle

DF-01 outputs are an inventory, not the financial dataset. No numeric financial extraction or canonical JSON edits are in scope. Later releases must preserve raw value/unit, normalized value/unit, reporting basis, fiscal period, evidence excerpt, source document ID, printed/PDF pages, extraction method, verification status, reviewer, and revision lineage.

## 7. Validation and tests

Use synthetic fixtures only in repository CI. Include valid searchable PDF, image-only PDF, encrypted PDF if practical, corrupt/empty file, irrelevant file, exact duplicates, ambiguous filename, multiple institution/year patterns, Unicode/spaces, nested paths, and manifest match/miss. Assert deterministic IDs, no source mutation, row count reconciliation, CSV round-trips, recoverable exceptions, and safe reruns. Do not check real user PDFs into Git.

Acceptance gate for DF-01:

- recursive deterministic scan and recoverable per-file results;
- exact duplicate detection, no deletion;
- page count and text-availability metrics for readable PDFs;
- provisional institution/year candidates and uncertainty flags;
- CSV/JSON inventory and coverage/exception reports;
- Windows and CLI usage instructions;
- all fixture tests pass;
- explicit statement that founder's approximately 200 reported documents were not processed unless they were actually available.

## 8. Future releases

### DF-02 initial slice (implemented, synthetic fixtures tested; real-document review pending)

`data_factory/extract_text.py` extracts native/selectable text with `pypdf` into per-document JSON, one page record per PDF page, retaining SHA-256/document ID and PDF-page index. It records only explicit printed-page footer candidates and keyword-based statement-section candidates; both are unverified. It reports native-text quality labels, isolates file/page failures, logs runs, and resumes completed outputs only when source hash and relative path still match. `text_quality_report.py` now reports per-document good/little/no-text page indices plus heuristic balance-sheet/income-statement pages and a concise aggregate summary. `table_extract.py` supports explicit 1-based page lists or a batch mode driven by that quality CSV; outputs remain unreviewed candidates. No OCR or canonical publication occurs. Founder reports a five-report pilot with 5/5 valid, 5/5 text-extracted and 0 errors; full collection processing and the actual quality/table outputs have not been inspected here.

### Remaining releases

- DF-02/EXT-002 follow-on: founder reviews the 5-report text-quality/table candidate outputs, then annotates representative gold tables. Compare candidate metrics and correction effort; these tools do not establish real-report accuracy or approve values.
- DF-03: candidate financial, operational, and narrative extraction, reviewed against a gold set of five reports.
- DF-04: human review and approval interface, correction history, conflict handling, publication gate.
- DF-05: export approved observations to FinSight's canonical dataset with regression checks.
- DF-06: selectively add and evaluate local/approved AI assistance after baseline extraction metrics exist.

Do not begin bulk publishing from unreviewed output. Do not treat OCR confidence or model confidence as financial verification.
