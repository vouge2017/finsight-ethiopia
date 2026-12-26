"""Synthetic-fixture tests for the EXT-002 table candidate prototype and the
gold-page evaluation workflow.

Parsing and evaluation logic is dependency-free and fully tested here. The
optional pdfplumber end-to-end path is skipped unless pdfplumber is installed;
no real reports are used or claimed anywhere.
"""
from __future__ import annotations

import contextlib
import csv
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from typing import Iterator

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import evaluate_gold_pages as egp  # noqa: E402
import table_extract as te  # noqa: E402


@contextlib.contextmanager
def _tmpdir() -> Iterator[Path]:
    with tempfile.TemporaryDirectory() as name:
        yield Path(name)


class TestAmountParsing(unittest.TestCase):
    def test_plain_amount(self) -> None:
        raw, value, warnings = te.parse_amount_token("1,234.56")
        self.assertEqual((raw, value, warnings), ("1,234.56", 1234.56, []))

    def test_parentheses_negative(self) -> None:
        raw, value, warnings = te.parse_amount_token("(2,500)")
        self.assertEqual(value, -2500.0)
        self.assertIn("parentheses_interpreted_as_negative", warnings)

    def test_dash_is_missing_not_zero(self) -> None:
        for token in ("-", "\u2013", "\u2014", ""):
            raw, value, warnings = te.parse_amount_token(token)
            self.assertIsNone(raw)
            self.assertIsNone(value)
            self.assertIn("dash_or_blank_treated_as_missing", warnings)

    def test_nil_word_is_missing(self) -> None:
        raw, value, warnings = te.parse_amount_token("Nil")
        self.assertIsNone(value)
        self.assertIn("nil_word_treated_as_missing", warnings)

    def test_zero_is_a_genuine_zero(self) -> None:
        raw, value, warnings = te.parse_amount_token("0.00")
        self.assertEqual(value, 0.0)
        self.assertEqual(warnings, [])

    def test_apostrophe_thousands_separator(self) -> None:
        raw, value, warnings = te.parse_amount_token("1'000")
        self.assertEqual(value, 1000.0)
        self.assertEqual(warnings, [])

    def test_trailing_minus_is_negative(self) -> None:
        raw, value, warnings = te.parse_amount_token("12,345-")
        self.assertEqual(value, -12345.0)
        self.assertIn("trailing_minus_interpreted_as_negative", warnings)

    def test_unrecognized_token_keeps_raw(self) -> None:
        raw, value, warnings = te.parse_amount_token("12,34.5.6")
        self.assertIsNone(value)
        self.assertIn("unrecognized_numeric_token", warnings)
        self.assertEqual(raw, "12,34.5.6")


