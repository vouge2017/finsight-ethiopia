# FinSight Ethiopia — Founder Operating Guide

**Audience:** founder/advisor using Windows 10/11
**Last checked:** 2026-12-19 UTC · repository main `3395b3ca029b74a4e28f8b985c3de7ba1f560b0e`
**Important:** the founder reports a local workspace, 18 folders, an approximately 200-report collection and preliminary acquisition CSVs. Those files are not accessible to this repository session; counts, readability and processing remain unverified. Outputs are not a financial audit/review.

## 1. Download a project version

1. Open <https://github.com/vouge2017/finsight-ethiopia> in a browser.
2. Use **main** after confirming the relevant PRs are merged. The current main version includes the unified Data Factory launcher and preliminary registry reconciliation adapter.
3. Download **Code → Download ZIP** (direct archive: <https://github.com/vouge2017/finsight-ethiopia/archive/refs/heads/main.zip>), then extract the archive.
4. Place the extracted software folder at `D:\FinSight\01_Software\finsight-ethiopia-main` if desired (or another user-controlled folder such as `D:\FinSight\Project`). The archive's actual extracted folder may have a GitHub-generated suffix; rename it locally if you prefer. The tools use their own location and separately selected document/output folders; the names need not match.
5. Do not extract the project into your PDF source folder. Keep original source documents and private extraction outputs outside public GitHub.
5. The current repository has no GitHub Pages deployment. The site runs locally from the downloaded files; no public production application URL is confirmed.

## 2. Start the browser application

### Simple option

Open the extracted project folder and double-click `index.html`. The app is static and offline-capable for local dataset use. Browser data/settings can be stored in localStorage; it is not a shared multi-user database.

### If the browser blocks local file features

1. Ensure Python 3.10+ is available as `python` (the launchers also accept `py -3` when installed).
2. In the project folder, click the address bar, type `cmd`, press Enter.
3. Run `python -m http.server 8000` (or `py -3 -m http.server 8000` if the Python launcher is installed).

3. Run `python -m http.server 8000`.
4. Open <http://localhost:8000> in your browser. Close the Command Prompt window to stop the local server.

The current app has a dashboard, comparison, deposit view, and Scenario Simulator. The simulator includes an aggregate campaign-case builder with explicitly synthetic example inputs, transparent scenario math, editable pilot actions/KPIs, a human decision record, and JSON export. It is not connected to customer-level records and is not an approved forecast. The app also has Ask FinSight, report printing, and local CSV data administration/import/export. It does not have user accounts, server sync, paid subscriptions, publication center, or editable PowerPoint/financial Excel report generation.

To explore the decision-case slice, open **Scenario Simulator** in the left navigation and scroll to **Retail Deposit Mobilization — Campaign Case Builder**. Enter aggregate assumptions manually or click **Load clearly synthetic example**. The example and exported case are marked as synthetic/draft. Do not enter customer names, account identifiers, employer-confidential information or personal data. The evidence references typed into the form are notes only; the application does not validate them as source citations yet.

## 3. Run DF-01 document inventory (safe metadata scan)

**DF-01 lists files and checks PDF metadata; it does not extract financial figures or OCR.**

**Recommended: use the unified launcher**

1. For the pilot, copy five representative report PDFs (not the only originals) into `D:\FinSight\03_Pilot_Documents`. Do not rename or edit the originals just to satisfy the tool.
2. Open the extracted software folder's `data_factory` subfolder and double-click **`START_FINSIGHT_DATA_FACTORY.bat`**. It detects `py -3` or `python`, creates its `.venv` beside the software, and asks before installing the declared `pypdf` dependency. A per-user Python install is sufficient; administrator access is not requested.
3. Select **option 1 (Document Inventory)**. The tool opens source/output folder pickers. Select `D:\FinSight\03_Pilot_Documents`, then a new output folder such as `D:\FinSight\04_Document_Inventory\pilot-YYYYMMDD`. Folder names and paths may contain spaces/parentheses. Do not choose the source folder or a subfolder as output.
4. Processing is sequential. Review the on-screen summary and generated registry/errors before moving to the full collection. The software folder can be elsewhere; no matching folder names are required.

**Alternative: use the individual launcher**

1. Confirm Python 3.10+ with `python --version` in Command Prompt. The launchers try `py -3` first and fall back to `python`; a missing `py` command alone is okay.
2. To minimize C: usage, extract the project on D: if practical. Open `data_factory` and double-click `run_inventory.bat`.
3. Choose the root folder containing reports when prompted. Processing is sequential; no parallel OCR or large model is run.
4. Choose a **separate output folder on D:**, for example `D:\FinSight\Inventory Results`. Never select the source folder or a subfolder as output.
5. On first run, the launcher may ask permission to install the declared `pypdf` dependency from your configured package index. It does not send your documents. Decline if you do not want the package downloaded.
6. Wait for the summary. Keep originals unchanged. Existing inventory result files will not be overwritten unless you pass `--overwrite`; choose a new dated output folder to retain earlier results.

You can pass folders from Command Prompt:

```bat
data_factory\run_inventory.bat --input "D:\FinSight\Annual Reports" --output "D:\FinSight\Inventory 2026-12-19"
```

Review `inventory_summary.json` first for totals. `document_registry.csv` lists file metadata, checksums and provisional filename matches; `coverage_matrix.csv` is a provisional institution/year count; `exact_duplicates.csv` flags byte-identical copies (nothing is deleted); `inventory_errors.csv` lists invalid/encrypted files and unresolved names. Filename guesses are not confirmed document identities. Registry paths, filenames and URLs may be sensitive; do not share the full registry without review.

## 4. Run DF-02 page text extraction (new, candidate text only)

This initial workflow extracts native/selectable text page by page. It does not OCR scans, identify financial tables/values, verify sources, or add anything to the canonical dataset.

1. After inventory review, open the software folder's `data_factory` subfolder and double-click `START_FINSIGHT_DATA_FACTORY.bat`; choose **option 2 (Native Text Extraction)**. (The individual `run_extract_text.bat` remains available.)
2. Choose the same five-report pilot source folder and a new, separate output folder such as `D:\FinSight\05_Extracted_Text\pilot-YYYYMMDD`. Use the same inventory's `document_registry.json` with the command-line form below if you need stable registry IDs. The unified launcher creates the project `.venv` and asks before installing `pypdf` if needed.
3. Optional command-line form, preserving document IDs from DF-01:

```bat
data_factory\run_extract_text.bat --input "D:\FinSight\Annual Reports" --output "D:\FinSight\Extracted Text 2026-12-19" --registry "D:\FinSight\Inventory 2026-12-19\document_registry.json"
```

4. Outputs are `documents\<sha256>.json` (one JSON per PDF with PDF page number and extracted text), `extraction_summary.json`, `extraction_errors.csv`, and `extraction.log`.
5. Printed page numbers and section labels are candidates only. `no_native_text_ocr_candidate` means review the page; it does not prove a scan needs OCR.
6. If interrupted, rerun with `--resume` using the same source/output paths. Completed file outputs are skipped only when the hash and relative filename still match. Without `--resume`, a non-empty output directory is refused.
7. Text outputs may contain complete report content and should be protected like the originals. Do not put PDFs, extracted full text, credentials or sensitive registries into public GitHub or send them to an AI provider without an approved data-handling decision.

The full collection can follow only after reviewing the five-file pilot outputs: inventory the collection into a new dated output folder, review unreadable/encrypted/duplicate/provisional-name cases, then run text extraction into a separate dated folder. Extraction can resume with `--resume` using the same input and output. Do not rerun inventory into a populated output unless explicitly using its documented overwrite option. The extractor is sequential; it isolates PDF errors and does native selectable text only. Temp/atomic files are created beside extracted outputs, so choose an output under the workspace on D: to keep those files there. It does not let you route scratch files to a separate `15_Temporary_Files` folder yet.

### Optional: reconcile the preliminary registration CSV

From the unified menu choose **option 3**, then use the file/folder pickers for `FinSight_Document_List.csv`, the folder containing those registered copies, (optionally) the official DF-01 output folder, and a separate report folder (for example `D:\FinSight\14_Processing_Logs\reconciliation-YYYYMMDD`). This checks expected columns, safely resolves paths under the selected root, recalculates file size/SHA-256 and compares path/hash with official DF-01 when supplied. The report is diagnostic only: preliminary document numbers and copy aliases remain as-is, no canonical IDs are assigned, and no duplicates are deleted. Keep full reports private; the report includes file names/paths and hashes.

### Text-quality report and selected-page EXT-002 prototype

After DF-02 completes, set `APP` to the extracted software folder and `WS` to the workspace. This reads the extraction JSON and creates per-document CSV/JSON page-quality results plus a short copyable console summary. Good/little/no-text thresholds and likely statement page labels are heuristic; no OCR is run.

```bat
set "APP=D:\FinSight\01_Software\finsight-ethiopia-main"
set "WS=D:\FinSight"
"%APP%\data_factory\.venv\Scripts\python.exe" "%APP%\data_factory\text_quality_report.py" --input "%WS%\05_Extracted_Text\full-RUN" --output "%WS%\14_Processing_Logs\text-quality-RUN"
```

For optional EXT-002 table candidates, install the optional dependency in the project venv once, then give the tool the **same source root** used for text extraction and the quality-report CSV. It will scan only the reported likely balance-sheet/income-statement pages. Replace `RUN` and source locations with the actual run folder names; create new output folders rather than overwriting earlier candidates.

```bat
"%APP%\data_factory\.venv\Scripts\python.exe" -m pip install -r "%APP%\data_factory\requirements-table.txt"
"%APP%\data_factory\.venv\Scripts\python.exe" "%APP%\data_factory\table_extract.py" --input "%WS%\02_Original_Documents" --quality-report "%WS%\14_Processing_Logs\text-quality-RUN\text_quality_by_document.csv" --output "%WS%\06_Extracted_Tables\full-RUN"
```

Table values remain `candidate_not_verified` in CSV/JSON outputs. This prototype does not edit `verified_dataset.json`; reviewer approval and a controlled reversible import are still future work. OCR, reviewed gold annotations from real reports, and real-document accuracy evaluation remain incomplete.

## 5. Understand the canonical financial information

- `data/verified_dataset.json` is the canonical checked-in structured dataset; do not edit generated `data/verified_dataset.js` or CSV exports directly.
- `node scripts/build_data.js` regenerates derived exports from the canonical JSON. Do not run it after manual file edits unless you intend the generated files to update.
- `node js/validator.js data/verified_dataset.json` runs consistency checks. Warnings are material and do not mean source conflicts are resolved.
- `node tests/run.js` runs the JavaScript test suite.
- Canonical data currently covers seven banks over 20 bank-year groups, with 262 observations; it is not full-market coverage. NBE industry aggregate fields remain empty. Six CBO/Zemen comparative conflicts and three duplicate-document candidate groups are flagged for review.
- Do not quote market shares as Ethiopia-wide market share from this dataset. Any such value needs compatible, reviewed NBE denominators and periods.

Current CSV/JSON exports can be used for analysis after reviewing coverage, source pages, verification status, period and definitions. Missing values are unknown; never replace blanks with zero. The browser's report builder makes printable reports; no automatic professional PPTX/XLSX is implemented.

## 6. Data backups and safe sharing

- Keep two private backups of source PDFs and acquisition manifests (for example an encrypted external drive plus an approved organization storage location).
- Back up DF-01 registries and DF-02 outputs to an access-controlled location; they can include confidential filenames, URLs and extracted report text.
- Never add raw PDFs, full-text extraction output, API keys, browser secrets or private finance materials to a public repository.
- Before sharing a progress packet, prefer counts and reviewed aggregate coverage; remove local machine paths, sensitive URLs and identifying metadata unless the recipient is authorized.
- Do not overwrite canonical dataset files without a reviewable change, validation, and documented approval.

## 7. AI use and limitations

Ask FinSight can use OpenAI, Mistral or Gemini when configured with a user-authorized API key; it also has a deterministic keyword fallback. Live answers have not been validated against a gold set of page-level financial documents. Do not treat the feature as a verified financial analyst or rely on unsourced model answers. No local language model is installed or supported. API calls send request context to the selected provider; do not use confidential reports unless provider/privacy approval has been obtained.

## 8. Report issues / provide a useful progress packet

For a technical review, provide only what is safe and useful:

- project branch/commit and app/test command;
- DF-01 `inventory_summary.json` count fields and a redacted `inventory_errors.csv` summary;
- DF-02 aggregate extraction status counts and a few approved/redacted examples (not full report text);
- which Windows/Python version was used;
- whether original source files remained unchanged;
- questions for the financial reviewer (especially unresolved comparative figures).

Do not upload every PDF or a full registry to a coding session. If a human needs to validate a finding, share only an authorized page excerpt or a secure source reference using an approved channel.

## 9. Start a new coding-AI session

Share the repository URL and ask the agent to read, in order: `AGENTS.md`, `MASTER_EXECUTION_PLAN.md`, `PROJECT_STATUS.md`, `TASK_BOARD.md`, `docs/PROJECT_IMPLEMENTATION_AUDIT.md`, then the relevant product/methodology and Data Factory documents. Ask it to verify current GitHub branch/PR/main state and tests before editing. State that source PDFs and sensitive extraction outputs must remain local. The current coding focus is **DEC-001: the deposit campaign case-builder vertical slice** and safe suppression of non-adjacent ROA/ROE averages. REP-003 is implemented and active but its initial measured baseline still needs owner review; unresolved CBO/Zemen conflicts still require original-source adjudication.

## 10. Troubleshooting

- **Python is not recognized:** install Python 3.10+ for your Windows user. The `.bat` launchers try `py -3` first, then `python`. If neither works, reinstall Python with the launcher option selected (or ensure `python` is on PATH), then reopen Explorer/Command Prompt.

- **`py` is not recognized:** the updated `.bat` launchers fall back to `python`; confirm with `python --version`. Install Python 3.10+ and add it to PATH only if `python` is also unavailable.
- **Dependency prompt:** only the listed `pypdf` dependency is required for these tools. Approving install contacts your configured package index; no PDFs are transmitted. If declining, ask technical support for an approved offline install process.
- **Folder picker fails:** pass quoted `--input` and `--output` arguments in Command Prompt.
- **Output is inside source folder:** choose a separate folder; the tool refuses output within the source tree to avoid rescanning its generated files.
- **Encrypted/unreadable PDF:** preserve the original and record an authorized acquisition/review action; do not bypass protection without permission.
- **No extracted text:** the PDF may be scanned/image-only, blank, or malformed. DF-02 does not OCR; this requires later review.
- **Resume output:** use `--resume` only with the original output folder and same source. Use a new dated output folder for a separate run.
- **App not showing changes:** hard refresh (Ctrl+F5), confirm correct extracted project folder, or use the local server command above.

## 11. Share sanitized summaries with your AI advisor

Your advisory platform accepts pasted text and PNG/JPG images but not CSV/JSON/TXT uploads. The unified launcher now includes **option 6 — Advisor Reports**, built exactly for this:

1. After running inventory/extraction/reconciliation, open the launcher and choose **6**.
2. Pick what to generate: clipboard text, terminal text, PNG summary, paginated PNG coverage reports, paginated PNG error summaries, a local HTML page, or everything at once.
3. The default output folder is `D:\FinSight\18_Advisor_Reports`.
4. Paste the clipboard text into your advisor, or attach the generated PNG files. For long reports, open the HTML file in your browser and capture screenshots.

The summaries are sanitized by design: no paths, no user names, no file names, no hashes, no URLs, no document text — only counts of documents, pages, errors, and coverage. Reports say `NOT_AVAILABLE` for anything not yet measured rather than guessing. They never contain financial figures, and successful processing is never presented as financial verification.

## 12. Not yet available

Independent review of the founder's reported full 198-document run; real-page accuracy evaluation for the optional table-candidate prototype; OCR; narrative search index; financial review queue; approved canonical publishing; local AI; professional PPTX/XLSX generation; research publication center; customer research request intake; user accounts; commercial APIs/subscriptions; public GitHub Pages deployment. The five-report results and ongoing 198-file run are founder-reported and were not accessed by this repository session.
