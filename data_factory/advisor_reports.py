#!/usr/bin/env python3
"""DF-REPORT-001 — Advisor and Developer Report Generator.

Builds sanitized, advisor-compatible summaries of Data Factory outputs so the
founder can paste or attach results to an AI advisory platform that accepts
pasted text and images (PNG/JPG) but not CSV/JSON/TXT uploads.

Outputs (any combination):
  1. Clipboard text           (independent of PNG generation)
  2. Terminal summary         (always printed unless --no-terminal)
  3. PNG summary report       (requires the declared Pillow dependency)
  4. Paginated PNG coverage reports
  5. Paginated PNG processing-error summaries
  6. Self-contained local HTML report (open in a browser; screenshot friendly)
  7. Opens the advisor-reports output folder

Accepted inputs (any combination; absent inputs are reported as NOT_AVAILABLE):
  - DF-01 inventory output folder      (inventory_summary.json, document_registry.csv,
    coverage_matrix.csv, inventory_errors.csv, exact_duplicates.csv)
  - DF-02 extraction output folder     (extraction_summary.json, extraction_errors.csv)
  - Registry reconciliation folder     (reconciliation_summary_*.json)
  - Optional preliminary registry CSV  (aggregate counts only)

Sanitization contract (default, always applied to shared outputs):
  - No absolute paths, no Windows user names, no file names, no SHA-256 hashes,
    no URLs, no secrets, no raw document text, no confidential personal data.
  - Error details are reduced to sanitized category codes and counts.
  - Institution/period detail is aggregate-only and requires the explicit
    --include-reviewed-summaries flag.

This tool reports processing status only. It does NOT extract, verify, or
approve financial information, and successful processing must never be
presented as financial verification.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

TOOL_VERSION = "0.1.0"
NOT_AVAILABLE = "NOT_AVAILABLE"
DISCLAIMER = (
    "Operational processing summary only. Successful processing is NOT financial "
    "verification. No financial values were extracted, verified, or approved."
)
DEFAULT_OUTPUT_WINDOWS = Path(r"D:\FinSight\18_Advisor_Reports")
DEFAULT_OUTPUT_OTHER = Path("advisor_reports_out")

# --- sanitization -------------------------------------------------------------

URL_RE = re.compile(r"https?://\S+")
ABS_PATH_RE = re.compile(
    r"[A-Za-z]:[\\/](?:[^\s\"'<>|*?]+[\\/]?)*"      # C:\... or D:/...
    r"|/(?:home|Users|root|mnt|media|var|tmp)(?:/[^\s\"'<>]+)+"
)
WIN_USER_RE = re.compile(r"(?i)(?<![A-Za-z:])Users[\\/]+[^\\/\s\"':]+")
SHA256_RE = re.compile(r"\b[0-9a-fA-F]{64}\b")
LONG_TOKEN_RE = re.compile(r"\b[0-9a-fA-F]{40}\b")  # shortened hashes


def sanitize_text(value: Any) -> str:
    """Redact paths, user names, hashes and URLs from any text destined for sharing."""
    text = str(value if value is not None else "")
    text = URL_RE.sub("<url-removed>", text)
    text = ABS_PATH_RE.sub("<path-removed>", text)
    text = WIN_USER_RE.sub("<user>", text)
    text = SHA256_RE.sub("<hash-removed>", text)
    text = LONG_TOKEN_RE.sub("<hash-removed>", text)
    return text


def sanitize_error_detail(value: Any) -> str:
    """Error details become a sanitized single line; newlines split redacted pieces."""
    text = sanitize_text(value)
    text = " ".join(text.split())
    return text[:200] if text else ""


# --- helpers ------------------------------------------------------------------

def _read_json(path: Path) -> dict[str, Any] | None:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, json.JSONDecodeError):
        return None


def _read_csv_rows(path: Path) -> list[dict[str, str]]:
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            return [dict(row) for row in csv.DictReader(stream)]
    except OSError:
        return []


def _int(value: Any) -> int | None:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError, AttributeError):
        return None


def _float(value: Any) -> float | None:
    try:
        return float(str(value).strip())
    except (TypeError, ValueError, AttributeError):
        return None


def _fmt_int(value: int | None) -> str:
    return f"{value:,}" if value is not None else NOT_AVAILABLE


def _fmt_pct(numerator: int | None, denominator: int | None) -> str:
    if numerator is None or not denominator:
        return NOT_AVAILABLE
    return f"{numerator / denominator * 100:.1f}%"


# --- source loaders -----------------------------------------------------------

def load_inventory(folder: Path | None) -> dict[str, Any] | None:
    """Aggregate a DF-01 inventory output folder. Never exposes file names."""
    if folder is None:
        return None
    summary = _read_json(folder / "inventory_summary.json")
    registry = _read_csv_rows(folder / "document_registry.csv")
    coverage = _read_csv_rows(folder / "coverage_matrix.csv")
    errors = _read_csv_rows(folder / "inventory_errors.csv")
    duplicates = _read_csv_rows(folder / "exact_duplicates.csv")
    if summary is None and not registry and not errors:
        return None

    sha_values = [row.get("sha256", "").strip().lower() for row in registry]
    sha_values = [s for s in sha_values if s]
    page_counts = [_int(row.get("page_count")) for row in registry]
    pages_with_text = [_int(row.get("pages_with_text")) for row in registry]
    total_pages = sum(p for p in page_counts if p is not None)
    total_text_pages = sum(p for p in pages_with_text if p is not None)

    def count_status(field: str, value: str) -> int:
        return sum(1 for row in registry if (row.get(field) or "").strip() == value)

    error_categories = Counter(
        (row.get("issue_type") or "unspecified_error_category").strip()
        for row in errors
    )
    duplicate_groups = 0
    extra_copies = 0
    for row in duplicates:
        count = _int(row.get("duplicate_count"))
        if count and count > 1:
            duplicate_groups += 1
            extra_copies += count - 1

    resolved_institutions = sorted({
        (row.get("institution_candidate") or "").strip()
        for row in coverage
        if (row.get("institution_candidate") or "").strip()
        and (row.get("institution_candidate") or "").strip() != "UNRESOLVED"
    })
    resolved_years = sorted({
        (row.get("fiscal_year_candidate") or "").strip()
        for row in coverage
        if (row.get("fiscal_year_candidate") or "").strip()
        and (row.get("fiscal_year_candidate") or "").strip() != "UNRESOLVED"
    })
    unresolved_documents = sum(
        _int(row.get("document_count")) or 0
        for row in coverage
        if (row.get("institution_candidate") or "").strip() == "UNRESOLVED"
        or (row.get("fiscal_year_candidate") or "").strip() == "UNRESOLVED"
    )
    coverage_rows = [
        {
            "institution": (row.get("institution_candidate") or "").strip(),
            "period": (row.get("fiscal_year_candidate") or "").strip(),
            "documents": _int(row.get("document_count")),
            "status": (row.get("classification_status") or "").strip(),
        }
        for row in coverage
    ]

    return {
        "source": "DF-01 official inventory output",
        "run_at_utc": (summary or {}).get("run_at_utc", NOT_AVAILABLE),
        "tool_version": (summary or {}).get("tool_version", NOT_AVAILABLE),
        "documents_total": _int((summary or {}).get("documents_total")) if summary else (len(registry) or None),
        "pdf_files": _int((summary or {}).get("pdf_files")) if summary else None,
        "valid_pdfs": _int((summary or {}).get("valid_pdfs")) if summary else None,
        "unreadable_pdfs": _int((summary or {}).get("invalid_or_unreadable_pdfs")) if summary else None,
        "encrypted_pdfs": _int((summary or {}).get("encrypted_pdfs")) if summary else count_status("pdf_status", "encrypted") or None,
        "empty_pdfs": sum(1 for row in registry if (row.get("ocr_assessment") or "") == "empty_pdf") or None,
        "unique_content_hashes": len(set(sha_values)) or None,
        "duplicate_groups": duplicate_groups or None,
        "duplicate_extra_copies": extra_copies or None,
        "total_pdf_pages": total_pages or None,
        "pages_with_native_text": total_text_pages or None,
        "native_text_coverage": _fmt_pct(total_text_pages, total_pages),
        "ocr_candidates_all_pages": _int((summary or {}).get("ocr_likely_all_pages")) if summary else None,
        "ocr_candidates_some_pages": _int((summary or {}).get("ocr_likely_some_pages")) if summary else None,
        "documents_needing_classification_review": _int((summary or {}).get("documents_needing_classification_review")) if summary else None,
        "unclassified_documents_aggregate": unresolved_documents or None,
        "inventory_issue_count": _int((summary or {}).get("inventory_issue_count")) if summary else (len(errors) or None),
        "inventory_error_categories": dict(error_categories) or None,
        "institutions_resolved_count": len(resolved_institutions) or None,
        "periods_resolved_count": len(resolved_years) or None,
        "coverage_rows": coverage_rows or None,
    }


def load_extraction(folder: Path | None) -> dict[str, Any] | None:
    """Aggregate a DF-02 extraction output folder."""
    if folder is None:
        return None
    summary = _read_json(folder / "extraction_summary.json")
    errors = _read_csv_rows(folder / "extraction_errors.csv")
    if summary is None and not errors:
        return None
    categories = Counter(
        (row.get("status") or "unspecified_error_category").strip()
        for row in errors
    )
    status_counts = (summary or {}).get("document_status_counts_this_run")
    return {
        "source": "DF-02 native text extraction output",
        "run_at_utc": (summary or {}).get("run_at_utc", NOT_AVAILABLE),
        "pdf_files_found": _int((summary or {}).get("pdf_files_found")),
        "documents_extracted_this_run": _int((summary or {}).get("documents_extracted_this_run")),
        "documents_skipped_on_resume": _int((summary or {}).get("documents_skipped_on_resume")),
        "document_status_counts": status_counts if isinstance(status_counts, dict) else None,
        "error_documents_this_run": _int((summary or {}).get("error_documents_this_run")) if summary else (len(errors) or None),
        "extraction_error_categories": dict(categories) or None,
        "ocr_performed": (summary or {}).get("ocr_performed", NOT_AVAILABLE),
    }


def load_reconciliation(folder: Path | None) -> dict[str, Any] | None:
    """Load the newest reconciliation_summary_*.json in a folder."""
    if folder is None:
        return None
    try:
        candidates = sorted(folder.glob("reconciliation_summary_*.json"))
    except OSError:
        return None
    if not candidates:
        return None
    summary = _read_json(candidates[-1])
    if summary is None:
        return None
    return {
        "source": "Preliminary registry reconciliation output",
        "run_at_utc": summary.get("run_at_utc", NOT_AVAILABLE),
        "total_registered": _int(summary.get("total_registered")),
        "matched": _int(summary.get("matched")),
        "changed": _int(summary.get("changed")),
        "missing": _int(summary.get("missing")),
        "official_inventory_matches": _int(summary.get("official_inventory_matches")),
        "official_inventory_not_found": _int(summary.get("official_inventory_not_found")),
        "official_inventory_hash_mismatches": _int(summary.get("official_inventory_hash_mismatches")),
    }


def load_preliminary(csv_path: Path | None) -> dict[str, Any] | None:
    """Aggregate counts from the preliminary registry CSV (no identifiers)."""
    if csv_path is None:
        return None
    rows = _read_csv_rows(csv_path)
    if not rows:
        return None
    columns = {name.strip().casefold(): name for name in (rows[0] or {}).keys()}
    copy_key = next((columns[c] for c in ("copy_status",) if c in columns), None)
    prelim_key = next(
        (columns[c] for c in ("preliminary_status", "status") if c in columns), None
    )
    copy_counts = Counter((row.get(copy_key) or "unspecified").strip() for row in rows) if copy_key else {}
    prelim_counts = Counter((row.get(prelim_key) or "unspecified").strip() for row in rows) if prelim_key else {}
    return {
        "source": "Preliminary registry CSV (aggregates only)",
        "total_registered_rows": len(rows),
        "copy_status_counts": dict(copy_counts) or None,
        "preliminary_status_counts": dict(prelim_counts) or None,
    }


def collect_sources(args: argparse.Namespace) -> dict[str, Any]:
    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "tool_version": TOOL_VERSION,
        "inventory": load_inventory(args.inventory),
        "extraction": load_extraction(args.extraction),
        "reconciliation": load_reconciliation(args.reconciliation),
        "preliminary": load_preliminary(args.preliminary),
    }


# --- report model -------------------------------------------------------------

def build_sections(metrics: dict[str, Any], include_reviewed_summaries: bool = False) -> list[tuple[str, list[tuple[str, str]]]]:
    """Ordered (section title, [(label, value)]) pairs. Values are share-safe strings."""
    sections: list[tuple[str, list[tuple[str, str]]]] = []

    sources = metrics.get("inventory") or {}
    extraction = metrics.get("extraction") or {}
    reconciliation = metrics.get("reconciliation") or {}
    preliminary = metrics.get("preliminary") or {}

    sections.append(("Report information", [
        ("Generated (UTC)", metrics.get("generated_at_utc", NOT_AVAILABLE)),
        ("Generator", f"FinSight DF-REPORT-001 v{metrics.get('tool_version', '?')}"),
        ("Sources included", ", ".join(
            name for name in ("inventory", "extraction", "reconciliation", "preliminary")
            if metrics.get(name)
        ) or NOT_AVAILABLE),
        ("Sanitization", "Paths, user names, file names, hashes and URLs removed"),
    ]))

    sections.append(("Document discovery", [
        ("Total discovered documents", _fmt_int(sources.get("documents_total"))),
        ("PDF files", _fmt_int(sources.get("pdf_files"))),
        ("Readable (valid) PDFs", _fmt_int(sources.get("valid_pdfs"))),
        ("Unreadable / invalid PDFs", _fmt_int(sources.get("unreadable_pdfs"))),
        ("Empty PDFs", _fmt_int(sources.get("empty_pdfs"))),
        ("Encrypted PDFs", _fmt_int(sources.get("encrypted_pdfs"))),
        ("Unique document content hashes", _fmt_int(sources.get("unique_content_hashes"))),
        ("Duplicate groups", _fmt_int(sources.get("duplicate_groups"))),
        ("Duplicate extra copies", _fmt_int(sources.get("duplicate_extra_copies"))),
        ("Registered files missing on disk (reconciliation)", _fmt_int(reconciliation.get("missing"))),
        ("Registered files changed on disk (reconciliation)", _fmt_int(reconciliation.get("changed"))),
    ]))

    sections.append(("Pages and native-text coverage", [
        ("Total PDF pages", _fmt_int(sources.get("total_pdf_pages"))),
        ("Pages with native text", _fmt_int(sources.get("pages_with_native_text"))),
        ("Native-text page coverage", sources.get("native_text_coverage", NOT_AVAILABLE)),
        ("Documents likely needing OCR (all pages)", _fmt_int(sources.get("ocr_candidates_all_pages"))),
        ("Documents likely needing OCR (some pages)", _fmt_int(sources.get("ocr_candidates_some_pages"))),
        ("PDFs found by extractor (DF-02)", _fmt_int(extraction.get("pdf_files_found"))),
        ("Documents extracted this run", _fmt_int(extraction.get("documents_extracted_this_run"))),
        ("Documents skipped on resume", _fmt_int(extraction.get("documents_skipped_on_resume"))),
        ("Extraction status counts", json.dumps(extraction.get("document_status_counts"), sort_keys=True) if extraction.get("document_status_counts") else NOT_AVAILABLE),
    ]))

    error_lines: list[tuple[str, str]] = []
    inv_errors = sources.get("inventory_error_categories")
    error_lines.append(("Inventory issue count", _fmt_int(sources.get("inventory_issue_count"))))
    error_lines.append(("Inventory errors by category",
                        ", ".join(f"{k}={v}" for k, v in sorted(inv_errors.items())) if inv_errors else NOT_AVAILABLE))
    ext_errors = extraction.get("extraction_error_categories")
    error_lines.append(("Documents with extraction errors", _fmt_int(extraction.get("error_documents_this_run"))))
    error_lines.append(("Extraction errors by category",
                        ", ".join(f"{k}={v}" for k, v in sorted(ext_errors.items())) if ext_errors else NOT_AVAILABLE))
    sections.append(("Processing errors (sanitized categories)", error_lines))

    coverage_lines = [
        ("Institutions resolved (filename candidates)", _fmt_int(sources.get("institutions_resolved_count"))),
        ("Reporting periods resolved (filename candidates)", _fmt_int(sources.get("periods_resolved_count"))),
        ("Documents unclassified or ambiguous (aggregate)", _fmt_int(sources.get("unclassified_documents_aggregate"))),
        ("Documents needing classification review", _fmt_int(sources.get("documents_needing_classification_review"))),
    ]
    if include_reviewed_summaries and sources.get("coverage_rows"):
        rows = sources["coverage_rows"]
        coverage_lines.append(("Institution/period detail", "included below (reviewed summaries only)"))
        sections.append(("Coverage detail (reviewed institution/period aggregates)", [
            (f"{row.get('institution') or 'UNRESOLVED'} / {row.get('period') or 'UNRESOLVED'}",
             f"{_fmt_int(row.get('documents'))} document(s), {row.get('status') or 'status ' + NOT_AVAILABLE}")
            for row in rows[:40]
        ]))
    elif include_reviewed_summaries:
        coverage_lines.append(("Institution/period detail", NOT_AVAILABLE))
    else:
        coverage_lines.append(("Institution/period detail", "Excluded by default (use --include-reviewed-summaries)"))
    sections.append(("Institution and period coverage", coverage_lines))

    sections.append(("Registry reconciliation", [
        ("Registered rows (preliminary list)", _fmt_int(reconciliation.get("total_registered"))),
        ("Matched (hash and size)", _fmt_int(reconciliation.get("matched"))),
        ("Changed", _fmt_int(reconciliation.get("changed"))),
        ("Missing", _fmt_int(reconciliation.get("missing"))),
        ("Official inventory path matches", _fmt_int(reconciliation.get("official_inventory_matches"))),
        ("Not found in official inventory", _fmt_int(reconciliation.get("official_inventory_not_found"))),
        ("Official inventory hash mismatches", _fmt_int(reconciliation.get("official_inventory_hash_mismatches"))),
    ]))

    sections.append(("Preliminary versus official versus verified", [
        ("Preliminary registered rows", _fmt_int(preliminary.get("total_registered_rows"))),
        ("Preliminary copy-status counts", json.dumps(preliminary.get("copy_status_counts"), sort_keys=True) if preliminary.get("copy_status_counts") else NOT_AVAILABLE),
        ("Preliminary status counts", json.dumps(preliminary.get("preliminary_status_counts"), sort_keys=True) if preliminary.get("preliminary_status_counts") else NOT_AVAILABLE),
        ("Official inventory documents", _fmt_int(sources.get("documents_total"))),
        ("Human-verified financial documents", "0 (review workflow not yet implemented)"),
    ]))

    sections.append(("Processing progress", [
        ("Inventory stage", "Complete for scanned inputs" if metrics.get("inventory") else NOT_AVAILABLE),
        ("Native text extraction stage", "Run recorded" if metrics.get("extraction") else NOT_AVAILABLE),
        ("Registry reconciliation stage", "Run recorded" if metrics.get("reconciliation") else NOT_AVAILABLE),
        ("Table/financial extraction", "Candidate prototype only; not evaluated on real reports"),
        ("Financial verification and approval", "Not started"),
        ("Next founder step", "Run the five-document pilot, then regenerate this report"),
    ]))

    return sections


# --- renderers ----------------------------------------------------------------

def render_text_report(sections: list[tuple[str, list[tuple[str, str]]]]) -> str:
    lines: list[str] = [
        "============================================================",
        "  FinSight Ethiopia — Data Factory Advisor Summary",
        "============================================================",
        "",
    ]
    for title, rows in sections:
        lines.append(f"-- {title} " + "-" * max(0, 56 - len(title)))
        for label, value in rows:
            lines.append(f"  {label}: {value}")
        lines.append("")
    lines.append("Note: " + DISCLAIMER)
    lines.append("Sanitized for sharing: no paths, user names, file names, hashes or URLs.")
    return "\n".join(lines)


def render_html_report(sections: list[tuple[str, list[tuple[str, str]]]], out_path: Path) -> Path:
    def esc(value: str) -> str:
        return (value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

    parts = [
        "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">",
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">",
        "<title>FinSight Data Factory — Advisor Summary</title>",
        "<style>",
        "body{font-family:'Segoe UI',Arial,sans-serif;margin:0;background:#f4f6fa;color:#0f1b2d;}",
        ".band{background:linear-gradient(120deg,#0e5fd8,#0aa06e);color:#fff;padding:22px 28px;}",
        ".band h1{margin:0;font-size:21px;}.band p{margin:6px 0 0;font-size:12.5px;opacity:.92;}",
        "main{max-width:860px;margin:24px auto;padding:0 16px;}",
        "section{background:#fff;border:1px solid #e3e8f0;border-radius:12px;padding:16px 20px;margin-bottom:16px;box-shadow:0 1px 3px rgba(15,27,45,.06);}",
        "h2{font-size:14.5px;margin:0 0 10px;color:#0e5fd8;}",
        "table{width:100%;border-collapse:collapse;font-size:13.5px;}",
        "td{padding:6px 8px;border-bottom:1px solid #eef2f9;vertical-align:top;}",
        "td:first-child{color:#5b6b7f;width:58%;}",
        "td:last-child{font-weight:600;}",
        "footer{max-width:860px;margin:0 auto 40px;padding:0 16px;font-size:11.5px;color:#7a8699;}",
        "</style></head><body>",
        "<div class=\"band\"><h1>FinSight Ethiopia — Data Factory Advisor Summary</h1>",
        "<p>Sanitized operational report for advisor review — no paths, user names, file names, hashes or URLs.</p></div><main>",
    ]
    for title, rows in sections:
        parts.append(f"<section><h2>{esc(title)}</h2><table>")
        for label, value in rows:
            parts.append(f"<tr><td>{esc(label)}</td><td>{esc(str(value))}</td></tr>")
        parts.append("</table></section>")
    parts.append("</main><footer>")
    parts.append(esc(DISCLAIMER))
    parts.append("<br>Generated by FinSight DF-REPORT-001. Self-contained file; safe to keep local.")
    parts.append("</footer></body></html>")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(parts), encoding="utf-8")
    return out_path


def _load_pillow():
    try:
        from PIL import Image, ImageDraw, ImageFont  # noqa: PLC0415
        return Image, ImageDraw, ImageFont
    except ImportError:
        return None, None, None


def _pick_font(ImageFont):  # noqa: ANN001 - Pillow type not importable when absent
    for candidate in ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(candidate, 13), ImageFont.truetype(candidate, 15)
        except Exception:  # noqa: BLE001 - any font failure falls back to default
            continue
    default = ImageFont.load_default()
    return default, default


def render_png_reports(
    sections: list[tuple[str, list[tuple[str, str]]]],
    out_dir: Path,
    kinds: set[str] | None = None,
) -> tuple[list[Path], list[str]]:
    """Write summary, coverage and error PNG reports. Returns (files, warnings).

    kinds selects which report families to render; default is all three.
    """
    Image, ImageDraw, ImageFont = _load_pillow()
    if Image is None:
        return [], [
            "PNG reports skipped: the declared Pillow dependency is not installed. "
            "Run the Data Factory launcher (it installs declared dependencies) or "
            "pip install -r data_factory/requirements.txt. The clipboard, terminal "
            "and HTML outputs remain fully available."
        ]
    body_font, head_font = _pick_font(ImageFont)
    line_h = 20
    margin_x, top, bottom = 24, 78, 40
    width, usable = 900, 900 - 2 * margin_x

    def flatten(rows: list[tuple[str, str]]) -> list[str]:
        out: list[str] = []
        for label, value in rows:
            text = f"  {label}:  {value}"
            while len(text) > 110:
                out.append(text[:110])
                text = "    " + text[110:]
            out.append(text)
        return out

    def draw_pages(file_prefix: str, title: str, blocks: list[tuple[str, list[str]]]) -> list[Path]:

        def png_safe(value: str) -> str:
            # The bitmap fallback font cannot render typographic dashes; keep
            # PNG text renderable on every platform.
            return value.replace("\u2014", "-").replace("\u2013", "-")

        pages_blocks: list[list[tuple[str, list[str]]]] = [[]]
        used = 0
        max_lines = 34
        for block_title, lines in blocks:
            block_height = len(lines) + 2
            if used and used + block_height > max_lines:
                pages_blocks.append([])
                used = 0
            pages_blocks[-1].append((block_title, lines))
            used += block_height
        files: list[Path] = []
        total = len(pages_blocks)
        for index, page in enumerate(pages_blocks, start=1):
            height = top + sum(len(lines) + 3 for _, lines in page) * line_h + bottom
            image = Image.new("RGB", (width, max(height, 320)), "#f4f6fa")
            draw = ImageDraw.Draw(image)
            draw.rectangle([0, 0, width, 56], fill="#0e5fd8")
            draw.text((margin_x, 12), png_safe("FinSight Ethiopia — Data Factory"), font=head_font, fill="#ffffff")
            draw.text((margin_x, 32), png_safe(title), font=body_font, fill="#dbe7ff")
            draw.text((width - 150, 32), f"Page {index} of {total}", font=body_font, fill="#dbe7ff")
            y = top
            for block_title_, lines in page:
                draw.text((margin_x, y), png_safe(block_title_), font=head_font, fill="#0e5fd8")
                draw.line([margin_x, y + 18, width - margin_x, y + 18], fill="#c9d4e4", width=1)
                y += line_h + 4
                for line in lines:
                    draw.text((margin_x, y), png_safe(sanitize_text(line)), font=body_font, fill="#0f1b2d")
                    y += line_h
                y += 8
            draw.text((margin_x, height - 28), png_safe(DISCLAIMER[:120]), font=body_font, fill="#7a8699")
            target = out_dir / f"{file_prefix}_p{index}.png" if total > 1 else out_dir / f"{file_prefix}.png"
            image.save(target, "PNG")
            files.append(target)
        return files

    out_dir.mkdir(parents=True, exist_ok=True)
    kinds = kinds or {"summary", "coverage", "errors"}
    files: list[Path] = []
    if "summary" in kinds:
        files += draw_pages(
            "advisor_summary",
            "Advisor Summary — all sections",
            [(title, flatten(rows)) for title, rows in sections],
        )
    coverage_blocks = [
        (title, flatten(rows)) for title, rows in sections
        if "coverage" in title.casefold() or "Pages and native-text" in title
    ]
    if "coverage" in kinds:
        coverage_fallback = [("Coverage", ["  " + NOT_AVAILABLE + " (no coverage inputs provided)"])]
        files += draw_pages(
            "advisor_coverage",
            "Coverage reports — documents, pages, institutions, periods",
            coverage_blocks or coverage_fallback,
        )
    error_blocks = [
        (title, flatten(rows)) for title, rows in sections
        if "error" in title.casefold() or "reconciliation" in title.casefold()
    ]
    if "errors" in kinds:
        error_fallback = [("Processing errors", ["  " + NOT_AVAILABLE + " (no error inputs provided)"])]
        files += draw_pages(
            "advisor_errors",
            "Processing error summary — sanitized categories",
            error_blocks or error_fallback,
        )
    return files, []


# --- clipboard and folder opening ---------------------------------------------

def copy_to_clipboard(text: str) -> tuple[str | None, str | None]:
    """Best-effort clipboard copy. Returns (method, error). Never raises."""
    if os.name == "nt":
        last_error = "clip.exe unavailable"
        try:
            subprocess.run(
                ["clip"], input=text.encode("utf-8", "replace"), check=True, timeout=15,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            return "clip.exe", None
        except Exception as exc:  # noqa: BLE001 - fall through to tkinter
            last_error = f"clip.exe: {type(exc).__name__}"
    else:
        last_error = "no native clipboard command"
        for command in (["pbcopy"], ["xsel", "--clipboard", "--input"], ["xclip", "-selection", "clipboard"]):
            if shutil.which(command[0]):
                try:
                    subprocess.run(command, input=text.encode("utf-8", "replace"), check=True, timeout=15)
                    return command[0], None
                except Exception as exc:  # noqa: BLE001
                    last_error = f"{command[0]}: {type(exc).__name__}"
    try:
        import tkinter as tk  # noqa: PLC0415

        root = tk.Tk()
        root.withdraw()
        root.clipboard_clear()
        root.clipboard_append(text)
        root.update()
        root.destroy()
        return "tkinter-clipboard", None
    except Exception as exc:  # noqa: BLE001
        return None, f"{last_error}; tkinter: {type(exc).__name__}"


def open_folder(path: Path) -> tuple[bool, str | None]:
    try:
        if os.name == "nt":
            os.startfile(str(path))  # noqa: S606 - explorer opens a local folder
        elif sys.platform == "darwin":
            subprocess.run(["open", str(path)], check=True, timeout=15)
        else:
            subprocess.run(["xdg-open", str(path)], check=True, timeout=15)
        return True, None
    except Exception as exc:  # noqa: BLE001
        return False, f"{type(exc).__name__}: {exc}"


# --- CLI ----------------------------------------------------------------------

def _resolve_output(raw: str | None) -> tuple[Path, list[str]]:
    notes: list[str] = []
    preferred = Path(raw).expanduser() if raw else (
        DEFAULT_OUTPUT_WINDOWS if os.name == "nt" else DEFAULT_OUTPUT_OTHER
    )
    try:
        preferred.mkdir(parents=True, exist_ok=True)
        return preferred, notes
    except OSError as exc:
        notes.append(f"Could not create preferred output folder ({sanitize_text(exc)}); using local fallback.")
    fallback = DEFAULT_OUTPUT_OTHER
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback, notes


def _pick_sources(args: argparse.Namespace) -> None:
    import tkinter as tk  # noqa: PLC0415
    from tkinter import filedialog, messagebox  # noqa: PLC0415

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)

    def ask_folder(question: str, attribute: str) -> None:
        if getattr(args, attribute) is not None:
            return
        if messagebox.askyesno("FinSight Advisor Reports", question):
            chosen = filedialog.askdirectory(title=question, parent=root)
            if chosen:
                setattr(args, attribute, Path(chosen))

    ask_folder("Include a DF-01 inventory output folder?", "inventory")
    ask_folder("Include a DF-02 extraction output folder?", "extraction")
    ask_folder("Include a registry reconciliation output folder?", "reconciliation")
    if args.preliminary is None and messagebox.askyesno(
        "FinSight Advisor Reports", "Include the preliminary registry CSV (aggregates only)?"
    ):
        chosen = filedialog.askopenfilename(
            title="Select the preliminary registry CSV", parent=root,
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        )
        if chosen:
            args.preliminary = Path(chosen)
    root.destroy()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "DF-REPORT-001: sanitized advisor/developer reports from Data Factory "
            "outputs (text, clipboard, PNG, HTML). Never extracts or verifies financial data."
        )
    )
    parser.add_argument("--inventory", type=Path, help="DF-01 inventory output folder")
    parser.add_argument("--input", "--extraction", dest="extraction", type=Path,
                        help="DF-02 extraction output folder; --extraction remains a backwards-compatible alias")
    parser.add_argument("--reconciliation", type=Path, help="Reconciliation output folder")
    parser.add_argument("--preliminary", type=Path, help="Preliminary registry CSV (aggregates only)")
    parser.add_argument("--output", type=Path, help=f"Output folder (default: {DEFAULT_OUTPUT_WINDOWS} on Windows)")
    parser.add_argument("--menu-action", type=int, choices=range(0, 8),
                        help="Launcher submenu action (1 clipboard, 2 terminal, 3 PNG summary, 4 PNG coverage, 5 PNG errors, 6 HTML, 7 all)")
    parser.add_argument("--clipboard", action="store_true", help="Copy the sanitized summary to the clipboard")
    parser.add_argument("--no-terminal", action="store_true", help="Do not print the summary")
    parser.add_argument("--png", dest="png", action="store_true", default=None, help="Generate PNG reports")
    parser.add_argument("--no-png", dest="png", action="store_false", help="Skip PNG reports")
    parser.add_argument("--html", dest="html", action="store_true", default=None, help="Generate the HTML report")
    parser.add_argument("--no-html", dest="html", action="store_false", help="Skip the HTML report")
    parser.add_argument("--open", action="store_true", help="Open the advisor reports output folder at the end")
    parser.add_argument("--open-folder", action="store_true", help="Only open the advisor reports output folder, then exit")
    parser.add_argument("--pick", action="store_true", help="Choose source folders with file dialogs")
    parser.add_argument("--include-reviewed-summaries", action="store_true",
                        help="Include reviewed institution/period aggregate summaries (never file names)")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.menu_action is not None:
        action = args.menu_action
        png_kinds: set[str] | None = None  # None = default (all kinds)
        if action == 1:
            args.clipboard, args.no_terminal = True, True
            args.png, args.html, args.open = False, False, False
        elif action == 2:
            args.png, args.html, args.open = False, False, False
        elif action == 3:
            args.png, args.html, png_kinds = True, False, {"summary"}
        elif action == 4:
            args.png, args.html, png_kinds = True, False, {"coverage"}
        elif action == 5:
            args.png, args.html, png_kinds = True, False, {"errors"}
        elif action == 6:
            args.png, args.html, args.open = False, True, False
        elif action == 7:
            args.clipboard, args.open = True, True
    else:
        png_kinds = None

    if args.pick:
        _pick_sources(args)

    if args.open_folder:
        output_dir, notes = _resolve_output(str(args.output) if args.output else None)
        for note in notes:
            print(f"[NOTE] {note}")
        opened, error = open_folder(output_dir)
        if opened:
            print(f"[OK] Opened advisor reports folder: {output_dir}")
        else:
            print(f"[NOTE] Could not open the folder automatically ({sanitize_text(error)}). "
                  f"Open it manually: {output_dir}")
        return 0

    if not (args.inventory or args.extraction or args.reconciliation or args.preliminary):
        parser.print_help()
        print(
            "\n[ERROR] No Data Factory outputs were provided. Run Document Inventory, "
            "Native Text Extraction or Registry Reconciliation first, then rerun this "
            "tool with the relevant --inventory/--extraction/--reconciliation folders.",
            file=sys.stderr,
        )
        return 2

    metrics = collect_sources(args)
    sections = build_sections(metrics, include_reviewed_summaries=args.include_reviewed_summaries)
    text_report = render_text_report(sections)

    output_dir, notes = _resolve_output(str(args.output) if args.output else None)
    warnings = list(notes)
    failures = 0

    if not args.no_terminal:
        print(text_report)

    if args.clipboard:
        method, error = copy_to_clipboard(text_report)
        if method:
            print(f"[OK] Sanitized summary copied to clipboard via {method}.")
        else:
            failures += 1
            message = "Clipboard copy failed; select and copy the terminal text instead."
            warnings.append(f"Clipboard error ({sanitize_text(error)}).")
            print(f"[WARN] {message}", file=sys.stderr)

    generated_html: Path | None = None
    if args.html is None or args.html:
        generated_html = render_html_report(sections, output_dir / "advisor_report.html")
        print(f"[OK] HTML report: {generated_html}")

    if args.png is None or args.png:
        png_files, png_warnings = render_png_reports(sections, output_dir, kinds=png_kinds)
        warnings.extend(png_warnings)
        if png_files:
            for png in png_files:
                print(f"[OK] PNG report: {png.name}")
        elif png_warnings:
            failures += 1
            for warning in png_warnings:
                print(f"[WARN] {warning}", file=sys.stderr)

    for warning in warnings:
        print(f"[NOTE] {warning}")

    if args.open:
        opened, error = open_folder(output_dir)
        if not opened:
            print(f"[NOTE] Could not open the folder automatically ({sanitize_text(error)}). "
                  f"Open it manually: {output_dir}")

    print(f"[DONE] Advisor reports written to: {output_dir}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
