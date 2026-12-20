# FinSight Ethiopia — Founder Operating Guide

**Audience:** founder/advisor using Windows 10/11
**Last checked:** 2026-12-19 UTC
**Important:** this guide describes currently existing local features. It does not imply the 212 reported document candidates have been acquired or processed, or that any output is a financial audit/review.

## 1. Download a project version

1. Open <https://github.com/vouge2017/finsight-ethiopia> in a browser.
2. For the latest approved version, use **main** after the relevant pull request is merged. Open the repository's **Pull requests** page to confirm the PR is merged; do not assume a coding branch is approved.
3. Choose **Code → Download ZIP**, save it, and extract to a normal user-controlled folder such as `Documents\FinSight`.
4. Do not extract the project into your PDF source folder. Keep original source documents and private extraction outputs outside public GitHub.
5. The current repository has no GitHub Pages deployment. The site runs locally from the downloaded files; no public production application URL is confirmed.

## 2. Start the browser application

### Simple option

Open the extracted project folder and double-click `index.html`. The app is static and offline-capable for local dataset use. Browser data/settings can be stored in localStorage; it is not a shared multi-user database.

### If the browser blocks local file features

1. Ensure Python 3.10+ is available as `python` (the launchers also accept `py -3` when installed).
2. In the project folder, click the address bar, type `cmd`, press Enter.
vibe/dec-001-workflow-341f72
3. Run `python -m http.server 8000` (or `py -3 -m http.server 8000` if the Python launcher is installed).

3. Run `python -m http.server 8000`.
main
4. Open <http://localhost:8000> in your browser. Close the Command Prompt window to stop the local server.

The current app has a dashboard, comparison, deposit view, and Scenario Simulator. The simulator includes an aggregate campaign-case builder with explicitly synthetic example inputs, transparent scenario math, editable pilot actions/KPIs, a human decision record, and JSON export. It is not connected to customer-level records and is not an approved forecast. The app also has Ask FinSight, report printing, and local CSV data administration/import/export. It does not have user accounts, server sync, paid subscriptions, publication center, or editable PowerPoint/financial Excel report generation.

To explore the decision-case slice, open **Scenario Simulator** in the left navigation and scroll to **Retail Deposit Mobilization — Campaign Case Builder**. Enter aggregate assumptions manually or click **Load clearly synthetic example**. The example and exported case are marked as synthetic/draft. Do not enter customer names, account identifiers, employer-confidential information or personal data. The evidence references typed into the form are notes only; the application does not validate them as source citations yet.

## 3. Run DF-01 document inventory (safe metadata scan)

**DF-01 lists files and checks PDF metadata; it does not extract financial figures or OCR.**

vibe/dec-001-workflow-341f72
1. Ensure Python 3.10+ is installed (`python --version` or `py --version` in Command Prompt).
2. Open `data_factory` and double-click `run_inventory.bat`.
3. Choose the root folder containing reports when prompted.
4. Choose a **separate output folder**, for example `Documents\FinSight Inventory 2026-12-19`. Never select the source folder or a subfolder as output.

1. Confirm Python 3.10+ with `python --version` in Command Prompt. The launchers try `py -3` first and fall back to `python`; a missing `py` command alone is okay.
2. To minimize C: usage, extract the project on D: if practical. Open `data_factory` and double-click `run_inventory.bat`.
3. Choose the root folder containing reports when prompted. Processing is sequential; no parallel OCR or large model is run.
4. Choose a **separate output folder on D:**, for example `D:\FinSight\Inventory Results`. Never select the source folder or a subfolder as output.
main
5. On first run, the launcher may ask permission to install the declared `pypdf` dependency from your configured package index. It does not send your documents. Decline if you do not want the package downloaded.
6. Wait for the summary. Keep originals unchanged. Existing inventory result files will not be overwritten unless you pass `--overwrite`; choose a new dated output folder to retain earlier results.

