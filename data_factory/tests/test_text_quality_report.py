from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import text_quality_report as tqr


class TextQualityReportTests(unittest.TestCase):
    def test_per_document_page_buckets_and_statement_candidates(self):
        payload = {
            "document_id": "sha256:fixture", "relative_path": "bank/report.pdf",
            "original_filename": "report.pdf", "status": "extracted", "page_count": 4,
            "pages": [
                {"pdf_page": 1, "text": "x" * 150, "character_count": 150, "section_candidates": []},
                {"pdf_page": 2, "text": "tiny", "character_count": 4, "section_candidates": []},
                {"pdf_page": 3, "text": "", "character_count": 0, "section_candidates": []},
                {"pdf_page": 4, "text": "Statement of financial position\nTotal assets", "character_count": 43,
                 "section_candidates": ["statement_of_financial_position"]},
                {"pdf_page": 5, "text": "Statement of profit or loss", "character_count": 28,
                 "section_candidates": ["statement_of_profit_or_loss"]},
            ],
        }
        row = tqr.summarize_document(payload)
        self.assertEqual(row["good_text_pages"], [1])
        self.assertEqual(row["little_text_pages"], [2, 4, 5])
        self.assertEqual(row["no_text_pages"], [3])
        self.assertEqual(row["likely_balance_sheet_pages"], [4])
        self.assertEqual(row["likely_income_statement_pages"], [5])
        self.assertEqual(row["ocr_review_candidate_pages"], [3])

    def test_reads_extraction_json_writes_reports_and_copy_summary(self):
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            docs = base / "extract" / "documents"
            docs.mkdir(parents=True)
            (docs / "doc.json").write_text(json.dumps({
                "document_id": "doc-1", "relative_path": "a.pdf", "original_filename": "a.pdf",
                "status": "extracted", "page_count": 1,
                "pages": [{"pdf_page": 1, "text": "Statement of financial position " + "A" * 100,
                           "character_count": 133, "section_candidates": ["statement_of_financial_position"]}],
            }), encoding="utf-8")
            rows = tqr.load_reports(base / "extract")
            self.assertEqual(len(rows), 1)
            output = base / "quality"
            csv_path, json_path = tqr.write_reports(rows, output)
            self.assertTrue(csv_path.is_file())
            report = json.loads(json_path.read_text(encoding="utf-8"))
            self.assertEqual(report["documents"][0]["likely_balance_sheet_pages"], [1])
            self.assertIn("heuristic", report["copy_summary"])
            with self.assertRaises(FileExistsError):
                tqr.write_reports(rows, output)


if __name__ == "__main__":
    unittest.main()
