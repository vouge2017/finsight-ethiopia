#!/usr/bin/env python3
"""EXT-002 — Financial table extraction candidate prototype (lightweight).

Produces structured financial-table CANDIDATES from born-digital PDFs using
pdfplumber. Candidates are never promoted to the canonical dataset and never
treated as approved data; human review is required (see AGENTS.md).

Dependency and license note (documented in docs/architecture/
PDF_TABLE_EXTRACTION_EVALUATION.md):
  - pdfplumber is MIT-licensed (per PyPI classifier and the GitHub license API
    for jsvine/pdfplumber and pdfminer/pdfminer.six at assessment time).
  - It is deliberately NOT in data_factory/requirements.txt. Install the
    optional extra with:  pip install -r data_factory/requirements-table.txt
  - Dependency pinning and full transitive-license review happen before any
    production adoption. No accuracy claims are made for real reports.

Scope of this prototype:
  - Statement of financial position / profit-or-loss style table pages.
  - Current and comparative columns preserved via their printed headings.
  - Currency units: ETB, ETB thousands, ETB millions (header detection).
  - Parentheses and trailing minus interpreted as negative amounts.
  - Genuine zeros preserved; dashes and blanks treated as missing, not zero.
  - Note references captured when explicitly printed.
  - Row labels, column headings, raw tokens and page evidence preserved.

What this prototype does NOT do (yet):
  - Scanned-page OCR, footnote binding, statement-boundary detection,
    institution/year identification, or any canonical dataset write.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import pdfplumber  # type: ignore[import-not-found]
except ImportError:  # Optional dependency; see requirements-table.txt
    pdfplumber = None  # type: ignore[assignment]

TOOL_VERSION = "0.1.0"
SCHEMA_VERSION = "1.0"
STATUS = "candidate_not_verified"

UNIT_PATTERNS: tuple[tuple[str, float], ...] = (
    ("millions", 1_000_000.0), ("million", 1_000_000.0), (" mn", 1_000_000.0),
    ("thousands", 1_000.0), ("thousand", 1_000.0), ("'000", 1_000.0),
    ("\u2019000", 1_000.0), ("’000", 1_000.0),
)
CURRENCY_TOKENS = ("etb", "birr")


def detect_currency(text: str) -> str | None:
    lowered = text.casefold()
    for token in CURRENCY_TOKENS:
        if token in lowered:
            return "ETB" if token in ("etb", "birr") else token.upper()
    return None


def detect_unit_multiplier(text: str) -> float | None:
    """Return the multiplicative factor implied by a printed unit statement.

    Returns None when no unit statement is present (caller records a warning).
    """
    lowered = f" {text.casefold()} "
    for pattern, factor in UNIT_PATTERNS:
        if pattern in lowered:
            return factor
    if "etb" in lowered or "birr" in lowered:
        return 1.0
    return None


def parse_amount_token(token: str) -> tuple[str | None, float | None, list[str]]:
    """Parse one printed numeric cell.

    Returns (raw_token, normalized_value, warnings). Missing values return
    (None, None, [...]) and are never recorded as zero.
    """
    raw = (token or "").strip()
    if raw in ("", "-", "\u2013", "\u2014", "\u2012", "\u2011"):
        return None, None, ["dash_or_blank_treated_as_missing"]
    if raw.casefold() in ("nil", "nill", "n/a", "na", "none"):
        return None, None, [f"{raw.casefold()}_word_treated_as_missing"]

    warnings: list[str] = []
    negative = raw.startswith("(") and raw.endswith(")")
    core = raw[1:-1] if negative else raw
    if core.endswith("-") and len(core) > 1 and any(ch.isdigit() for ch in core):
        core = core[:-1]
        negative = True
        warnings.append("trailing_minus_interpreted_as_negative")
    core = core.replace(",", "").replace("'", "").replace("\u2019", "").replace(" ", "")
    if not core:
        return None, None, ["dash_or_blank_treated_as_missing"]
    if not _is_plain_number(core):
        return raw, None, ["unrecognized_numeric_token"]
    value = float(core)
    if negative:
        value = -value
        warnings.append("parentheses_interpreted_as_negative")
    return raw, value, warnings


def _is_plain_number(text: str) -> bool:
    if text.count(".") > 1:
        return False
    body = text.replace(".", "", 1)
    return bool(body) and all(ch.isdigit() for ch in body)


def parse_note_reference(label: str) -> tuple[int | None, list[str]]:
    """Extract an explicitly printed note reference from a row label."""
    text = (label or "").strip()
    import re  # noqa: PLC0415 - local import keeps module import dependency-light

    match = re.search(r"(?i)\(?\s*note\s*[:#]?\s*(\d{1,3})\s*\)?", text)
    if match:
        return int(match.group(1)), []
    leading = re.match(r"^(\d{1,3})\s+\S", text)
    if leading:
        return int(leading.group(1)), ["leading_number_assumed_note_reference"]
    return None, []


def _clean_cell(value: str | None) -> str:
    return (value or "").replace("\n", " ").strip()


def extract_financial_candidates(
    pdf_path: Path,
    document_id: str | None = None,
    max_pages: int | None = None,
) -> dict[str, Any]:
    """Extract table candidates from one PDF. Read-only; writes nothing."""
    if pdfplumber is None:
        raise RuntimeError(
            "pdfplumber is not installed. This is an optional EXT-002 dependency: "
            "run 'pip install -r data_factory/requirements-table.txt' (see the "
            "license note in docs/architecture/PDF_TABLE_EXTRACTION_EVALUATION.md)."
        )
    candidates: list[dict[str, Any]] = []
    pages_scanned = 0
    with pdfplumber.open(str(pdf_path)) as pdf:
        pages = pdf.pages if max_pages is None else pdf.pages[:max_pages]
        for page_number, page in enumerate(pages, start=1):
            pages_scanned += 1
            try:
                header_text = page.extract_text() or ""
            except Exception:  # noqa: BLE001 - page-level failure must not stop the run
                header_text = ""
            unit = detect_unit_multiplier(header_text[:400])
            currency = detect_currency(header_text[:400])
            try:
                tables = page.extract_tables() or []
            except Exception:  # noqa: BLE001
                tables = []
            for table_index, table in enumerate(tables, start=1):
                if not table or len(table) < 2:
                    continue
                header_cells = [_clean_cell(cell) for cell in table[0]]
                for row_index, row in enumerate(table[1:], start=1):
                    cells = [_clean_cell(cell) for cell in row]
                    label = cells[0] if cells else ""
                    if not label:
                        continue
                    note, note_warnings = parse_note_reference(label)
                    for column_index, cell in enumerate(cells[1:], start=1):
                        if not cell:
                            continue
                        raw, normalized, warnings = parse_amount_token(cell)
                        heading = header_cells[column_index] if column_index < len(header_cells) else ""
                        row_warnings = list(warnings) + list(note_warnings)
                        if not heading:
                            row_warnings.append("column_heading_unavailable")
                        if unit is None:
                            row_warnings.append("unit_statement_not_detected")
                        candidates.append({
                            "schema_version": SCHEMA_VERSION,
                            "extraction_method": "pdfplumber_table_candidate",
                            "status": STATUS,
                            "source_document_id": document_id or "NOT_ASSIGNED",
                            "source_pdf_page": page_number,
                            "table_index": table_index,
                            "row_index": row_index,
                            "row_label_verbatim": label,
                            "note_reference": note,
                            "column_heading_verbatim": heading or None,
                            "raw_value_token": raw,
                            "currency": currency,
                            "unit_multiplier": unit,
                            "normalized_value": (
                                normalized * unit
                                if normalized is not None and unit is not None
                                else None
                            ),
                            "warnings": row_warnings,
                        })
    return {
        "schema_version": SCHEMA_VERSION,
        "tool_version": TOOL_VERSION,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_document_id": document_id or "NOT_ASSIGNED",
        "source_pdf_name": pdf_path.name,
        "pages_scanned": pages_scanned,
        "candidate_count": len(candidates),
        "candidates": candidates,
        "important_note": (
            "Candidates only. Not approved data. Human review is required before any "
            "value can be promoted toward the canonical dataset. Parentheses/dashes "
            "handling and unit detection are heuristic and must be verified against "
            "reviewed gold pages."
        ),
    }


def write_candidates(payload: dict[str, Any], output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = payload["source_document_id"].replace(":", "_")[:60] or "document"
    json_path = output_dir / f"table_candidates_{stem}.json"
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    csv_path = output_dir / f"table_candidates_{stem}.csv"
    fields = [
        "source_document_id", "source_pdf_page", "table_index", "row_index",
        "row_label_verbatim", "note_reference", "column_heading_verbatim",
        "raw_value_token", "currency", "unit_multiplier", "normalized_value",
        "warnings", "status", "extraction_method", "schema_version",
    ]
    with csv_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in payload["candidates"]:
            cooked = dict(row)
            cooked["warnings"] = "; ".join(row.get("warnings") or [])
            writer.writerow(cooked)
    return json_path, csv_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="EXT-002 prototype: extract financial table candidates (never canonical data)."
    )
    parser.add_argument("--pdf", type=Path, required=True, help="One PDF file to process (read-only)")
    parser.add_argument("--document-id", default=None, help="Stable document ID from DF-01 (recommended)")
    parser.add_argument("--output", type=Path, required=True, help="Output folder for candidate JSON/CSV")
    parser.add_argument("--max-pages", type=int, default=None, help="Optional page limit for trials")
    args = parser.parse_args(argv)
    if pdfplumber is None:
        print(
            "Missing optional dependency: pdfplumber.\n"
            "Install it with: pip install -r data_factory/requirements-table.txt\n"
            "License note: docs/architecture/PDF_TABLE_EXTRACTION_EVALUATION.md",
            file=sys.stderr,
        )
        return 2
    if not args.pdf.is_file():
        print(f"[ERROR] PDF not found: {args.pdf}", file=sys.stderr)
        return 2
    try:
        payload = extract_financial_candidates(args.pdf, args.document_id, args.max_pages)
        json_path, csv_path = write_candidates(payload, args.output)
        print(f"[OK] {payload['candidate_count']} candidate cell(s) from {payload['pages_scanned']} page(s).")
        print(f"[OK] JSON: {json_path}")
        print(f"[OK] CSV:  {csv_path}")
        print(payload["important_note"])
        return 0
    except Exception as exc:  # noqa: BLE001
        print(f"[ERROR] Table extraction failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
