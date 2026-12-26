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
import hashlib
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
    """Return an explicit printed scale; currency alone is not a scale."""
    import re
    value=str(text or "")
    matches=[]
    scale_patterns=((r"\b(?:ETB|Birr)\s*['’]\s*000\b",1000.0),(r"\b(?:ETB|Birr)\s+(?:in\s+)?thousands?\b",1000.0),(r"\b(?:ETB|Birr)\s+(?:in\s+)?millions?\b|\bETB\s+mn\b",1000000.0),(r"\b(?:ETB|Birr)\s+(?:in\s+)?billions?\b",1000000000.0))
    for pattern,factor in scale_patterns:
        if re.search(pattern,value,re.I): matches.append(factor)
    unique=set(matches)
    return next(iter(unique)) if len(unique)==1 else None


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


def _header_period(value: str) -> bool:
    try:
        from .normalize_tables import normalize_header
    except ImportError:
        from normalize_tables import normalize_header
    return normalize_header(value).get("fiscal_year") is not None


def identify_header_row(table: list[list[Any]]) -> tuple[int, list[str]]:
    """Choose the strongest early row of period headings; fallback is row zero."""
    if not table: return 0, []
    best=(0,-1)
    cues=("particulars","description","line item","item","note","period","year")
    for idx,row in enumerate(table[:6]):
        cells=[_clean_cell(str(c) if c is not None else "") for c in row]
        periods=sum(_header_period(cell) for cell in cells[1:] if cell)
        first=cells[0].casefold() if cells else ""
        cue=any(token in first for token in cues)
        score=periods*10+int(cue)-idx*.01
        if periods and (periods>=2 or cue) and score>best[1]: best=(idx,score)
    header_idx=best[0] if best[1]>=0 else 0
    return header_idx,[_clean_cell(str(c) if c is not None else "") for c in table[header_idx]]


def _nearest_table_title(page: Any, table_obj: Any | None, fallback: str | None) -> str | None:
    try:
        lines=page.extract_text_lines()
    except Exception:
        lines=[]
    top=None
    try: top=float(table_obj.bbox[1]) if table_obj is not None else None
    except (AttributeError,TypeError,ValueError,IndexError): top=None
    candidates=[]
    heading_terms=("statement","financial position","profit or loss","income statement","balance sheet","assets and liabilities","cash flow")
    for line in lines or []:
        text=_clean_cell(line.get("text")); lower=text.casefold()
        line_top=line.get("top")
        if not text or (top is not None and line_top is not None and float(line_top)>=top): continue
        is_heading=any(term in lower for term in heading_terms)
        if detect_unit_multiplier(text) is not None and not is_heading: continue
        if _header_period(text) and not is_heading: continue
        candidates.append((float(line_top or 0),text))
    if candidates:
        # Prefer the nearest meaningful line that resembles a heading; skip page furniture.
        relevant=[item for item in candidates if any(term in item[1].casefold() for term in heading_terms)]
        selected=(relevant or candidates)[-1][1]
        return selected[:200]
    return (fallback or None)[:200] if fallback else None


def parse_page_selection(selection: str | None) -> list[int] | None:
    """Parse a comma/range list of 1-based PDF page numbers, e.g. '3,5-7'."""
    if selection is None or not selection.strip():
        return None
    selected: set[int] = set()
    parts = selection.split(",")
    if any(not part.strip() for part in parts):
        raise ValueError("Page selection contains an empty item")
    for part in parts:
        token = part.strip()
        if "-" in token:
            bits = token.split("-", 1)
            if not all(bit.strip().isdigit() for bit in bits):
                raise ValueError(f"Invalid page range: {token}")
            start, end = (int(bit.strip()) for bit in bits)
            if start < 1 or end < start:
                raise ValueError(f"Invalid 1-based page range: {token}")
            selected.update(range(start, end + 1))
        else:
            if not token.isdigit() or int(token) < 1:
                raise ValueError(f"Invalid 1-based page number: {token}")
            selected.add(int(token))
    if not selected:
        raise ValueError("No page numbers selected")
    return sorted(selected)