class TestSelectedPages(unittest.TestCase):
    def test_nearest_table_heading_is_captured_before_unit_line(self) -> None:
        class Page:
            def extract_text_lines(self):
                return [{'text':'Annual Report','top':10},{'text':'Statement of Financial Position','top':20},{'text':"In ETB'000",'top':30},{'text':'Following section','top':60}]
        class Table: bbox=(0,40,500,300)
        self.assertEqual(te._nearest_table_title(Page(),Table(),'fallback'),'Statement of Financial Position')

    def test_wegagen_page_79_structure_keeps_header_separate_from_value(self) -> None:
        # Structural regression only: founder's exact header/current/prior values were pending.
        table=[["Statement of Financial Position"],["Particulars","2016/17",None],["Total assets","<current-year-value>","<prior-year-value>"]]
        header_index,headers=te.identify_header_row(table)
        self.assertEqual(header_index,1);self.assertEqual(headers[1],'2016/17')
        class Page:
            def extract_text(self): return "Statement of Financial Position\\nIn ETB'000"
            def extract_tables(self): return [table]
        class Pdf:
            pages=[object() for _ in range(78)]+[Page()]
            def __enter__(self): return self
            def __exit__(self,*args): return False
        class FakePdfplumber:
            @staticmethod
            def open(_path): return Pdf()
        with _tmpdir() as root:
            path=root/'Wegagen-Bank-2016-17.pdf';path.write_bytes(b'fixture bytes')
            with patch.object(te,'pdfplumber',FakePdfplumber):
                result=te.extract_financial_candidates(path,document_id='a'*64,page_numbers=[79])
        asset=next(c for c in result['candidates'] if c['row_label_verbatim']=='Total assets')
        self.assertEqual(asset['source_pdf_page'],79)
        self.assertEqual(asset['column_heading_verbatim'],'2016/17')
        self.assertEqual(asset['raw_value_token'],'<current-year-value>')
        self.assertEqual(asset['unit_multiplier'],1000.0)
        self.assertIn('Statement of Financial Position',asset['table_title_candidate'])

    def test_input_and_legacy_pdf_flags_share_destination_and_output_is_consistent(self) -> None:
        modern = te.build_parser().parse_args(["--input", "source.pdf", "--output", "new-output"])
        legacy = te.build_parser().parse_args(["--pdf", "source.pdf", "--output", "new-output"])
        self.assertEqual(modern.pdf, legacy.pdf)
        self.assertEqual(modern.output, legacy.output)

    def test_parse_page_list_and_ranges(self) -> None:
        self.assertEqual(te.parse_page_selection("2,5-7,2"), [2, 5, 6, 7])
        self.assertIsNone(te.parse_page_selection(None))
        for invalid in ("0", "4-2", "x", "1,,2"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                te.parse_page_selection(invalid)

    def test_extractor_only_visits_selected_pages_and_keeps_original_page_numbers(self) -> None:
        class Page:
            def __init__(self, number: int):
                self.number = number
            def extract_text(self):
                return f"Page {self.number}"
            def extract_tables(self):
                return []
        class Pdf:
            pages = [Page(1), Page(2), Page(3), Page(4)]
            def __enter__(self): return self
            def __exit__(self, *args): return False
        class FakePdfplumber:
            @staticmethod
            def open(_path): return Pdf()
        with patch.object(te, "pdfplumber", FakePdfplumber):
            result = te.extract_financial_candidates(Path("fixture.pdf"), page_numbers=[2, 4])
        self.assertEqual(result["pages_scanned"], 2)
        self.assertEqual(result["source_pdf_pages_scanned"], [2, 4])
        self.assertEqual(result["selected_page_numbers"], [2, 4])

    def test_batch_uses_only_pages_listed_as_likely_statements(self) -> None:
        with _tmpdir() as base:
            source = base / "source"
            source.mkdir()
            (source / "report.pdf").write_bytes(b"fixture")
            (source / "copy.pdf").write_bytes(b"fixture")
            (source / "other.pdf").write_bytes(b"fixture")
            quality = base / "text_quality_by_document.csv"
            with quality.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=["document_id", "relative_path", "likely_balance_sheet_pages", "likely_income_statement_pages"])
                writer.writeheader()
                writer.writerow({"document_id": "doc-1", "relative_path": "report.pdf", "likely_balance_sheet_pages": "[2, 4]", "likely_income_statement_pages": "[4, 6]"})
                writer.writerow({"document_id": "doc-1", "relative_path": "copy.pdf", "likely_balance_sheet_pages": "[2]", "likely_income_statement_pages": "[]"})
                writer.writerow({"document_id": "doc-2", "relative_path": "other.pdf", "likely_balance_sheet_pages": "[]", "likely_income_statement_pages": "[]"})
            seen = []
            def fake_extract(path, document_id, max_pages=None, page_numbers=None):
                seen.append((path.name, document_id, page_numbers))
                return {"source_document_id": document_id, "candidates": [], "candidate_count": 0,
                        "pages_scanned": len(page_numbers), "source_pdf_pages_scanned": page_numbers}
            with patch.object(te, "pdfplumber", object()), patch.object(te, "extract_financial_candidates", side_effect=fake_extract):
                result = te.extract_selected_report_pages(source, base / "out", quality)
            self.assertEqual(seen, [("report.pdf", "doc-1", [2, 4, 6]), ("copy.pdf", "doc-1", [2])])
            self.assertEqual(result["documents_processed"], 2)
            self.assertEqual(result["documents_without_statement_page_candidates"], 1)
            self.assertEqual(len(list((base / "out").glob("table_candidates_*.json"))), 2)

    def test_json_quality_report_includes_cash_flow_and_resume_skips_existing(self) -> None:
        with _tmpdir() as base:
            source=base/'src'; source.mkdir(); (source/'annual.pdf').write_bytes(b'fake')
            quality=base/'quality.json'
            quality.write_text(__import__('json').dumps({'documents':[{'document_id':'doc','relative_path':'annual.pdf','likely_balance_sheet_pages':[1], 'likely_income_statement_pages':[2], 'likely_cash_flow_pages':[3]}]}))
            out=base/'out'; seen=[]
            def fake(path, document_id, max_pages=None, page_numbers=None):
                seen.append(page_numbers); return {'source_document_id':document_id,'candidates':[], 'candidate_count':0,'pages_scanned':len(page_numbers),'source_pdf_pages_scanned':page_numbers}
            with patch.object(te,'pdfplumber',object()), patch.object(te,'extract_financial_candidates',side_effect=fake):
                te.extract_selected_report_pages(source,out,quality)
                again=te.extract_selected_report_pages(source,out,quality,resume=True)
            self.assertEqual(seen,[[1,2,3]])
            self.assertEqual(again['results'][0]['status'],'skipped_existing')

    def test_selected_page_outside_pdf_fails_clearly(self) -> None:
        class Pdf:
            pages = [object(), object()]
            def __enter__(self): return self
            def __exit__(self, *args): return False
        class FakePdfplumber:
            @staticmethod
            def open(_path): return Pdf()
        with patch.object(te, "pdfplumber", FakePdfplumber):
            with self.assertRaisesRegex(ValueError, "outside PDF page range"):
                te.extract_financial_candidates(Path("fixture.pdf"), page_numbers=[3])


