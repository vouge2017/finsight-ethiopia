# Changelog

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