You can pass folders from Command Prompt:

```bat
data_factory\run_inventory.bat --input "D:\FinSight\Annual Reports" --output "D:\FinSight\Inventory 2026-12-19"
```

Review `inventory_summary.json` first for totals. `document_registry.csv` lists file metadata, checksums and provisional filename matches; `coverage_matrix.csv` is a provisional institution/year count; `exact_duplicates.csv` flags byte-identical copies (nothing is deleted); `inventory_errors.csv` lists invalid/encrypted files and unresolved names. Filename guesses are not confirmed document identities. Registry paths, filenames and URLs may be sensitive; do not share the full registry without review.

## 4. Run DF-02 page text extraction (new, candidate text only)

This initial workflow extracts native/selectable text page by page. It does not OCR scans, identify financial tables/values, verify sources, or add anything to the canonical dataset.

1. Open `data_factory` and double-click `run_extract_text.bat`.
2. Choose the same report folder and then a **new separate output folder**. On first run, you may be asked to approve installation of the already-declared `pypdf` dependency.
3. Optional command-line form, preserving document IDs from DF-01:

```bat
data_factory\run_extract_text.bat --input "D:\FinSight\Annual Reports" --output "D:\FinSight\Extracted Text 2026-12-19" --registry "D:\FinSight\Inventory 2026-12-19\document_registry.json"
```

4. Outputs are `documents\<sha256>.json` (one JSON per PDF with PDF page number and extracted text), `extraction_summary.json`, `extraction_errors.csv`, and `extraction.log`.
5. Printed page numbers and section labels are candidates only. `no_native_text_ocr_candidate` means review the page; it does not prove a scan needs OCR.
6. If interrupted, rerun with `--resume` using the same source/output paths. Completed file outputs are skipped only when the hash and relative filename still match. Without `--resume`, a non-empty output directory is refused.
7. Text outputs may contain complete report content and should be protected like the originals. Do not put PDFs, extracted full text, credentials or sensitive registries into public GitHub or send them to an AI provider without an approved data-handling decision.

Table extraction, OCR, financial candidate extraction, reviewer approval, and canonical publishing are not yet available.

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

 vibe/dec-001-workflow-341f72
- **Python is not recognized:** install Python 3.10+ for your Windows user. The `.bat` launchers try `py -3` first, then `python`. If neither works, reinstall Python with the launcher option selected (or ensure `python` is on PATH), then reopen Explorer/Command Prompt.

- **`py` is not recognized:** the updated `.bat` launchers fall back to `python`; confirm with `python --version`. Install Python 3.10+ and add it to PATH only if `python` is also unavailable.
 main
- **Dependency prompt:** only the listed `pypdf` dependency is required for these tools. Approving install contacts your configured package index; no PDFs are transmitted. If declining, ask technical support for an approved offline install process.
- **Folder picker fails:** pass quoted `--input` and `--output` arguments in Command Prompt.
- **Output is inside source folder:** choose a separate folder; the tool refuses output within the source tree to avoid rescanning its generated files.
- **Encrypted/unreadable PDF:** preserve the original and record an authorized acquisition/review action; do not bypass protection without permission.
- **No extracted text:** the PDF may be scanned/image-only, blank, or malformed. DF-02 does not OCR; this requires later review.
- **Resume output:** use `--resume` only with the original output folder and same source. Use a new dated output folder for a separate run.
- **App not showing changes:** hard refresh (Ctrl+F5), confirm correct extracted project folder, or use the local server command above.

## 11. Not yet available

Native Windows acceptance of DF-01/02; processing of the founder's reported 212 candidates; table extraction, OCR, narrative search index, financial review queue, approved canonical publishing; local AI; professional PPTX/XLSX generation; research publication center; customer research request intake; user accounts; commercial APIs/subscriptions; public GitHub Pages deployment. No founder PDF collection has been accessed or processed by this session.
