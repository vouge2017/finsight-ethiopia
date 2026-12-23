#!/usr/bin/env python3
"""Summarize DF-02 extraction quality and statement-page candidates.

Reads existing extraction JSON files; it does not re-open PDFs, OCR, extract
financial values, or modify the source extraction output. All flags are
heuristic triage only, not proof that a page is complete or a statement.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any

BALANCE_SHEET_TERMS = re.compile(
    r"statement of financial position|balance sheet|total assets|total liabilities", re.I
)
INCOME_TERMS = re.compile(
    r"statement of profit or loss|statement of comprehensive income|income statement|profit for the year", re.I
)
CASH_FLOW_TERMS = re.compile(r"statement of cash flows|cash flow statement|cash flows from operating activities", re.I)


def _page_text(page: dict[str, Any]) -> str:
    return str(page.get("text") or "")


def summarize_document(payload: dict[str, Any], good_chars: int = 100) -> dict[str, Any]:
    pages = payload.get("pages") or []
    good: list[int] = []
    little: list[int] = []
    no_text: list[int] = []
    balance: list[int] = []
    income: list[int] = []
    cash_flow: list[int] = []
    for position, page in enumerate(pages, start=1):
        page_no = int(page.get("pdf_page") or position)
        text = _page_text(page)
        count = int(page.get("character_count") or len(text.strip()))
        if count == 0:
            no_text.append(page_no)
        elif count < good_chars:
            little.append(page_no)
        else:
            good.append(page_no)
        sections = set(page.get("section_candidates") or [])
        if "statement_of_financial_position" in sections or BALANCE_SHEET_TERMS.search(text):
            balance.append(page_no)
        if "statement_of_profit_or_loss" in sections or INCOME_TERMS.search(text):
            income.append(page_no)
        if "statement_of_cash_flows" in sections or CASH_FLOW_TERMS.search(text):
            cash_flow.append(page_no)
    return {
        "document_id": payload.get("document_id", ""),
        "relative_path": payload.get("relative_path", ""),
        "original_filename": payload.get("original_filename", ""),
        "extraction_status": payload.get("status", "unknown"),
        "pdf_pages": payload.get("page_count", len(pages)),
        "good_text_pages": good,
        "little_text_pages": little,
        "no_text_pages": no_text,
        "good_text_page_count": len(good),
        "little_text_page_count": len(little),
        "no_text_page_count": len(no_text),
        "likely_balance_sheet_pages": sorted(set(balance)),
        "likely_income_statement_pages": sorted(set(income)),
        "likely_cash_flow_pages": sorted(set(cash_flow)),
        "ocr_review_candidate_pages": no_text,
        "classification_note": "Keyword/character-count triage only; human page classification required.",
    }


def load_reports(input_dir: Path, good_chars: int = 100) -> list[dict[str, Any]]:
    docs_dir = input_dir / "documents" if (input_dir / "documents").is_dir() else input_dir
    records: list[dict[str, Any]] = []
    for file_path in sorted(docs_dir.glob("*.json"), key=lambda p: p.name.casefold()):
        if file_path.name in {"extraction_summary.json"}:
            continue
        try:
            payload = json.loads(file_path.read_text(encoding="utf-8"))
            if isinstance(payload, dict) and isinstance(payload.get("pages"), list):
                records.append(summarize_document(payload, good_chars))
        except (OSError, json.JSONDecodeError) as exc:
            records.append({
                "document_id": "", "relative_path": file_path.name,
                "original_filename": file_path.name, "extraction_status": "report_read_error",
                "pdf_pages": 0, "good_text_pages": [], "little_text_pages": [],
                "no_text_pages": [], "good_text_page_count": 0, "little_text_page_count": 0,
                "no_text_page_count": 0, "likely_balance_sheet_pages": [],
                "likely_income_statement_pages": [], "likely_cash_flow_pages": [], "ocr_review_candidate_pages": [],
                "classification_note": f"Could not read extraction record: {type(exc).__name__}",
            })
    return records


def format_copy_summary(records: list[dict[str, Any]]) -> str:
    documents = len(records)
    totals = {
        key: sum(int(row.get(f"{key}_text_page_count", 0)) for row in records)
        for key in ("good", "little", "no")
    }
    bs_docs = sum(bool(row["likely_balance_sheet_pages"]) for row in records)
    is_docs = sum(bool(row["likely_income_statement_pages"]) for row in records)
    bs_pages = sum(len(row["likely_balance_sheet_pages"]) for row in records)
    is_pages = sum(len(row["likely_income_statement_pages"]) for row in records)
    ocr_docs = sum(bool(row["ocr_review_candidate_pages"]) for row in records)
    return (
        f"DF-02 text-quality triage: {documents} extraction record(s); "
        f"{totals['good']} good-text page(s), {totals['little']} little-text page(s), "
        f"{totals['no']} no-text page(s). Possible balance-sheet pages: {bs_pages} "
        f"across {bs_docs} document(s); possible income-statement pages: {is_pages} "
        f"across {is_docs} document(s); {ocr_docs} document(s) have no-text OCR-review candidates. "
        "All classifications are heuristic and need human review; no OCR or financial-value extraction was performed."
    )


def write_reports(records: list[dict[str, Any]], output_dir: Path, overwrite: bool = False) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "text_quality_by_document.csv"
    json_path = output_dir / "text_quality_report.json"
    if not overwrite and (csv_path.exists() or json_path.exists()):
        raise FileExistsError("Text-quality report already exists; choose a new output folder or pass --overwrite")
    fields = [
        "document_id", "relative_path", "original_filename", "extraction_status", "pdf_pages",
        "good_text_page_count", "good_text_pages", "little_text_page_count", "little_text_pages",
        "no_text_page_count", "no_text_pages", "likely_balance_sheet_pages",
        "likely_income_statement_pages", "likely_cash_flow_pages", "ocr_review_candidate_pages", "classification_note",
    ]
    with csv_path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in records:
            writer.writerow({key: json.dumps(row.get(key), ensure_ascii=False) if isinstance(row.get(key), list) else row.get(key, "") for key in fields})
    payload = {
        "report": "DF-02 text quality triage",
        "heuristic_threshold_good_text_characters": 100,
        "document_count": len(records),
        "copy_summary": format_copy_summary(records),
        "important_note": "Page-quality and statement labels are heuristic triage only; native text presence does not certify completeness or accuracy. OCR was not run. These reports do not change candidate or canonical data.",
        "documents": records,
    }
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return csv_path, json_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Report per-document DF-02 text quality and statement-page candidates.")
    parser.add_argument("--input", "--extraction", dest="input", type=Path, required=True,
                        help="DF-02 output folder or its documents subfolder; --extraction remains an alias")
    parser.add_argument("--output", type=Path, required=True, help="Separate folder for CSV/JSON quality reports")
    parser.add_argument("--good-chars", type=int, default=100,
                        help="Minimum extracted characters for a page to count as good text (default: 100)")
    parser.add_argument("--overwrite", action="store_true", help="Replace existing report files in the output folder")
    args = parser.parse_args(argv)
    try:
        source = args.input.expanduser().resolve()
        output = args.output.expanduser().resolve()
        if not source.is_dir():
            raise ValueError(f"Extraction input folder not found: {source}")
        docs = source / "documents" if (source / "documents").is_dir() else source
        if output == source or source in output.parents or output == docs or docs in output.parents:
            raise ValueError("Choose a quality-report output folder separate from the DF-02 input")
        records = load_reports(source, max(1, args.good_chars))
        if not records:
            raise ValueError(f"No DF-02 per-document JSON records found in {docs}")
        csv_path, json_path = write_reports(records, output, args.overwrite)
        print(format_copy_summary(records))
        print(f"Per-document CSV: {csv_path}")
        print(f"Detailed JSON: {json_path}")
        return 0
    except Exception as exc:
        print(f"[ERROR] Text-quality report failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
