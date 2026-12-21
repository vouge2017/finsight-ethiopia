#!/usr/bin/env python3
"""Local, non-destructive inventory for PDF source collections.

This tool inventories files only. It does not perform OCR, financial extraction,
source verification, or modify input documents.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import logging
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover - exercised by install guidance
    PdfReader = None

# Parser diagnostics are captured per-file in inventory_errors.csv instead of
# flooding the console during large collections.
logging.getLogger("pypdf").setLevel(logging.CRITICAL)

TOOL_VERSION = "0.1.0"
PDF_EXTENSIONS = {".pdf"}
YEAR_RE = re.compile(r"(?<!\d)(20\d{2})\s*[/_.-]\s*(?:(20)?(\d{2}))(?!\d)", re.I)


def load_aliases(path: Path | None) -> dict[str, list[str]]:
    if path is None or not path.exists():
        return {}
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("Alias file must be a JSON object of institution names to alias lists")
    aliases: dict[str, list[str]] = {}
    for institution, values in payload.items():
        if isinstance(values, str):
            values = [values]
        if not isinstance(values, list):
            raise ValueError(f"Aliases for {institution!r} must be a list")
        aliases[str(institution)] = [str(v) for v in values if str(v).strip()]
    return aliases


def candidate_institutions(filename: str, aliases: dict[str, list[str]]) -> list[str]:
    haystack = re.sub(r"[^a-z0-9]+", " ", filename.casefold()).strip()
    matches: list[tuple[int, str]] = []
    for institution, names in aliases.items():
        candidates = [institution, *names]
        if any(re.search(r"(?<![a-z0-9])" + re.escape(re.sub(r"[^a-z0-9]+", " ", a.casefold()).strip()) + r"(?![a-z0-9])", haystack) for a in candidates if a.strip()):
            matches.append((max((len(a) for a in candidates), default=0), institution))
    if not matches:
        return []
    best = max(length for length, _ in matches)
    return sorted({institution for length, institution in matches if length == best})


def candidate_years(filename: str) -> list[str]:
    found: set[str] = set()
    for match in YEAR_RE.finditer(filename):
        start = int(match.group(1))
        end = int(str(start // 100) + match.group(3)) if match.group(2) else int(match.group(3))
        # Ethiopian fiscal labels used in file names generally have 20xx/yy.
        if match.group(2):
            label = f"{start}/{match.group(3)}"
        elif end - start == 1:
            label = f"{start}/{match.group(3)}"
        elif start // 100 == end // 100 and start < end:
            label = f"{start}/{match.group(3)}"
        else:
            # A full-year pair that is not adjacent is retained as a raw candidate,
            # but surfaced for review rather than normalized into an FY.
            label = f"{start}/{end}"
        found.add(label)
    return sorted(found)


def read_manifest(path: Path | None) -> dict[str, dict[str, str]]:
    if path is None:
        return {}
    result: dict[str, dict[str, str]] = {}
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        file_fields = [f for f in (reader.fieldnames or []) if f.strip().casefold() in {"filename", "file_name", "original_filename", "local_filename"}]
        if not file_fields:
            raise ValueError("Manifest needs an explicit filename, file_name, original_filename, or local_filename column; title similarity is not used")
        for row in reader:
            raw = next((row.get(f, "") for f in file_fields if row.get(f, "").strip()), "")
            if raw:
                result[Path(raw.strip().replace("\\", "/")).name.casefold()] = {str(k): str(v or "").strip() for k, v in row.items() if k}
    return result


def inspect_pdf(path: Path) -> dict[str, Any]:
    result: dict[str, Any] = {
        "pdf_status": "unreadable", "encrypted": False, "page_count": None,
        "pages_with_text": None, "pages_without_text": None, "pages_likely_ocr": [],
        "ocr_assessment": "unknown", "pdf_header_valid": False, "error": ""
    }
    try:
        with path.open("rb") as stream:
            header = stream.read(1024)
        result["pdf_header_valid"] = b"%PDF-" in header
        if not result["pdf_header_valid"]:
            result["pdf_status"] = "invalid_header"
            result["error"] = "PDF header marker not found in first 1024 bytes"
            return result
        if PdfReader is None:
            result["pdf_status"] = "parser_unavailable"
            result["error"] = "Install dependencies with requirements.txt (pypdf is required)"
            return result
        reader = PdfReader(str(path), strict=False)
        if reader.is_encrypted:
            result["encrypted"] = True
            result["pdf_status"] = "encrypted"
            result["error"] = "Password-protected PDF; page details not inspected"
            return result
        pages = reader.pages
        result["page_count"] = len(pages)
        text_pages = 0
        pages_likely_ocr = []
        for page_number, page in enumerate(pages, start=1):
            try:
                has_text = bool((page.extract_text() or "").strip())
            except Exception:
                has_text = False
            if has_text:
                text_pages += 1
            else:
                pages_likely_ocr.append(page_number)
        result["pages_with_text"] = text_pages
        result["pages_without_text"] = len(pages) - text_pages
        result["pages_likely_ocr"] = pages_likely_ocr
        if not pages:
            result["ocr_assessment"] = "empty_pdf"
        elif text_pages == 0:
            result["ocr_assessment"] = "likely_ocr_required_all_pages"
        elif text_pages < len(pages):
            result["ocr_assessment"] = "likely_ocr_required_some_pages"
        else:
            result["ocr_assessment"] = "native_text_available"
        result["pdf_status"] = "valid"
    except Exception as exc:  # Continue the batch; capture exception per file.
        result["pdf_status"] = "parse_error"
        result["error"] = f"{type(exc).__name__}: {exc}"
    return result


def inspect_file(path: Path, root: Path, aliases: dict[str, list[str]], manifest: dict[str, dict[str, str]]) -> dict[str, Any]:
    relative = path.relative_to(root).as_posix()
    digest = hashlib.sha256()
    try:
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        checksum = digest.hexdigest()
        size = path.stat().st_size
    except OSError as exc:
        checksum = ""
        size = None
        file_error = f"{type(exc).__name__}: {exc}"
    else:
        file_error = ""
    institutions = candidate_institutions(path.name, aliases)
    years = candidate_years(path.name)
    manifest_row = manifest.get(path.name.casefold(), {})
    manifest_lower = {str(k).casefold(): str(v) for k, v in manifest_row.items()}
    row: dict[str, Any] = {
        "document_id": f"sha256:{checksum}" if checksum else "",
        "original_filename": path.name,
        "relative_path": relative,
        "file_size_bytes": size,
        "sha256": checksum,
        "institution_candidates": institutions,
        "institution_match_status": "single_filename_candidate" if len(institutions) == 1 else ("ambiguous_filename_candidates" if institutions else "unresolved"),
        "fiscal_year_candidates": years,
        "fiscal_year_match_status": "single_filename_candidate" if len(years) == 1 else ("ambiguous_filename_candidates" if years else "unresolved"),
        "manifest_match": path.name.casefold() in manifest,
        "manifest_institution": manifest_lower.get("institution", manifest_lower.get("name", "")),
        "manifest_fiscal_year": manifest_lower.get("fiscal_year", manifest_lower.get("year", "")),
        "source_url": manifest_lower.get("source_url", manifest_lower.get("url", "")),
        "source_status": manifest_lower.get("source_status", ""),
        "manifest_record": manifest_row,
        "extraction_status": "not_started",
        "inventory_error": file_error,
    }
    if path.suffix.casefold() in PDF_EXTENSIONS and size is not None:
        row.update(inspect_pdf(path))
    elif path.suffix.casefold() in PDF_EXTENSIONS:
        row.update({"pdf_status": "file_read_error", "encrypted": False, "page_count": None,
                    "pages_with_text": None, "pages_without_text": None, "pages_likely_ocr": [],
                    "ocr_assessment": "unknown", "pdf_header_valid": False,
                    "error": file_error})
    else:
        row.update({"pdf_status": "not_pdf", "encrypted": False, "page_count": None,
                    "pages_with_text": None, "pages_without_text": None, "pages_likely_ocr": [],
                    "ocr_assessment": "not_applicable", "pdf_header_valid": False,
                    "error": ""})
    return row


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            cooked = dict(row)
            for key, value in cooked.items():
                if isinstance(value, (list, dict)):
                    cooked[key] = json.dumps(value, ensure_ascii=False, sort_keys=True)
            writer.writerow(cooked)


def build_coverage(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    counts: Counter[tuple[str, str, str]] = Counter()
    for row in rows:
        insts = row.get("institution_candidates") or []
        years = row.get("fiscal_year_candidates") or []
        inst = insts[0] if len(insts) == 1 else "UNRESOLVED"
        year = years[0] if len(years) == 1 else "UNRESOLVED"
        state = "provisional_single_match" if inst != "UNRESOLVED" and year != "UNRESOLVED" else "needs_review"
        counts[(inst, year, state)] += 1
    return [{"institution_candidate": i, "fiscal_year_candidate": y, "classification_status": s, "document_count": n}
            for (i, y, s), n in sorted(counts.items())]


def build_outputs(input_dir: Path, output_dir: Path, alias_path: Path | None = None, manifest_path: Path | None = None, overwrite: bool = False) -> dict[str, Any]:
    root = input_dir.expanduser().resolve()
    out = output_dir.expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise ValueError(f"Input folder does not exist or is not a directory: {root}")
    if out == root or root in out.parents:
        raise ValueError("Choose an output folder outside the scanned input folder to avoid inventorying generated output")
    expected_outputs = ("document_registry.csv", "document_registry.json", "coverage_matrix.csv", "exact_duplicates.csv", "inventory_errors.csv", "inventory_summary.json")
    existing = [name for name in expected_outputs if (out / name).exists()]
    if existing and not overwrite:
        raise ValueError(f"Existing inventory outputs will not be overwritten: {', '.join(existing)}. Choose a new output folder or pass --overwrite after reviewing the files.")
    aliases = load_aliases(alias_path)
    manifest = read_manifest(manifest_path)
    paths = sorted((p for p in root.rglob("*") if p.is_file()), key=lambda p: p.relative_to(root).as_posix().casefold())
    rows = []
    total_files = len(paths)
    for index, path in enumerate(paths, start=1):
        print(f"[{index}/{total_files}] Inventory: {path.relative_to(root)}", flush=True)
        rows.append(inspect_file(path, root, aliases, manifest))
    hash_paths: dict[str, list[str]] = defaultdict(list)
    for row in rows:
        if row["sha256"]:
            hash_paths[row["sha256"]].append(row["relative_path"])
    duplicate_rows = []
    for checksum, names in sorted(hash_paths.items()):
        if len(names) > 1:
            for name in sorted(names):
                duplicate_rows.append({"sha256": checksum, "relative_path": name, "duplicate_count": len(names), "duplicate_paths": names})
    errors = []
    for row in rows:
        if row["inventory_error"] or row["pdf_status"] not in {"valid", "not_pdf"}:
            errors.append({"relative_path": row["relative_path"], "issue_type": row["pdf_status"] if not row["inventory_error"] else "file_read_error", "details": row["inventory_error"] or row["error"]})
        if row["institution_match_status"] != "single_filename_candidate" or row["fiscal_year_match_status"] != "single_filename_candidate":
            errors.append({"relative_path": row["relative_path"], "issue_type": "classification_review", "details": f"Institution={row['institution_candidates'] or 'unresolved'}; fiscal_year={row['fiscal_year_candidates'] or 'unresolved'}"})
    if manifest_path:
        matched = {Path(r["relative_path"]).name.casefold() for r in rows}
        for name in sorted(set(manifest) - matched):
            errors.append({"relative_path": name, "issue_type": "manifest_file_not_found", "details": "Explicit manifest filename did not match a scanned basename"})
    summary = {
        "tool": "FinSight PDF Inventory", "tool_version": TOOL_VERSION,
        "run_at_utc": datetime.now(timezone.utc).isoformat(),
        "input_directory": str(root), "output_directory": str(out),
        "manifest_path": str(manifest_path.resolve()) if manifest_path else None,
        "documents_total": len(rows), "pdf_files": sum(r["pdf_status"] != "not_pdf" for r in rows),
        "valid_pdfs": sum(r["pdf_status"] == "valid" for r in rows),
        "invalid_or_unreadable_pdfs": sum(r["pdf_status"] in {"invalid_header", "parse_error", "parser_unavailable", "file_read_error"} for r in rows),
        "encrypted_pdfs": sum(r["pdf_status"] == "encrypted" for r in rows),
        "exact_duplicate_files": len(duplicate_rows),
        "ocr_likely_all_pages": sum(r["ocr_assessment"] == "likely_ocr_required_all_pages" for r in rows),
        "ocr_likely_some_pages": sum(r["ocr_assessment"] == "likely_ocr_required_some_pages" for r in rows),
        "documents_needing_classification_review": sum(r["institution_match_status"] != "single_filename_candidate" or r["fiscal_year_match_status"] != "single_filename_candidate" for r in rows),
        "inventory_issue_count": len(errors),
        "important_note": "Institution/year matches are filename candidates, not verified document identity. OCR is estimated only and was not run. Inventory is not financial extraction or approval."
    }
    out.mkdir(parents=True, exist_ok=True)
    fields = ["document_id", "original_filename", "relative_path", "file_size_bytes", "sha256", "pdf_status", "pdf_header_valid", "encrypted", "page_count", "pages_with_text", "pages_without_text", "pages_likely_ocr", "ocr_assessment", "institution_candidates", "institution_match_status", "fiscal_year_candidates", "fiscal_year_match_status", "manifest_match", "manifest_institution", "manifest_fiscal_year", "source_url", "source_status", "manifest_record", "extraction_status", "inventory_error", "error"]
    write_csv(out / "document_registry.csv", rows, fields)
    write_csv(out / "coverage_matrix.csv", build_coverage(rows), ["institution_candidate", "fiscal_year_candidate", "classification_status", "document_count"])
    write_csv(out / "exact_duplicates.csv", duplicate_rows, ["sha256", "relative_path", "duplicate_count", "duplicate_paths"])
    write_csv(out / "inventory_errors.csv", errors, ["relative_path", "issue_type", "details"])
    (out / "document_registry.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "inventory_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def choose_folder(title: str) -> Path | None:
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
        folder = filedialog.askdirectory(title=title, mustexist=True)
        root.destroy()
        return Path(folder) if folder else None
    except Exception as exc:
        raise RuntimeError(f"Folder picker unavailable ({exc}); pass --input and --output") from exc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Non-destructive local PDF inventory; does not extract financial data or run OCR.")
    parser.add_argument("--input", type=Path, help="Root source folder (recursive). If omitted, opens a folder picker.")
    parser.add_argument("--output", type=Path, help="Output folder outside input. If omitted, choose one with a folder picker.")
    parser.add_argument("--manifest", type=Path, help="Optional CSV with an explicit filename/local_filename column for exact matching.")
    parser.add_argument("--aliases", type=Path, default=Path(__file__).with_name("institution_aliases.json"), help="Optional institution alias JSON.")
    parser.add_argument("--overwrite", action="store_true", help="Replace the known inventory outputs in the selected output folder after reviewing them.")
    args = parser.parse_args(argv)
    if PdfReader is None:
        print("Missing dependency: pypdf. Run the Windows launcher or install data_factory/requirements.txt.", file=sys.stderr)
        return 2
    try:
        input_dir = args.input or choose_folder("Select folder containing annual reports")
        if not input_dir:
            print("Cancelled: no input folder selected.")
            return 1
        if args.output:
            output_dir = args.output
        else:
            output_dir = choose_folder("Select a separate output folder for inventory results")
            if not output_dir:
                print("Cancelled: no output folder selected.")
                return 1
        summary = build_outputs(input_dir, output_dir, args.aliases, args.manifest, overwrite=args.overwrite)
        print(json.dumps(summary, indent=2))
        print(f"\nInventory written to: {Path(output_dir).resolve()}")
        return 0
    except Exception as exc:
        print(f"Inventory failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
