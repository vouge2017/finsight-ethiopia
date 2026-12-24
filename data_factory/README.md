# FinSight PDF Inventory (DF-01)

This local utility inventories PDF files without changing them. It does **not** extract financial information, run OCR, verify an institution/year from report contents, or upload documents anywhere. Institution/year labels are filename-derived candidates and require human confirmation.

## Quick Start — Unified Launcher (Recommended)

Double-click **`data_factory\START_FINSIGHT_DATA_FACTORY.bat`** for a menu-driven interface:

1. **Document Inventory** — scan a PDF folder
2. **Native Text Extraction** — extract page text
3. **Table Candidate Extraction** — run selected-page EXT-002 (optional pdfplumber)
4. **Normalize** — produce structured review candidates
5. **Verify** — batch checks or interactive human approval
6. **Ingest** — dry-run first; apply is an explicit second confirmation and regression-gated
7. **Cross-Bank Benchmarking** — ratios/rankings with availability and coverage warnings
8. **DEC-001 Campaign** — export synthetic scenario summaries
9. **Executive Brief** — write HTML/Markdown and benchmark JSON
A. **Reconcile Preliminary Registry** · B. **Advisor Reports** · C. **Run Tests** · D. **Open Output Folder**

The launcher detects Python (`py -3` or `python`), creates a private project virtual environment beside the software, and asks before installing the declared `pypdf` dependency. Inventory and extraction use file pickers; reconciliation also offers file/folder pickers. No administrator rights are required for a per-user Python installation. The command window remains visible for status and errors.

## Before you start

- Windows 10/11 computer.
- Python **3.10 or newer**, available as either `py -3` or `python`. The launchers try `py -3` first and fall back to `python`; Python itself is not installed by the launcher.
- No administrator rights should be required when Python is installed for the current user.
- Internet access is needed on first launch to download the small `pypdf` package from PyPI; installation is prompted and uses the project's declared version range.
- Keep your financial PDFs in a folder you control. The inventory outputs can include filenames, local relative paths, and source URLs; treat those outputs as potentially sensitive.

## 1. Obtain the project files

The unified launcher and registry adapter are in current `main`. Download **Code → Download ZIP** from the repository, or use <https://github.com/vouge2017/finsight-ethiopia/archive/refs/heads/main.zip>. Extract the software, for example under `D:\FinSight\01_Software` (or `D:\FinSight\Project`); the software folder may be outside the document workspace and can have any local folder name. Choose documents and outputs separately in the tool. The source PDFs are not included in the project ZIP or public Git repository.

If you already have the project folder, use that copy. The launcher lives at `data_factory\run_inventory.bat` inside it.

## 2. Check Python