def extract_financial_candidates(
    pdf_path: Path,
    document_id: str | None = None,
    max_pages: int | None = None,
    page_numbers: list[int] | None = None,
) -> dict[str, Any]:
    """Extract table candidates from one PDF. Read-only; writes nothing."""
    if pdfplumber is None:
        raise RuntimeError(
            "pdfplumber is not installed. This is an optional EXT-002 dependency: "
            "run 'pip install -r data_factory/requirements-table.txt' (see the "
            "license note in docs/architecture/PDF_TABLE_EXTRACTION_EVALUATION.md)."
        )
    candidates: list[dict[str, Any]] = []
    digest = hashlib.sha256()
    try:
        with pdf_path.open("rb") as source_stream:
            for chunk in iter(lambda: source_stream.read(1024 * 1024), b""):
                digest.update(chunk)
        source_sha256 = digest.hexdigest()
    except OSError:
        source_sha256 = None
    pages_scanned = 0
    scanned_page_numbers: list[int] = []
    with pdfplumber.open(str(pdf_path)) as pdf:
        if page_numbers is None:
            selected_pages = list(enumerate(pdf.pages, start=1))
        else:
            invalid = [number for number in page_numbers if number < 1 or number > len(pdf.pages)]
            if invalid:
                raise ValueError(f"Selected page(s) outside PDF page range 1-{len(pdf.pages)}: {invalid}")
            selected_pages = [(number, pdf.pages[number - 1]) for number in sorted(set(page_numbers))]
        if max_pages is not None:
            selected_pages = selected_pages[:max_pages]
        for page_number, page in selected_pages:
            pages_scanned += 1
            scanned_page_numbers.append(page_number)
            try:
                header_text = page.extract_text() or ""
            except Exception:  # noqa: BLE001 - page-level failure must not stop the run
                header_text = ""
            title_candidate = next((line.strip() for line in header_text.splitlines() if line.strip()), "")[:200] or None
            unit = detect_unit_multiplier(header_text[:400])
            currency = detect_currency(header_text[:400])
            try:
                table_objects=page.find_tables() if hasattr(page,"find_tables") else []
                tables=[(obj.extract(),obj) for obj in (table_objects or [])]
                if not tables: tables=[(table,None) for table in (page.extract_tables() or [])]
            except Exception:  # noqa: BLE001
                try: tables=[(table,None) for table in (page.extract_tables() or [])]
                except Exception: tables=[]
            for table_index, (table,table_obj) in enumerate(tables, start=1):
                if not table or len(table) < 2:
                    continue
                header_idx,header_cells=identify_header_row(table)
                table_title=_nearest_table_title(page,table_obj,title_candidate)
                for row_index, row in enumerate(table):
                    if row_index==header_idx: continue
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
                        is_period=_header_period(heading) if heading else False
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
                            "source_sha256": source_sha256,
                            "table_title_candidate": table_title,
                            "source_pdf_page": page_number,
                            "table_index": table_index,
                            "row_index": row_index,
                            "row_label_verbatim": label,
                            "note_reference": note,
                            "column_heading_verbatim": heading or None,
                            "column_type": "period" if is_period else "value",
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
        "source_sha256": source_sha256,
        "source_pdf_name": pdf_path.name,
        "source_relative_path": pdf_path.name,
        "pages_scanned": pages_scanned,
        "source_pdf_pages_scanned": scanned_page_numbers,
        "selected_page_numbers": sorted(set(page_numbers)) if page_numbers is not None else None,
        "candidate_count": len(candidates),
        "candidates": candidates,
        "important_note": (
            "Candidates only. Not approved data. Human review is required before any "
            "value can be promoted toward the canonical dataset. Parentheses/dashes "
            "handling and unit detection are heuristic and must be verified against "
            "reviewed gold pages."
        ),
    }