class TestUnitAndNotes(unittest.TestCase):
    def test_unit_detection(self) -> None:
        self.assertEqual(te.detect_unit_multiplier("Statement of financial position ... ETB '000"), 1000.0)
        self.assertEqual(te.detect_unit_multiplier("in ETB Millions"), 1_000_000.0)
        self.assertIsNone(te.detect_unit_multiplier("Amounts in ETB"))
        self.assertEqual(te.detect_unit_multiplier("In ETB'000"), 1000.0)
        self.assertEqual(te.detect_unit_multiplier("In Birr'000"), 1000.0)
        self.assertEqual(te.detect_unit_multiplier("ETB millions"), 1_000_000.0)
        self.assertIsNone(te.detect_unit_multiplier("no unit statement here"))

    def test_currency_detection(self) -> None:
        self.assertEqual(te.detect_currency("ETB"), "ETB")
        self.assertEqual(te.detect_currency("expressed in Birr"), "ETB")
        self.assertIsNone(te.detect_currency("USD only"))

    def test_note_references(self) -> None:
        note, warnings = te.parse_note_reference("4 Cash and balances with banks")
        self.assertEqual(note, 4)
        self.assertIn("leading_number_assumed_note_reference", warnings)
        note, warnings = te.parse_note_reference("Cash at bank (note 7)")
        self.assertEqual(note, 7)
        self.assertEqual(warnings, [])
        note, warnings = te.parse_note_reference("Total assets")
        self.assertIsNone(note)
        self.assertEqual(warnings, [])


class TestGoldPageEvaluation(unittest.TestCase):
    def _gold_rows(self, rows: list[dict[str, str]]) -> list[dict[str, str]]:
        return [dict(row) for row in rows]

    def test_evaluation_metrics(self) -> None:
        gold = self._gold_rows([
            {"pdf_page_index": "3", "row_label_verbatim": "Total assets",
             "column_period_verbatim": "2023", "raw_value_token": "1,000",
             "unit_verbatim": "ETB '000", "expected_normalized_value": "1000000"},
            {"pdf_page_index": "3", "row_label_verbatim": "Total deposits",
             "column_period_verbatim": "2022", "raw_value_token": "(500)",
             "unit_verbatim": "ETB '000", "expected_normalized_value": "-500000"},
        ])
        candidates = [
            # exact match: label, period, value and unit all correct
            {"source_pdf_page": 3, "row_label_verbatim": "Total assets",
             "column_heading_verbatim": "2023", "normalized_value": 1_000_000.0,
             "unit_multiplier": 1000.0},
            # matched row but wrong numeric transcription
            {"source_pdf_page": 3, "row_label_verbatim": "Total deposits",
             "column_heading_verbatim": "2022", "normalized_value": 500.0,
             "unit_multiplier": 1000.0},
            # false extraction: not present in gold
            {"source_pdf_page": 4, "row_label_verbatim": "Mystery line",
             "column_heading_verbatim": "2023", "normalized_value": 1.0,
             "unit_multiplier": 1.0},
        ]
        result = egp.evaluate(gold, candidates)
        self.assertEqual(result["gold_cells"], 2)
        self.assertEqual(result["row_identification_matches"], 2)
        self.assertEqual(result["numeric_transcription_matches"], 1)
        self.assertEqual(result["unit_recognition_matches"], 2)
        self.assertEqual(result["missing_values_in_extraction"], 0)
        self.assertEqual(result["false_extractions_not_in_gold"], 1)
        self.assertEqual(result["table_detection_pages_hit"], 1)
        self.assertEqual(result["human_correction_effort_proxy"], 2)  # 1 numeric fix + 1 false extraction

    def test_empty_gold_produces_zeroed_metrics(self) -> None:
        result = egp.evaluate([], [{"source_pdf_page": 1, "row_label_verbatim": "X",
                                    "column_heading_verbatim": "2023", "normalized_value": 1.0}])
        self.assertEqual(result["gold_cells"], 0)
        self.assertEqual(result["row_identification_rate"], egp.NOT_AVAILABLE)
        self.assertEqual(result["false_extractions_not_in_gold"], 1)


class TestPdfplumberGate(unittest.TestCase):
    def test_clean_error_when_pdfplumber_missing(self) -> None:
        if te.pdfplumber is not None:
            self.skipTest("pdfplumber installed; missing-dependency path not applicable")
        with self.assertRaisesRegex(RuntimeError, "requirements-table"):
            te.extract_financial_candidates(Path("does_not_matter.pdf"))


if __name__ == "__main__":
    unittest.main()
