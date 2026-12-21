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


class TestUnitAndNotes(unittest.TestCase):
    def test_unit_detection(self) -> None:
        self.assertEqual(te.detect_unit_multiplier("Statement of financial position ... ETB '000"), 1000.0)
        self.assertEqual(te.detect_unit_multiplier("in ETB Millions"), 1_000_000.0)
        self.assertEqual(te.detect_unit_multiplier("Amounts in ETB"), 1.0)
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