def write_candidates(payload: dict[str, Any], output_dir: Path, overwrite: bool = False) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = payload["source_document_id"].replace(":", "_")[:48] or "document"
    if payload.get("source_relative_path"):
        path_suffix = hashlib.sha256(str(payload["source_relative_path"]).encode("utf-8")).hexdigest()[:10]
        stem = f"{stem}_{path_suffix}"
    json_path = output_dir / f"table_candidates_{stem}.json"
    csv_path = output_dir / f"table_candidates_{stem}.csv"
    if not overwrite and (json_path.exists() or csv_path.exists()):
        raise FileExistsError(f"Candidate output already exists for {stem}; choose a new folder or pass --overwrite")
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    fields = [
        "source_document_id", "source_sha256", "table_title_candidate", "source_pdf_page", "table_index", "row_index",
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


def _page_list(value: Any) -> list[int]:
    if not value:
        return []
    parsed = value if isinstance(value, list) else json.loads(value)
    if not isinstance(parsed, list):
        raise ValueError("Selected page list in quality report must be a JSON array")
    pages = sorted({int(page) for page in parsed})
    if any(page < 1 for page in pages):
        raise ValueError("Quality report contains a page number below 1")
    return pages


def _quality_records(report: Path) -> list[dict[str, Any]]:
    if report.suffix.casefold() == ".json":
        payload = json.loads(report.read_text(encoding="utf-8-sig"))
        records = payload.get("documents", []) if isinstance(payload, dict) else payload
        if not isinstance(records, list):
            raise ValueError("Quality JSON must contain a documents array")
        return [row for row in records if isinstance(row, dict)]
    with report.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def extract_selected_report_pages(input_dir: Path, output_dir: Path, quality_csv: Path,
                                  max_pages: int | None = None, overwrite: bool = False,
                                  resume: bool = False) -> dict[str, Any]:
    """Batch extract only statement pages explicitly selected by a DF-02 report."""
    root = input_dir.expanduser().resolve()
    out = output_dir.expanduser().resolve()
    report = quality_csv.expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Input directory not found: {root}")
    if out == root or root in out.parents:
        raise ValueError("Choose a table-candidate output folder outside the source PDF collection")
    summary_path = out / "table_extraction_batch_summary.json"
    errors_path = out / "table_extraction_batch_errors.csv"
    if not overwrite and not resume and (summary_path.exists() or errors_path.exists()):
        raise FileExistsError("Batch output already exists; choose a new folder or pass --resume or --overwrite")
    if pdfplumber is None:
        raise RuntimeError("Install the optional dependency with: python -m pip install -r data_factory/requirements-table.txt")
    out.mkdir(parents=True, exist_ok=True)
    results: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    report_rows = _quality_records(report)
    for index, record in enumerate(report_rows, start=1):
        print(f"[{index}/{len(report_rows)}] EXT-002 selected-page scan: {record.get('relative_path', '')}", flush=True)
        relative = record.get("relative_path", "").strip()
        if not relative:
            continue
        pdf_path = (root / Path(relative)).resolve()
        try:
            pdf_path.relative_to(root)
        except ValueError:
            errors.append({"relative_path": relative, "error": "path_outside_input_root_rejected"})
            continue
        try:
            pages = sorted(set(
                _page_list(record.get("likely_balance_sheet_pages", "")) +
                _page_list(record.get("likely_income_statement_pages", "")) +
                _page_list(record.get("likely_cash_flow_pages", ""))
            ))
            if not pages:
                results.append({"relative_path": relative, "status": "no_statement_page_candidates", "pages_selected": 0, "candidate_count": 0})
                continue
            if not pdf_path.is_file() or pdf_path.suffix.casefold() != ".pdf":
                errors.append({"relative_path": relative, "error": "source_pdf_missing_or_not_pdf"})
                continue
            if resume:
                doc_stem = str(record.get("document_id") or "NOT_ASSIGNED").replace(":", "_")[:48] or "document"
                path_suffix = hashlib.sha256(relative.encode("utf-8")).hexdigest()[:10]
                expected = out / f"table_candidates_{doc_stem}_{path_suffix}.json"
                if expected.is_file():
                    results.append({"relative_path": relative, "status": "skipped_existing", "pages_selected": 0, "candidate_count": 0, "json_path": str(expected)})
                    continue
            payload = extract_financial_candidates(
                pdf_path, record.get("document_id") or None, max_pages=max_pages, page_numbers=pages
            )
            payload["source_relative_path"] = relative
            json_path, csv_path = write_candidates(payload, out, overwrite=overwrite)
            results.append({
                "relative_path": relative, "status": STATUS,
                "pages_selected": payload["pages_scanned"],
                "selected_pages": payload["source_pdf_pages_scanned"],
                "candidate_count": payload["candidate_count"],
                "json_path": str(json_path), "csv_path": str(csv_path),
            })
        except Exception as exc:  # isolate one document failure from the batch
            errors.append({"relative_path": relative, "error": f"{type(exc).__name__}: {exc}"})
    summary = {
        "tool": "EXT-002 selected-page table candidate batch",
        "documents_in_quality_report": len(results) + len(errors),
        "documents_processed": sum(row.get("status") == STATUS for row in results),
        "documents_without_statement_page_candidates": sum(row.get("status") == "no_statement_page_candidates" for row in results),
        "documents_with_errors": len(errors),
        "candidate_cells": sum(int(row.get("candidate_count", 0)) for row in results),
        "results": results,
        "errors": errors,
        "important_note": "Only pages listed as likely balance-sheet/income-statement pages in the DF-02 quality report were passed to EXT-002. These remain unreviewed candidates; no canonical dataset was read or changed.",
    }
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    with errors_path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["relative_path", "error"])
        writer.writeheader()
        writer.writerows(errors)
    print(f"Selected-page EXT-002: {summary['documents_processed']} processed; "
          f"{summary['documents_without_statement_page_candidates']} without likely statement pages; "
          f"{summary['documents_with_errors']} errors; {summary['candidate_cells']} candidate cell(s).")
    print(f"Batch summary: {summary_path}")
    return summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="EXT-002 prototype: extract financial table candidates (never canonical data)."
    )
    parser.add_argument("--input", "--pdf", dest="pdf", type=Path, required=True,
                        help="One PDF file or source directory; --pdf remains a backwards-compatible alias")
    parser.add_argument("--document-id", default=None, help="Stable document ID from DF-01 (recommended)")
    parser.add_argument("--output", type=Path, required=True, help="Output folder for candidate JSON/CSV")
    parser.add_argument("--max-pages", type=int, default=None, help="Optional page limit for trials")
    parser.add_argument("--pages", type=str, default=None,
                        help="For one PDF: process 1-based pages, e.g. '4,7-9'; omitted means all pages")
    parser.add_argument("--quality-report", type=Path, default=None,
                        help="For a directory input: DF-02 quality JSON or CSV; runs only listed statement pages")
    parser.add_argument("--resume", action="store_true", help="Skip documents with existing per-document JSON outputs (directory mode)")
    parser.add_argument("--overwrite", action="store_true", help="Replace existing candidate outputs after checking the target folder")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if pdfplumber is None:
        print(
            "Missing optional dependency: pdfplumber.\n"
            "Install it with: pip install -r data_factory/requirements-table.txt\n"
            "License note: docs/architecture/PDF_TABLE_EXTRACTION_EVALUATION.md",
            file=sys.stderr,
        )
        return 2
    if args.pdf.is_dir():
        if args.quality_report is None:
            print("[ERROR] Directory input requires --quality-report from text_quality_report.py.", file=sys.stderr)
            return 2
        try:
            summary = extract_selected_report_pages(args.pdf, args.output, args.quality_report, args.max_pages, args.overwrite, args.resume)
            return 1 if summary["documents_with_errors"] else 0
        except Exception as exc:
            print(f"[ERROR] Selected-page batch failed: {type(exc).__name__}: {exc}", file=sys.stderr)
            return 1
    if not args.pdf.is_file():
        print(f"[ERROR] PDF not found: {args.pdf}", file=sys.stderr)
        return 2
    if args.quality_report is not None:
        print("[ERROR] --quality-report is only used with a source directory; use --pages for one PDF.", file=sys.stderr)
        return 2
    source_parent = args.pdf.expanduser().resolve().parent
    output_path = args.output.expanduser().resolve()
    if output_path == source_parent or source_parent in output_path.parents:
        print("[ERROR] Choose a candidate output folder outside the source PDF folder.", file=sys.stderr)
        return 2
    try:
        selected_pages = parse_page_selection(args.pages)
        payload = extract_financial_candidates(args.pdf, args.document_id, args.max_pages, selected_pages)
        json_path, csv_path = write_candidates(payload, args.output, overwrite=args.overwrite)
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
