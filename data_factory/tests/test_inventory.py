import csv
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from pypdf import PdfWriter

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import inventory


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.source = self.base / "source reports"
        self.source.mkdir()
        self.output = self.base / "inventory output"
        self.aliases = self.base / "aliases.json"
        self.aliases.write_text(json.dumps({"Commercial Bank of Ethiopia": ["CBE"], "Cooperative Bank of Oromia": ["CBO"]}), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def make_pdf(self, path, encrypted=False):
        path.parent.mkdir(parents=True, exist_ok=True)
        writer = PdfWriter()
        writer.add_blank_page(width=612, height=792)
        if encrypted:
            writer.encrypt("fixture-password")
        with path.open("wb") as stream:
            writer.write(stream)

    def test_candidate_parsing_is_conservative(self):
        self.assertEqual(inventory.candidate_institutions("CBE Annual Report 2023-24.pdf", {"Commercial Bank of Ethiopia": ["CBE"]}), ["Commercial Bank of Ethiopia"])
        self.assertEqual(inventory.candidate_years("CBE Annual Report 2023-24.pdf"), ["2023/24"])
        self.assertEqual(inventory.candidate_years("Annual Report final.pdf"), [])

    def test_valid_pdf_metadata_and_ocr_estimate(self):
        path = self.source / "CBE Annual Report 2023-24.pdf"
        self.make_pdf(path)
        result = inventory.inspect_pdf(path)
        self.assertEqual(result["pdf_status"], "valid")
        self.assertEqual(result["page_count"], 1)
        self.assertEqual(result["ocr_assessment"], "likely_ocr_required_all_pages")
        self.assertEqual(result["pages_likely_ocr"], [1])

    def test_corrupt_pdf_is_reported_without_stopping(self):
        (self.source / "CBO Annual Report 2022-23.pdf").write_bytes(b"%PDF-1.4 broken")
        result = inventory.inspect_pdf(self.source / "CBO Annual Report 2022-23.pdf")
        self.assertIn(result["pdf_status"], {"parse_error", "valid"})
        # Some parsers tolerate truncated PDFs; either way, the result is explicit.
        self.assertIsNotNone(result["page_count"] if result["pdf_status"] == "valid" else result["error"])

    def test_non_pdf_and_duplicate_files_are_inventoried(self):
        pdf = self.source / "nested" / "CBE 2023-24 report.pdf"
        self.make_pdf(pdf)
        duplicate = self.source / "copy.pdf"
        shutil.copyfile(pdf, duplicate)
        (self.source / "notes.txt").write_text("not a PDF", encoding="utf-8")
        summary = inventory.build_outputs(self.source, self.output, self.aliases)
        self.assertEqual(summary["pdf_files"], 2)
        self.assertEqual(summary["exact_duplicate_files"], 2)
        with (self.output / "document_registry.csv").open(newline="", encoding="utf-8-sig") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 3)
        pdf_row = next(r for r in rows if r["pdf_status"] == "valid")
        self.assertGreater(int(pdf_row["file_size_bytes"]), 0)
        self.assertEqual(len(pdf_row["sha256"]), 64)
        self.assertEqual(pdf_row["document_id"], "sha256:" + pdf_row["sha256"])
        self.assertEqual(sum(r["pdf_status"] == "not_pdf" for r in rows), 1)
        self.assertTrue((self.output / "exact_duplicates.csv").exists())
        self.assertTrue((self.output / "coverage_matrix.csv").exists())
        with (self.output / "coverage_matrix.csv").open(newline="", encoding="utf-8-sig") as stream:
            coverage = list(csv.DictReader(stream))
        self.assertTrue(any(r["institution_candidate"] == "Commercial Bank of Ethiopia" and r["fiscal_year_candidate"] == "2023/24" for r in coverage))
        self.assertTrue((self.output / "inventory_errors.csv").exists())
        self.assertEqual(pdf.read_bytes(), duplicate.read_bytes(), "input files are not modified")

    def test_zero_byte_and_html_error_page_are_invalid_pdfs(self):
        empty = self.source / "empty.pdf"
        empty.write_bytes(b"")
        html = self.source / "server_error.pdf"
        html.write_text("<html><body>502 Bad Gateway</body></html>", encoding="utf-8")
        self.assertEqual(inventory.inspect_pdf(empty)["pdf_status"], "invalid_header")
        html_result = inventory.inspect_pdf(html)
        self.assertEqual(html_result["pdf_status"], "invalid_header")
        self.assertFalse(html_result["pdf_header_valid"])

    def test_unicode_filename_is_retained_and_candidate_is_not_verified(self):
        path = self.source / "CBE_Annual_Report_2023-24_äö.pdf"
        self.make_pdf(path)
        row = inventory.inspect_file(path, self.source, inventory.load_aliases(self.aliases), {})
        self.assertEqual(row["original_filename"], path.name)
        self.assertEqual(row["institution_match_status"], "single_filename_candidate")
        self.assertEqual(row["fiscal_year_candidates"], ["2023/24"])

    def test_encrypted_pdf_is_flagged(self):
        path = self.source / "protected.pdf"
        self.make_pdf(path, encrypted=True)
        result = inventory.inspect_pdf(path)
        self.assertEqual(result["pdf_status"], "encrypted")
        self.assertTrue(result["encrypted"])

    def test_manifest_requires_explicit_filename_and_matches_exact_basename(self):
        manifest = self.base / "manifest.csv"
        manifest.write_text("original_filename,institution,fiscal_year,source_url,source_status\nCBE Annual Report 2023-24.pdf,CBE,2023/24,https://example.invalid/report.pdf,user_provided\n", encoding="utf-8")
        self.make_pdf(self.source / "CBE Annual Report 2023-24.pdf")
        result = inventory.build_outputs(self.source, self.output, self.aliases, manifest)
        rows = json.loads((self.output / "document_registry.json").read_text(encoding="utf-8"))
        self.assertTrue(rows[0]["manifest_match"])
        self.assertEqual(rows[0]["source_url"], "https://example.invalid/report.pdf")
        self.assertEqual(rows[0]["source_status"], "user_provided")
        self.assertEqual(result["inventory_issue_count"], 0)

    def test_output_inside_source_is_rejected(self):
        with self.assertRaises(ValueError):
            inventory.build_outputs(self.source, self.source / "out", self.aliases)

    def test_rerun_is_idempotent_for_registry_rows(self):
        self.make_pdf(self.source / "CBE 2023-24.pdf")
        inventory.build_outputs(self.source, self.output, self.aliases)
        first = json.loads((self.output / "document_registry.json").read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):
            inventory.build_outputs(self.source, self.output, self.aliases)
        inventory.build_outputs(self.source, self.output, self.aliases, overwrite=True)
        second = json.loads((self.output / "document_registry.json").read_text(encoding="utf-8"))
        self.assertEqual([(r["document_id"], r["relative_path"]) for r in first], [(r["document_id"], r["relative_path"]) for r in second])


if __name__ == "__main__":
    unittest.main()
