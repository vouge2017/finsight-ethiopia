"""Synthetic-fixture tests for DF-REPORT-001 advisor report generation.

No real documents, paths outside the temp directory, or network access are used.
These tests verify metric aggregation, sanitization, and renderer behavior only.
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import advisor_reports as ar  # noqa: E402


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class AdvisorReportTestBase(unittest.TestCase):
    def setUp(self) -> None:
        import tempfile

        self._tmp = tempfile.TemporaryDirectory()
        self.base = Path(self._tmp.name).resolve()
        self.addCleanup(self._tmp.cleanup)

    # ---- fixture builders -------------------------------------------------

    def make_inventory(self) -> Path:
        folder = self.base / "inventory"
        # exist_ok: setUp may already have built this fixture for the same test
        folder.mkdir(exist_ok=True)
        rows = [
            {"relative_path": "a.pdf", "sha256": sha("a"), "pdf_status": "valid", "encrypted": "False",
             "page_count": "10", "pages_with_text": "10", "ocr_assessment": "native_text_available"},
            {"relative_path": "b.pdf", "sha256": sha("a"), "pdf_status": "valid", "encrypted": "False",
             "page_count": "20", "pages_with_text": "18", "ocr_assessment": "mixed_native_text_and_no_text_pages"},
            {"relative_path": "c.pdf", "sha256": sha("c"), "pdf_status": "valid", "encrypted": "False",
             "page_count": "15", "pages_with_text": "15", "ocr_assessment": "native_text_available"},
            {"relative_path": "d.pdf", "sha256": sha("d"), "pdf_status": "valid", "encrypted": "False",
             "page_count": "8", "pages_with_text": "0", "ocr_assessment": "likely_ocr_required_all_pages"},
            {"relative_path": "e.pdf", "sha256": sha("e"), "pdf_status": "valid", "encrypted": "False",
             "page_count": "0", "pages_with_text": "0", "ocr_assessment": "empty_pdf"},
            {"relative_path": "f.pdf", "sha256": sha("f"), "pdf_status": "encrypted", "encrypted": "True",
             "page_count": "", "pages_with_text": "", "ocr_assessment": "not_assessed_encrypted"},
        ]
        with (folder / "document_registry.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        (folder / "inventory_summary.json").write_text(json.dumps({
            "documents_total": 6, "pdf_files": 6, "valid_pdfs": 4,
            "invalid_or_unreadable_pdfs": 1, "encrypted_pdfs": 1,
            "exact_duplicate_files": 1, "ocr_likely_all_pages": 1,
            "ocr_likely_some_pages": 0, "documents_needing_classification_review": 2,
            "inventory_issue_count": 3, "run_at_utc": "2026-12-20T10:00:00+00:00",
        }), encoding="utf-8")
        with (folder / "coverage_matrix.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=[
                "institution_candidate", "fiscal_year_candidate", "classification_status", "document_count"])
            writer.writeheader()
            writer.writerows([
                {"institution_candidate": "Awash Bank", "fiscal_year_candidate": "2021/22",
                 "classification_status": "provisional_single_match", "document_count": "2"},
                {"institution_candidate": "UNRESOLVED", "fiscal_year_candidate": "UNRESOLVED",
                 "classification_status": "needs_review", "document_count": "1"},
            ])
        with (folder / "inventory_errors.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=["relative_path", "issue_type", "details"])
            writer.writeheader()
            writer.writerows([
                {"relative_path": "f.pdf", "issue_type": "encrypted", "details": "Password-protected PDF"},
                {"relative_path": "g.pdf", "issue_type": "classification_review", "details": "ambiguous"},
                {"relative_path": "h.pdf", "issue_type": "classification_review", "details": "ambiguous"},
            ])
        with (folder / "exact_duplicates.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=["sha256", "relative_path", "duplicate_count"])
            writer.writeheader()
            writer.writerow({"sha256": sha("a"), "relative_path": "a.pdf; b.pdf", "duplicate_count": "2"})
        return folder

    def make_extraction(self) -> Path:
        folder = self.base / "extraction"
        folder.mkdir(exist_ok=True)
        (folder / "extraction_summary.json").write_text(json.dumps({
            "pdf_files_found": 5, "documents_extracted_this_run": 5,
            "documents_skipped_on_resume": 0,
            "document_status_counts_this_run": {"extracted": 4, "extracted_with_page_errors": 1},
            "error_documents_this_run": 1, "run_at_utc": "2026-12-20T11:00:00+00:00",
        }), encoding="utf-8")
        with (folder / "extraction_errors.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=["relative_path", "document_id", "status", "details"])
            writer.writeheader()
            writer.writerow({"relative_path": "d.pdf", "document_id": "x", "status": "extracted_with_page_errors",
                             "details": "PDF page 3: ValueError"})
        return folder

    def make_reconciliation(self, matched: int, missing: int, stamp: str) -> Path:
        folder = self.base / "reconciliation"
        folder.mkdir(exist_ok=True)
        (folder / f"reconciliation_summary_{stamp}.json").write_text(json.dumps({
            "total_registered": matched + missing, "matched": matched, "changed": 0,
            "missing": missing, "official_inventory_matches": matched,
            "official_inventory_not_found": 0, "official_inventory_hash_mismatches": 0,
        }), encoding="utf-8")
        return folder

    def make_preliminary(self) -> Path:
        path = self.base / "FinSight_Document_List.csv"
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=[
                "Document_Number", "File_Name", "Relative_Path", "Size_Bytes", "SHA256",
                "Copy_Status", "Preliminary_Status"])
            writer.writeheader()
            writer.writerows([
                {"Document_Number": "P-1", "File_Name": "a.pdf", "Relative_Path": "a.pdf",
                 "Size_Bytes": "10", "SHA256": sha("a"), "Copy_Status": "Copied", "Preliminary_Status": "Registered"},
                {"Document_Number": "P-2", "File_Name": "c.pdf", "Relative_Path": "c.pdf",
                 "Size_Bytes": "15", "SHA256": sha("c"), "Copy_Status": "Copied", "Preliminary_Status": "Registered"},
                {"Document_Number": "P-3", "File_Name": "z.pdf", "Relative_Path": "z.pdf",
                 "Size_Bytes": "1", "SHA256": sha("z"), "Copy_Status": "Pending", "Preliminary_Status": "Draft"},
            ])
        return path


class TestMetricAggregation(AdvisorReportTestBase):
    def test_inventory_metrics(self) -> None:
        metrics = ar.load_inventory(self.make_inventory())
        assert metrics is not None
        self.assertEqual(metrics["documents_total"], 6)
        self.assertEqual(metrics["unique_content_hashes"], 5)
        self.assertEqual(metrics["duplicate_groups"], 1)
        self.assertEqual(metrics["duplicate_extra_copies"], 1)
        self.assertEqual(metrics["total_pdf_pages"], 53)
        self.assertEqual(metrics["pages_with_native_text"], 43)
        self.assertEqual(metrics["native_text_coverage"], "81.1%")
        self.assertEqual(metrics["empty_pdfs"], 1)
        self.assertEqual(metrics["encrypted_pdfs"], 1)
        self.assertEqual(metrics["institutions_resolved_count"], 1)
        self.assertEqual(metrics["inventory_error_categories"], {
            "classification_review": 2, "encrypted": 1})

    def test_extraction_and_newest_reconciliation(self) -> None:
        extraction = ar.load_extraction(self.make_extraction())
        assert extraction is not None
        self.assertEqual(extraction["pdf_files_found"], 5)
        self.assertEqual(extraction["document_status_counts"]["extracted_with_page_errors"], 1)
        self.make_reconciliation(matched=3, missing=2, stamp="20260101_000000")
        self.make_reconciliation(matched=5, missing=1, stamp="20260102_000000")
        reconciliation = ar.load_reconciliation(self.base / "reconciliation")
        assert reconciliation is not None
        self.assertEqual(reconciliation["matched"], 5)
        self.assertEqual(reconciliation["missing"], 1)

    def test_missing_sources_reported_as_not_available(self) -> None:
        self.assertIsNone(ar.load_inventory(self.base / "does_not_exist"))
        self.assertIsNone(ar.load_extraction(self.base / "does_not_exist"))
        self.assertIsNone(ar.load_reconciliation(self.base / "does_not_exist"))
        metrics = {"generated_at_utc": "now", "tool_version": "0.1.0",
                   "inventory": None, "extraction": None, "reconciliation": None, "preliminary": None}
        sections = ar.build_sections(metrics)
        text = ar.render_text_report(sections)
        self.assertIn(ar.NOT_AVAILABLE, text)
        self.assertIn("FinSight", text)


class TestSanitization(AdvisorReportTestBase):
    def test_sanitize_redacts_paths_users_hashes_urls(self) -> None:
        sample = (
            "Error at C:\\Users\\alice\\Docs\\report.pdf and /home/bob/x.pdf "
            f"hash {sha('q')} see https://example.com/secret?token=1"
        )
        cleaned = ar.sanitize_text(sample)
        self.assertNotIn("alice", cleaned)
        self.assertNotIn("bob", cleaned)
        self.assertNotIn("C:\\Users", cleaned)
        self.assertNotIn(sha("q"), cleaned)
        self.assertNotIn("https://", cleaned)
        self.assertIn("<path-removed>", cleaned)
        self.assertIn("<hash-removed>", cleaned)

    def test_text_report_excludes_filenames_by_default(self) -> None:
        metrics = {
            "generated_at_utc": "now", "tool_version": "0.1.0",
            "inventory": ar.load_inventory(self.make_inventory()),
            "extraction": ar.load_extraction(self.make_extraction()),
            "reconciliation": ar.load_reconciliation(self.make_reconciliation(3, 1, "20260103_000000")),
            "preliminary": ar.load_preliminary(self.make_preliminary()),
        }
        text = ar.render_text_report(ar.build_sections(metrics, include_reviewed_summaries=False))
        self.assertNotIn("a.pdf", text)
        self.assertNotIn("FinSight_Document_List", text)
        self.assertNotIn(str(self.base), text)
        self.assertNotIn("Awash Bank", text)  # reviewed summaries are opt-in
        detailed = ar.render_text_report(ar.build_sections(metrics, include_reviewed_summaries=True))
        self.assertIn("Awash Bank", detailed)  # aggregate institution/period only, still no file names

    def test_html_report_is_sanitized_and_self_contained(self) -> None:
        metrics = {
            "generated_at_utc": "now", "tool_version": "0.1.0",
            "inventory": ar.load_inventory(self.make_inventory()),
            "extraction": None, "reconciliation": None, "preliminary": None,
        }
        out = self.base / "out" / "advisor_report.html"
        ar.render_html_report(ar.build_sections(metrics), out)
        html = out.read_text(encoding="utf-8")
        self.assertIn("FinSight", html)
        self.assertNotIn("<script", html.casefold())
        self.assertNotIn(str(self.base), html)
        self.assertNotIn("https://", html)


class TestRenderers(AdvisorReportTestBase):
    def setUp(self) -> None:
        super().setUp()
        self.metrics = {
            "generated_at_utc": "now", "tool_version": "0.1.0",
            "inventory": ar.load_inventory(self.make_inventory()),
            "extraction": ar.load_extraction(self.make_extraction()),
            "reconciliation": None, "preliminary": None,
        }
        self.sections = ar.build_sections(self.metrics, include_reviewed_summaries=True)

    def test_png_reports_created_when_pillow_available(self) -> None:
        try:
            import PIL  # noqa: F401
        except ImportError:
            self.skipTest("Pillow not installed")
        files, warnings = ar.render_png_reports(self.sections, self.base / "png")
        self.assertEqual(warnings, [])
        self.assertGreaterEqual(len(files), 3)
        for path in files:
            self.assertTrue(path.exists())
            self.assertEqual(path.read_bytes()[:4], b"\x89PNG")

    def test_png_reports_degrade_gracefully_without_pillow(self) -> None:
        try:
            import PIL  # noqa: F401
        except ImportError:
            files, warnings = ar.render_png_reports(self.sections, self.base / "png")
            self.assertEqual(files, [])
            self.assertTrue(any("Pillow" in w for w in warnings))
            return
        self.skipTest("Pillow installed; graceful-degradation path not applicable")

    def test_clipboard_copy_never_raises(self) -> None:
        method, error = ar.copy_to_clipboard("FinSight sanitized summary test")
        self.assertTrue(method is None or isinstance(method, str))
        self.assertTrue(error is None or isinstance(error, str))

    def test_cli_end_to_end(self) -> None:
        try:
            import PIL  # noqa: F401
            pillow_available = True
        except ImportError:
            pillow_available = False
        out = self.base / "cli_out"
        code = ar.main([
            "--inventory", str(self.make_inventory()),
            "--extraction", str(self.make_extraction()),
            "--reconciliation", str(self.make_reconciliation(3, 1, "20260104_000000")),
            "--preliminary", str(self.make_preliminary()),
            "--output", str(out),
            "--no-terminal", "--png", "--html",
            "--include-reviewed-summaries",
        ])
        # Without Pillow the PNG step records a warning and the tool exits 1
        # (partial success); with Pillow installed everything must succeed.
        self.assertEqual(code, 0 if pillow_available else 1)
        self.assertTrue((out / "advisor_report.html").exists())
        if pillow_available:
            self.assertTrue(list(out.glob("advisor_*.png")))


class TestInputFlagAlias(unittest.TestCase):
    def test_input_aliases_extraction_and_output_keeps_name(self):
        parser = ar.build_parser()
        common = ["--output", "out"]
        modern = parser.parse_args(["--input", "extract", *common])
        legacy = parser.parse_args(["--extraction", "extract", *common])
        self.assertEqual(modern.extraction, legacy.extraction)
        self.assertEqual(modern.output, legacy.output)


if __name__ == "__main__":
    unittest.main()
