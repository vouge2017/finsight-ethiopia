# PDF table extraction evaluation — EXT-002 / EXT-007

**Status:** candidate assessment only; no table library adopted. Updated 2026-12-21.

## Candidate: pdfplumber

- PyPI project `pdfplumber` currently reports a MIT license classifier and Python 3.12 support. Its runtime dependency declaration includes `pdfminer.six`, Pillow, and `pypdfium2` (versions are resolved by pip at install time).
- GitHub's license API identifies both `jsvine/pdfplumber` and `pdfminer/pdfminer.six` as MIT. This is a preliminary component check, not a legal clearance of a pinned dependency closure or bundled PDFium binary. Pillow and pypdfium2 notices, exact versions, transitive dependencies, and binary distribution terms still require a recorded review before installation/adoption.
- It is a plausible lightweight *candidate* for table geometry/text extraction from born-digital PDFs. It cannot guarantee financial row identity, column meaning, unit normalization, footnote binding, or scanned-page OCR. No accuracy claims are made.
- Do not add it to the default Data Factory requirements until dependency licensing and representative-page comparison are complete. Existing pypdf remains the DF-01/DF-02 baseline.

## Gold-page evaluation protocol

Use five authorized annual reports, kept outside Git, with at least one annotated page per requested layout: statement of financial position; profit/loss; cash flow; notes; and operational highlights. For each page, an authorized reviewer records source SHA-256, PDF page index (zero-based) and visible printed page (if any), statement/table kind, exact row label, column period, raw printed token, currency/unit, footnote marker, and reviewed normalized value only where conversion rules are explicit. Missing/blank cells must be distinguished from printed zero; parentheses retain negative sign. Keep uncertainty/illegibility as unresolved, not guessed.

Run candidate extraction to a separate local output; compare on a held-out annotated page set. Report exact match of row+period+raw token, normalized numeric match separately, unit/period/footnote accuracy, missing-versus-zero errors, and reviewer correction time. Stratify by layout and report. Do not tune and evaluate on the same pages without marking that limitation. Require human review before any financial observation can be approved.

`data_factory/gold_pages/annotation_template.csv` is an empty header-only template; it contains no actual report-derived examples. The data factory does not currently extract candidate tables or evaluate cell accuracy. EXT-002/EXT-007 remain pending real page annotations.