1. Open the Windows Start menu, type **cmd**, and open Command Prompt.
2. Type `py --version` or `python --version` and press Enter. The result should show Python 3.10 or newer, for example `Python 3.12.10`.
3. If neither command works, install Python 3 for your Windows user from [python.org](https://www.python.org/downloads/windows/). During installation, enable the Python launcher option. You should not need “Run as administrator” for a per-user installation.
4. Close and reopen Command Prompt, then repeat the version check.

The `.bat` launcher automatically detects whichever command works (`py -3` or `python`).
2. Type `python --version` and press Enter. The result should show Python 3.10 or newer, for example `Python 3.12.10`. If you also have the launcher, `py -3 --version` is accepted.
3. The `.bat` tools try `py -3` first, then fall back to `python`. A missing `py` command alone is not a blocker.
4. If neither command works, install Python 3 for your Windows user from [python.org](https://www.python.org/downloads/windows/). Enable “Add Python to PATH”. The Python launcher is optional. A per-user installation should not need administrator rights.
5. Close and reopen Command Prompt, then repeat `python --version`.

The `.bat` launcher cannot install Python. It will display an error if neither supported command is available.

## 3. Double-click workflow

1. Open the extracted FinSight project folder in File Explorer.
2. Open `data_factory`.
3. Double-click `run_inventory.bat`.
4. On the first run the launcher creates a private virtual environment in the project. If the required dependency is missing/out of range, it explains that pip will contact your configured package index and asks you to confirm before installing the pinned dependency from `requirements.txt`. It does not silently install packages. Later runs check the dependency and only ask again if it must be installed. It does not request administrator access, install Python, or transmit your PDFs. Only an installation you approve contacts the package index.
5. A folder chooser asks you to select the folder containing your downloaded reports. Select the top-level folder; nested subfolders are scanned recursively.
6. A second chooser asks you to select a **separate output folder**. Do not choose the source folder or a folder inside it. This avoids scanning generated reports on the next run.
7. The command window displays a summary and the output location. Keep it open until the inventory completes.

Folders and paths with spaces are supported. DF-01 and DF-02 print sequential per-file progress; individual PDF failures are recorded without stopping the remaining extraction queue. Atomic extraction temp files are placed beside generated output files, so select the output on your D: workspace if C: space is limited. The scanner reads files locally. It does not upload them to FinSight, GitHub, or an AI provider.

## 4. Optional command-line workflow

The same launcher accepts quoted folder paths:

```bat
data_factory\run_inventory.bat --input "D:\FinSight\Annual Reports" --output "D:\FinSight\Inventory Results"
```

An optional manifest can be provided:

```bat
data_factory\run_inventory.bat --input "D:\FinSight\Annual Reports" --output "D:\FinSight\Inventory Results" --manifest "D:\FinSight\download_manifest.csv"
```

The manifest must have an explicit local filename column named `filename`, `file_name`, `original_filename`, or `local_filename`. Rows are matched by exact filename basename only. If no exact filename is present, the scanner does not infer a match from report-title similarity. `source_url`/`url`, `source_status`, institution, and year fields are copied as supplied; URLs are never invented or fetched.

## 5. Result files

The selected output folder receives:

- **`document_registry.csv`** — one row per discovered file, relative path, bytes, SHA-256, stable content ID, PDF status, encryption flag, page count, pages with/without extractable text, likely OCR page numbers, filename candidates, and any exact manifest match.
- **`document_registry.json`** — the same detailed registry in JSON.
- **`coverage_matrix.csv`** — counts of discovered files grouped by single institution/year filename candidates; unresolved or ambiguous names are grouped as `UNRESOLVED`.
- **`exact_duplicates.csv`** — files with identical SHA-256 content. Nothing is deleted.
- **`inventory_errors.csv`** — unreadable/invalid files, encrypted PDFs, uncertain classifications, and manifest filenames not found.
- **`inventory_summary.json`** — totals, run time, selected paths, and interpretation limits.

CSV files are written with a UTF-8 BOM and can be opened in Excel. Double-click a CSV in File Explorer, or in Excel choose **Data → From Text/CSV** if columns or non-English names do not display correctly. The registry contains local relative paths and may contain source URLs; review it before sharing.

## 6. Rerun and output behavior

To rerun, choose a new dated output folder to retain the prior results, or pass `--overwrite` after reviewing the existing inventory outputs. Without that explicit flag, the tool refuses to replace its known output files. DF-01 runs again from the beginning; it does **not** resume a partially completed extraction queue because it performs inventory only. Source PDFs are read-only and are not renamed, edited, or deleted.

## 7. Errors and what to do

- **Python/`py` missing:** follow the Python check/installation steps above; restart Command Prompt or File Explorer after installing.
- **Dependency installation fails:** check internet access to PyPI, then run the launcher again. No PDFs are sent during installation.
- **No folder selected:** close/relaunch and choose both input and output folders.
- **Invalid or incomplete PDF:** look in `inventory_errors.csv`; preserve the original and consider downloading it again from its known source.
- **Encrypted PDF:** the scanner records it but cannot inspect its pages. Do not remove protection unless you are authorized; provide an authorized readable copy for review.
- **Unresolved institution/year:** filename evidence was insufficient. Confirm it against the document cover and update your local filename or manifest; do not treat the candidate as verified.
- **Likely OCR pages:** this is only an estimate from missing selectable text. DF-01 does not run OCR.
- **Excel import issue:** use Excel's **Data → From Text/CSV** and select UTF-8.

Errors are reported per file and should not stop inspection of other files. The last console output also indicates the output folder and total counts.

## 8. Sharing a non-sensitive summary

For a first status update, share only the count-only fields from `inventory_summary.json` (for example total PDFs, valid/unreadable/encrypted counts, exact duplicate count, and likely OCR counts). You may also share an aggregated `coverage_matrix.csv` **after removing local paths and confirming institution/year disclosure is acceptable**.

Do **not** share `document_registry.csv` or `.json` without review: they include original filenames, paths, checksums, and potentially source URLs or identifying information. Do not email or upload PDFs, credentials, private documents, or full registries unless you have explicitly approved the recipient and transfer method. This project utility never sends them automatically.

## 9. What DF-01 does not do

- No OCR, financial statement/table extraction, or narrative analysis.
- No confirmation that a PDF is the correct institution/year beyond provisional filename clues.
- No detection of missing fiscal years without an expected-document manifest.
- No extraction resumption/checkpointing; reruns rescan files and overwrite chosen output filenames.
- No processing of the founder's reported document collection has been performed by this code change.

## 10. DF-02 native text extraction (candidate output only)

`run_extract_text.bat` launches the page-mapped native-text extractor. It reads PDFs locally using the same `pypdf` dependency, creates a private environment if needed, and asks before contacting the configured package index for installation. No cloud API, OCR engine, model, or paid service is used. A Windows folder picker opens for the source folder and a separate output folder; command-line paths are also supported.

Example from Command Prompt:

```bat
data_factory\\run_extract_text.bat --input "D:\\FinSight\\Annual Reports" --output "D:\\FinSight\\Text Extraction" --registry "D:\\FinSight\\Inventory Results\\document_registry.json"
```

The output folder contains `documents/<sha256>.json` (one document per file, with one page text entry per PDF page), `extraction_summary.json`, `extraction_errors.csv`, and `extraction.log`. PDF page indices are retained separately from **candidate** printed-page labels. Printed pages are only extracted from explicit footer-like text patterns and remain unverified. Statement section labels are keyword candidates, not validated classifications. Resume the same run with `--resume`; completed outputs are skipped only if the content hash and relative filename still match. Without `--resume`, a non-empty output folder is refused. Choose a new output folder to preserve an earlier run.

Quality labels distinguish native text on every page, mixed text/blank pages, no native text (OCR candidate), encrypted PDFs, and parser errors. Blank PDF pages may be scans or genuine blanks: the classification is only a lead for manual/OCR review. No OCR or financial line-item/table extraction happens. Each file retains its source hash/document ID (or the ID matched by the optional DF-01 registry), and raw source files are never changed. The JSON is sensitive: it may include report text and must stay in an access-controlled local folder; do not commit or share it without authorization.

This is an initial DF-02 slice, not a complete extraction/review system. Table structure/value extraction, OCR, printed-page verification, review/approval workflow, and a five-real-report accuracy pilot remain outstanding. Candidate text does not enter the canonical dataset.

## 11. Reconcile a Preliminary Registry (optional)

If you created a preliminary document list CSV (for example `FinSight_Document_List.csv` with columns like `Document_Number`, `File_Name`, `Relative_Path`, `Size_Bytes`, `SHA256`), you can reconcile it against the actual files on disk using:

```bat
data_factory\\reconcile_registry.py --preliminary "path/to/FinSight_Document_List.csv" --documents "path/to/PDF/folder" --output "path/to/reconciliation/output"
```

Or use the unified launcher: **START_FINSIGHT_DATA_FACTORY.bat → option A**.

The adapter validates `Document_Number`, `File_Name`, `Relative_Path`, `Size_Bytes`, and `SHA256` (column names are normalized); optional fields such as `Size_MB`, `Copy_Status`, `Preliminary_Status` and `Last_Modified` are retained conceptually but are not used to assign identity. It recalculates size and SHA-256, reports missing/changed/matched paths, blocks traversal/absolute paths and refuses an output folder under the document root. With `--inventory`, it also compares relative paths and actual hashes with official DF-01 records; the official inventory remains authoritative. Use `--pick` to open the interactive file/folder selectors. Reports are timestamped CSV/JSON and include local identifiers/paths, so keep them private.

It is **read-only**: it never modifies or deletes files, and preliminary document numbers are never promoted to canonical IDs. It does not resolve aliases into canonical documents or automatically collapse copied/duplicate files.

## 12. Developer tests

The tests create temporary synthetic PDFs and do not include real bank reports:

```bat
python -m pip install -r data_factory\requirements.txt
python -m unittest discover -s data_factory\tests -v
```

(Use `py -3` instead of `python` if the Python launcher is installed and `python` is not on PATH.)

## 14. DF-REPORT-001 advisor and developer reports

The unified launcher's **option B** creates sanitized summaries of your Data Factory outputs for your AI advisor platform (which accepts pasted text and PNG/JPG images, but not CSV/JSON/TXT files).

What it can produce:

1. Sanitized summary copied to the clipboard (works even if PNG generation is unavailable).
2. Sanitized summary shown in the terminal.
3. PNG summary report.
4. Paginated PNG coverage reports.
5. Paginated PNG processing-error summaries.
6. A self-contained local HTML report (open in a browser and capture screenshots).
7. All of the above plus opening the output folder.

Command-line form:

```bat
data_factory\advisor_reports.py --inventory "D:\FinSight\04_Document_Inventory\pilot-YYYYMMDD" --extraction "D:\FinSight\05_Extracted_Text\pilot-YYYYMMDD" --output "D:\FinSight\18_Advisor_Reports"
```

Any combination of `--inventory`, `--extraction`, `--reconciliation`, and `--preliminary` is accepted; sources you have not produced yet are reported as `NOT_AVAILABLE`, never guessed.

**Sanitization contract (always applied):** no absolute paths, no Windows user names, no file names, no SHA-256 hashes, no URLs, no secrets, no raw document text. Error details become sanitized category codes and counts. Institution/period detail is aggregate-only and requires the explicit `--include-reviewed-summaries` flag. The reports contain counts of documents, pages, errors, and coverage — never financial figures. Successful processing is never presented as financial verification.

**PNG dependency:** PNG rendering uses Pillow, now declared in `requirements.txt` (permissive HPND license; justification in the file). Without Pillow the clipboard, terminal, and HTML outputs remain fully available and the launcher explains what to do.

## 15. EXT-002 financial table candidates (prototype)

`table_extract.py` produces structured financial-table **candidates** (never canonical data, never approved values) from born-digital PDFs:

- Handles parentheses and trailing minus as negative amounts; distinguishes genuine zeros from dashes/blanks (missing, never zero).
- Detects ETB / ETB thousands / ETB millions unit statements and explicit note references.
- Preserves source document ID, PDF page, row label, column heading, raw token, raw numeric value, unit, normalized value where justified, and warnings — as JSON and CSV.

pdfplumber is an **optional** dependency (MIT-licensed) isolated in `requirements-table.txt`; it is deliberately not installed by default. After extraction, `evaluate_gold_pages.py` compares candidates against reviewer-annotated gold pages (`gold_pages/annotation_template.csv` format) and reports measured metrics: table detection, row identification, period-column association, numeric transcription, unit recognition, page correctness, missing values, false extractions, and a human-correction-effort proxy. **No accuracy claim may be made for real reports until founder-supplied real-document gold pages have been evaluated.**

## 13. Text-quality triage from DF-02 outputs

Run after native text extraction. This reads DF-02 JSON only; it does not re-open PDFs or run OCR. It writes one row per document with page numbers/counts for good text (100+ extracted characters by default), little text, no text, likely balance sheet pages and likely income-statement pages. Statement-page detection uses DF-02 section candidates and visible text keywords. These are review leads, not verified statement labels or a guarantee that text is complete.

```bat
"%APP%\data_factory\.venv\Scripts\python.exe" "%APP%\data_factory\text_quality_report.py" --input "%WS%\05_Extracted_Text\full-RUN" --output "%WS%\14_Processing_Logs\text-quality-RUN"
```

Set `APP` to the extracted software folder and `WS` to the data workspace in the same Command Prompt window first. The tool prints a short aggregate sentence for copy/paste. Full details are `text_quality_by_document.csv` and `text_quality_report.json`. `--extraction` remains a backward-compatible alias for `--input`; `--overwrite` is required to replace existing report files.

## 14. EXT-002 selected-page table candidates

First install the optional table-extraction dependencies in the project environment (once, after reviewing `docs/architecture/PDF_TABLE_EXTRACTION_EVALUATION.md`):

```bat
"%APP%\data_factory\.venv\Scripts\python.exe" -m pip install -r "%APP%\data_factory\requirements-table.txt"
```

Then pass the same source directory used for DF-02 plus the text-quality CSV. Directory mode reads only the union of likely balance-sheet/income-statement page numbers from that report; documents with no statement-page candidates are skipped. Errors are isolated per document. Use a new output folder for each run:

```bat
"%APP%\data_factory\.venv\Scripts\python.exe" "%APP%\data_factory\table_extract.py" --input "%WS%\03_Pilot_Documents" --quality-report "%WS%\14_Processing_Logs\text-quality-pilot\text_quality_by_document.csv" --output "%WS%\06_Extracted_Tables\pilot-RUN"
```

For one PDF only, use `--input "path\report.pdf" --pages "12,14-16" --output "path\candidates"`. Page numbers are **1-based PDF page indexes**, not printed page labels. `--pdf` remains an alias for `--input`. In batch mode, `--pdf` also remains accepted as the input option and `--quality-report` selects pages. `--max-pages` optionally caps selected pages for trials.

Output includes per-document `table_candidates_*.json/.csv`, `table_extraction_batch_summary.json`, and `table_extraction_batch_errors.csv`. Every extracted cell remains `candidate_not_verified`; the tool does not import or modify `data/verified_dataset.json`. Re-run into a new output folder, or use `--overwrite` only after reviewing existing outputs. Real annual-report accuracy has not been established by synthetic tests.

## 15. CLI naming compatibility

`inventory.py` and `extract_text.py` use `--input` / `--output`. Other tools now accept those common names while retaining their previous options: table extraction `--pdf` (alias of `--input`), reconciliation `--documents` (alias of `--input`), evaluation `--candidates` (alias of `--input`), and advisor reports `--extraction` (alias of `--input`). Existing scripts and commands using the old option names remain supported.

## DF-03: isolate encrypted and page-error documents

After native extraction, inspect existing per-document JSON outputs without rerunning extraction or blocking a batch:

```bat
python data_factory/isolate_errors.py --input D:\finsight\extraction --output D:\finsight\manual_review
```

Writes `isolated_error_summary.json` and `isolated_error_review.csv`. It reports encrypted files and documents with page-level errors separately; malformed JSON outputs are isolated in the summary. Password attempts and OCR are deliberately not performed. All findings require manual review.

## EXT-002 batch resume, candidate normalization, and DEC-001 demo

Directory-mode `table_extract.py --input` accepts the source PDF folder and a DF-02 quality JSON (`text_quality_report.json`) or CSV (`text_quality_by_document.csv`). It extracts only the union of listed likely balance-sheet, income-statement, and cash-flow page indices. Use `--resume` to skip existing per-document JSON outputs after an interrupted run; `--overwrite` reprocesses and replaces files. Single-PDF `--input report.pdf --pages "12,14-16"` remains supported.

Normalize raw table candidate JSONs into structured review-only candidates with period-header and unit-scale hints:

```bat
python data_factory\normalize_tables.py --input "D:\FinSight\06_Extracted_Tables\pilot-RUN" --output "D:\FinSight\07_Financial_Candidates"
```

The output path is supplied by the operator. Keyword statement classification, fiscal-header parsing and unit scale are candidates for review, not approved facts; malformed inputs are isolated in `normalization_summary.json`. No output is promoted into the canonical dataset.

Run the deterministic synthetic DEC-001 campaign illustration from the repository root:

```bat
python scripts\run_deposit_campaign_simulation.py
python scripts\run_deposit_campaign_simulation.py --output "D:\FinSight\07_Financial_Candidates\campaign_demo.json"
```

It shows Conservative/Base/Optimistic results and CASA/term blended funding-cost assumptions. Defaults are demonstration assumptions, not measured bank/customer data, a prediction, or an approved recommendation.

## HUMAN-001: candidate review and guarded ingestion

`verify_candidates.py` recomputes each PDF SHA-256 under `--pdf-root`, checks source page/table citation fields, compares raw/unit/normalized scale, checks Balance Sheet totals when all three mapped totals are present, and reports adjacent-opening mismatches or missing opening-balance inputs when supplied. Batch mode is validation only and never approves. Interactive mode requires an auditor identity and a separate explicit yes/no decision for each row that passes blocking checks:

```bat
python data_factory\verify_candidates.py --input "D:\FinSight\07_Financial_Candidates\Full_001\financial_review_candidates.csv" --pdf-root "D:\FinSight\03_Pilot_Documents" --output "D:\FinSight\08_Reviewed_Data" --mode batch
python data_factory\verify_candidates.py --input "D:\FinSight\07_Financial_Candidates\Full_001\financial_review_candidates.csv" --pdf-root "D:\FinSight\03_Pilot_Documents" --output "D:\FinSight\08_Reviewed_Data" --mode interactive --auditor "Analyst Name"
```

The CSV must carry/receive institution, canonical source-document ID, period, metric mapping, canonical ETB-million value, original value/unit, PDF and printed-page citation (or an explicitly reviewed `not printed` value), table title, source-relative path, and source hash. Missing provenance/check inputs block approval; tables and line items still require analyst judgment. Reconcile source IDs to the canonical registry before ingestion.

`ingest_verified_data.py` is dry-run by default. It is additive only, refuses unapproved/missing/unregistered/conflicting records, and will not update or remove any existing observation. A real write requires `--apply` and runs the full repository-baseline regression gate against the selected dataset before and after the write. For repository `data/verified_dataset.json`, it also rebuilds generated app exports and gates again. A supplied D: database path is accepted only when it matches the existing historical baseline; only repository-local targets trigger generated JS/CSV rebuilding:

```bat
python data_factory\ingest_verified_data.py --approved "D:\FinSight\08_Reviewed_Data\approved_observations.json"
python data_factory\ingest_verified_data.py --approved "D:\FinSight\08_Reviewed_Data\approved_observations.json" --dataset "D:\FinSight\09_Verified_Database\verified_dataset.json" --apply
```

Only run `--apply` after confirming each analyst approval and source registration. This tool does not ingest new institution records, resolve source conflicts, or change prior observations. A new source document must be supplied as an explicitly human-approved `source_documents` list in a source-registry JSON via `verify_candidates.py --source-registry`; each record requires canonical source metadata and review identity/timestamp. Keep private review outputs local; never commit them.

DEC-001 demo export options (run from repository root; defaults remain synthetic):

```bat
python scripts\run_deposit_campaign_simulation.py --csv --html --png --output-dir "D:\FinSight\18_Advisor_Reports\DEC001_Full_001"
```

The CSV/HTML/PNG summaries clearly label scenario numbers as synthetic illustrations. PNG output uses the declared Pillow dependency. No campaign plan is treated as a decision or recommendation.

For raw EXT-002 files generated before hash embedding was added, pass `--pdf-root "D:\FinSight\03_Pilot_Documents"` to `normalize_tables.py` to recompute the source PDF SHA-256 from each candidate's preserved relative path. If a relative path is absent or does not resolve under the selected root, the hash remains unavailable and HUMAN-001 will block approval.

## DATA-003 line-item alignment and RESEARCH-001 benchmarks

`line_item_matcher.py` suggests canonical metric IDs for common Ethiopian commercial-bank IFRS labels. It returns an exact/contained/fuzzy method and confidence. `normalize_tables.py` writes `metric`, match confidence, and method into the flattened candidate CSV; `verify_candidates.py` consumes those mappings, uses them in Balance Sheet grouping, and displays the suggested key/confidence during interactive review. Unmatched/low-confidence rows remain blocked for manual mapping. A batch pass is a validation result, never analyst approval.

Benchmark and executive brief commands (run at the repository root):

```bat
python research\benchmarking_engine.py --input data\verified_dataset.json --output "D:\FinSight\18_Advisor_Reports\Full_001\benchmarking.json"
python research\build_executive_brief.py --input data\verified_dataset.json --output-dir "D:\FinSight\18_Advisor_Reports\Full_001"
```

The benchmark excludes unverified/pending rows and ambiguous conflicting values. Deposit growth and ROA/ROE use consecutive fiscal years only; ROA/ROE may use an explicitly marked reviewer-verified adjacent comparative/restatement column. No first-year proxy or gap filling. Market share is explicitly among covered banks for that year, not full-market share. CASA/term mix, deposit cost of funds, and NIM remain null unless canonical source observations provide the needed product balances/pricing and interest-earning assets. Reports preserve coverage and missing-data diagnostics. The included campaign scenario table is synthetic and is not an institution-specific forecast or recommendation.

The unified launcher now offers direct entries 1–9 for Inventory, Native Extraction, Table Extraction, Normalize, Verify, Ingest, Benchmark, Campaign Simulation, and Executive Brief; A–D provide Reconcile, Advisor Reports, Tests, and Open Folder. Ingest always runs a dry run first and asks separately before applying; regression failure stops the write.
