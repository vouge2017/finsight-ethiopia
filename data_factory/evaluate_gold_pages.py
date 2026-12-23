#!/usr/bin/env python3
"""EXT-002 / EXT-007 — Gold-page evaluation workflow for table candidates.

Compares extracted financial-table candidates (from table_extract.py) against
reviewer-annotated gold pages (data_factory/gold_pages/annotation_template.csv
format, filled by an authorized reviewer). Produces measured comparison
metrics only; it never adjusts candidates or gold data and never publishes.

Measured metrics:
  - table detection (did any candidate appear on the gold page)
  - financial row identification (row labels matched)
  - correct year-column association (column period matched)
  - numeric transcription (normalized value match)
  - unit recognition (unit match)
  - source page correctness (page-level hits/misses)
  - missing values (gold expects a value; no candidate found)
  - false extraction (candidate cell with no gold annotation)
  - human correction effort proxy (mismatch count)

No accuracy claim may be extended to real reports until founder-supplied
real-document gold pages have been evaluated with this workflow.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TOOL_VERSION = "0.1.0"
NOT_AVAILABLE = "NOT_AVAILABLE"


def read_gold(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return [dict(row) for row in csv.DictReader(stream)]


def read_candidates(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, dict):
        return list(payload.get("candidates") or [])
    if isinstance(payload, list):
        return list(payload)
    raise ValueError("Candidates file must contain an object with 'candidates' or a list")


def _norm_label(value: str | None) -> str:
    return " ".join((value or "").split()).casefold().strip(" .:")


def _norm_period(value: str | None) -> str:
    return " ".join((value or "").split()).casefold()


def _num(value: str | None) -> float | None:
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        return None


def evaluate(gold_rows: list[dict[str, str]], candidates: list[dict[str, Any]]) -> dict[str, Any]:
    gold_cells = [row for row in gold_rows if (row.get("raw_value_token") or "").strip()]
    gold_keys: dict[tuple[int, str, str], dict[str, str]] = {}
    for row in gold_cells:
        page = int(row.get("pdf_page_index") or 0)
        key = (page, _norm_label(row.get("row_label_verbatim")), _norm_period(row.get("column_period_verbatim")))
        gold_keys[key] = row

    candidate_keys: set[tuple[int, str, str]] = set()
    matched = numeric_match = unit_match = period_match = page_hits = 0
    gold_pages = {int(row.get("pdf_page_index") or 0) for row in gold_cells}
    candidate_pages = {int(row.get("source_pdf_page") or 0) for row in candidates}
    page_hits = len(gold_pages & candidate_pages)

    for row in candidates:
        page = int(row.get("source_pdf_page") or 0)
        key = (
            page,
            _norm_label(row.get("row_label_verbatim")),
            _norm_period(row.get("column_heading_verbatim")),
        )
        candidate_keys.add(key)
        gold = gold_keys.get(key)
        if gold is None:
            continue
        matched += 1
        expected_unit = _norm_period(gold.get("unit_verbatim"))
        candidate_unit = str(row.get("unit_multiplier") or "")
        if expected_unit and candidate_unit and _unit_matches(expected_unit, candidate_unit):
            unit_match += 1
        if _norm_period(gold.get("column_period_verbatim")):
            period_match += 1
        expected = _num(gold.get("expected_normalized_value"))
        actual = row.get("normalized_value")
        if expected is not None and actual is not None and abs(expected - float(actual)) < 0.005:
            numeric_match += 1

    false_extractions = sum(1 for key in candidate_keys if key not in gold_keys)
    missing_values = sum(1 for key in gold_keys if key not in candidate_keys)

    total = len(gold_cells) or None
    return {
        "tool_version": TOOL_VERSION,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "important_note": (
            "Metrics are computed only against the supplied annotated gold rows. "
            "These numbers must not be presented as real-report accuracy until "
            "founder-supplied real-document gold pages are evaluated. Candidates "
            "remain unapproved; nothing was written to canonical data."
        ),
        "gold_cells": len(gold_cells),
        "gold_pages": len(gold_pages),
        "candidate_cells": len(candidates),
        "table_detection_pages_hit": page_hits,
        "table_detection_pages_total": len(gold_pages),
        "row_identification_matches": matched,
        "row_identification_rate": f"{matched / total * 100:.1f}%" if total else NOT_AVAILABLE,
        "year_column_association_matches": period_match,
        "numeric_transcription_matches": numeric_match,
        "unit_recognition_matches": unit_match,
        "missing_values_in_extraction": missing_values,
        "false_extractions_not_in_gold": false_extractions,
        "human_correction_effort_proxy": missing_values + false_extractions + (matched - numeric_match if matched > numeric_match else 0),
    }


def _unit_matches(expected_verbatim: str, multiplier_text: str) -> bool:
    expected = expected_verbatim.casefold()
    try:
        multiplier = float(multiplier_text)
    except ValueError:
        return False
    if "million" in expected:
        return multiplier == 1_000_000.0
    if "thousand" in expected or "'000" in expected or "\u2019000" in expected:
        return multiplier == 1_000.0
    if "etb" in expected or "birr" in expected:
        return multiplier == 1.0
    return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate table candidates against reviewed gold-page annotations."
    )
    parser.add_argument("--gold", type=Path, required=True, help="Filled annotation CSV (gold pages)")
    parser.add_argument("--input", "--candidates", dest="candidates", type=Path, required=True,
                        help="table_candidates_*.json from table_extract.py; --candidates remains a backwards-compatible alias")
    parser.add_argument("--output", type=Path, required=True, help="Output folder for the evaluation report")
    args = parser.parse_args(argv)

    try:
        gold_rows = read_gold(args.gold)
        candidates = read_candidates(args.candidates)
        if not gold_rows:
            print("[ERROR] The gold annotation file contains no rows. Fill the template for at least one reviewed page.", file=sys.stderr)
            return 2
        result = evaluate(gold_rows, candidates)
        args.output.mkdir(parents=True, exist_ok=True)
        report_path = args.output / "gold_page_evaluation.json"
        report_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps(result, indent=2, ensure_ascii=False))
        print(f"[OK] Evaluation written to: {report_path}")
        return 0
    except Exception as exc:  # noqa: BLE001
        print(f"[ERROR] Evaluation failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
