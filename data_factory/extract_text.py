#!/usr/bin/env python3
"""Non-destructive, resumable native-text extraction for local PDFs (DF-02).

This produces candidate page text, not financial observations. No OCR, model,
network access, source mutation, or publication into the canonical dataset occurs.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import logging
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover - exercised by CLI guidance
    PdfReader = None

TOOL_VERSION = "0.1.0"
SECTION_PATTERNS = (
    ("statement_of_financial_position", r"statement of (financial position|assets and liabilities)|balance sheet"),
    ("statement_of_profit_or_loss", r"statement of (profit or loss|comprehensive income)|income statement"),
    ("statement_of_cash_flows", r"statement of cash flows|cash flow statement"),
    ("notes_to_accounts", r"notes to the (financial statements|accounts)|notes forming part"),
    ("management_commentary", r"management discussion|management commentary|chairman'?s? statement|chief executive|ceo'?s? report"),
    ("operational_performance", r"operational (performance|highlights)|branch network|digital banking|customer base|key performance indicators"),
)
PRINTED_PAGE_PATTERNS = (
    re.compile(r"(?im)^\s*(?:page|p\.)\s*(\d{1,4})\s*$"),
    re.compile(r"(?im)^\s*(\d{1,4})\s*/\s*\d{1,4}\s*$"),
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def output_name(checksum: str, relative_path: str) -> str:
    """Keep duplicate-content files distinct while retaining stable names per path."""
    path_key = hashlib.sha256(relative_path.encode("utf-8")).hexdigest()[:12]
    return f"{checksum}_{path_key}.json"


def printed_page_candidate(text: str) -> dict[str, Any] | None:
    """Return only an explicitly labelled footer candidate; never infer from PDF index."""
    tail = "\n".join(text.splitlines()[-8:])
    for pattern in PRINTED_PAGE_PATTERNS:
        matches = list(pattern.finditer(tail))
        if matches:
            return {"value": matches[-1].group(1), "method": "explicit_footer_pattern", "confidence": "candidate_unverified"}
    return None


def detect_sections(text: str) -> list[str]:
    sample = text[:12000].casefold()
    return [name for name, pattern in SECTION_PATTERNS if re.search(pattern, sample)]


def classify_quality(pages: list[dict[str, Any]]) -> str:
    nonempty = sum(bool(p["text"].strip()) for p in pages)
    if not pages:
        return "empty_or_unreadable"
    if nonempty == 0:
        return "no_native_text_ocr_candidate"
    if nonempty < len(pages):
        return "mixed_native_text_and_no_text_pages"
    return "native_text_on_all_pages"


def extract_document(path: Path, root: Path, document_id: str | None = None) -> dict[str, Any]:
    checksum = sha256_file(path)
    doc_id = document_id or f"sha256:{checksum}"
    base: dict[str, Any] = {
        "schema_version": "1.0", "document_id": doc_id, "sha256": checksum,
        "original_filename": path.name, "relative_path": path.relative_to(root).as_posix(),
        "extracted_at_utc": datetime.now(timezone.utc).isoformat(),
        "extraction_method": "pypdf_native_text", "status": "candidate_text_only",
        "ocr_performed": False, "pages": [], "errors": [],
    }
    try:
        if PdfReader is None:
            raise RuntimeError("pypdf is unavailable; install data_factory/requirements.txt")
        reader = PdfReader(str(path), strict=False)
        if reader.is_encrypted:
            base["status"] = "encrypted"
            base["errors"].append("Password-protected PDF; no password was attempted")
            base["page_count"] = None
            base["quality_assessment"] = "not_assessed_encrypted"
            return base
        base["page_count"] = len(reader.pages)
        for index, page in enumerate(reader.pages, start=1):
            try:
                text = page.extract_text(extraction_mode="layout") or ""
                error = None
            except Exception as exc:  # One bad page must not stop the document/batch.
                text = ""
                error = f"{type(exc).__name__}: {exc}"
            page_text = text.replace("\x00", "")
            page_entry = {
                "pdf_page": index, "printed_page_candidate": printed_page_candidate(page_text),
                "section_candidates": detect_sections(page_text), "text": page_text,
                "character_count": len(page_text), "native_text_available": bool(page_text.strip()),
                "page_error": error,
            }
            base["pages"].append(page_entry)
            if error:
                base["errors"].append(f"PDF page {index}: {error}")
        base["quality_assessment"] = classify_quality(base["pages"])
        base["total_text_characters"] = sum(p["character_count"] for p in base["pages"])
        base["status"] = "extracted_with_page_errors" if base["errors"] else "extracted"
    except Exception as exc:
        base["status"] = "extraction_error"
        base["page_count"] = None
        base["quality_assessment"] = "not_assessed_error"
        base["errors"].append(f"{type(exc).__name__}: {exc}")
    return base


def atomic_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False, suffix=".tmp") as stream:
        temp = Path(stream.name)
        json.dump(payload, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    temp.replace(path)


def write_errors(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as stream:
        writer = csv.DictWriter(stream, fieldnames=["relative_path", "document_id", "status", "details"])
        writer.writeheader()
        writer.writerows(rows)


def run(input_dir: Path, output_dir: Path, resume: bool = False, registry_path: Path | None = None) -> dict[str, Any]:
    root = input_dir.expanduser().resolve()
    out = output_dir.expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Input folder does not exist or is not a directory: {root}")
    if out == root or root in out.parents:
        raise ValueError("Choose an output folder outside the source folder")
    if out.exists() and any(out.iterdir()) and not resume:
        raise ValueError("Output folder is not empty; choose a new folder or pass --resume to continue this extraction")
    out.mkdir(parents=True, exist_ok=True)
    docs_dir = out / "documents"
    docs_dir.mkdir(exist_ok=True)
    registry: dict[str, dict[str, Any]] = {}
    if registry_path:
        data = json.loads(registry_path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError("Inventory registry JSON must contain a list of document records")
        for row in data:
            rel = row.get("relative_path")
            if rel:
                registry[Path(rel).as_posix()] = row
    pdfs = sorted((p for p in root.rglob("*") if p.is_file() and p.suffix.casefold() == ".pdf"), key=lambda p: p.relative_to(root).as_posix().casefold())
    errors: list[dict[str, str]] = []
    statuses: dict[str, int] = {}
    extracted = skipped = 0
    log_path = out / "extraction.log"
    logger = logging.getLogger(f"finsight.df02.{out}")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()
    handler = logging.FileHandler(log_path, mode="a" if resume else "w", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    try:
        total_pdfs = len(pdfs)
        for index, path in enumerate(pdfs, start=1):
            rel = path.relative_to(root).as_posix()
            print(f"[{index}/{total_pdfs}] Extract: {rel}", flush=True)
            try:
                checksum = sha256_file(path)
                doc_key = registry.get(rel, {}).get("document_id") or f"sha256:{checksum}"
                target = docs_dir / output_name(checksum, rel)
                if resume and target.exists():
                    try:
                        prior = json.loads(target.read_text(encoding="utf-8"))
                        if prior.get("sha256") == checksum and prior.get("relative_path") == rel:
                            skipped += 1
                            prior_status = prior.get("status", "unknown")
                            statuses[prior_status] = statuses.get(prior_status, 0) + 1
                            if prior.get("errors"):
                                errors.append({"relative_path": rel, "document_id": doc_key, "status": prior_status, "details": " | ".join(prior["errors"])})
                            logger.info("resume_skip %s %s", doc_key, rel)
                            continue
                    except (OSError, json.JSONDecodeError):
                        pass
                payload = extract_document(path, root, doc_key)
                atomic_json(target, payload)
                extracted += 1
                statuses[payload["status"]] = statuses.get(payload["status"], 0) + 1
                logger.info("%s %s pages=%s chars=%s quality=%s", payload["status"], doc_key, payload.get("page_count"), payload.get("total_text_characters", 0), payload.get("quality_assessment"))
                if payload["errors"]:
                    errors.append({"relative_path": rel, "document_id": doc_key, "status": payload["status"], "details": " | ".join(payload["errors"])})
            except Exception as exc:  # Keep processing remaining PDFs.
                msg = f"{type(exc).__name__}: {exc}"
                logger.exception("batch_error %s", rel)
                errors.append({"relative_path": rel, "document_id": "", "status": "batch_error", "details": msg})
        summary = {
            "tool": "FinSight DF-02 native PDF text extraction", "tool_version": TOOL_VERSION,
            "run_at_utc": datetime.now(timezone.utc).isoformat(), "input_directory": str(root),
            "output_directory": str(out), "pdf_files_found": len(pdfs), "documents_extracted_this_run": extracted,
            "documents_skipped_on_resume": skipped, "document_status_counts_this_run": statuses,
            "error_documents_this_run": len(errors), "ocr_performed": False,
            "important_note": "Page text is an unreviewed extraction candidate. Printed-page values and statement sections are heuristics/candidates. No financial values were extracted, verified, or published.",
        }
        atomic_json(out / "extraction_summary.json", summary)
        write_errors(out / "extraction_errors.csv", errors)
        logger.info("run_complete %s", json.dumps(summary, ensure_ascii=False))
        return summary
    finally:
        logger.removeHandler(handler)
        handler.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Extract native PDF text into page-mapped candidate files; no OCR or financial extraction.")
    parser.add_argument("--input", type=Path, help="Source folder containing PDFs; omitted to open a folder picker")
    parser.add_argument("--output", type=Path, help="New output folder outside the source collection; omitted to open a folder picker")
    parser.add_argument("--registry", type=Path, help="Optional DF-01 document_registry.json to preserve stable document IDs")
    parser.add_argument("--resume", action="store_true", help="Continue an existing output folder, skipping outputs whose SHA-256 still matches")
    args = parser.parse_args(argv)
    if PdfReader is None:
        print("Missing dependency: pypdf. Run the Windows launcher or install data_factory/requirements.txt.", file=sys.stderr)
        return 2
    try:
        from inventory import choose_folder
        input_dir = args.input or choose_folder("Select folder containing annual reports")
        if not input_dir:
            print("Cancelled: no source folder selected.")
            return 1
        output_dir = args.output or choose_folder("Select a new, separate output folder for extracted text")
        if not output_dir:
            print("Cancelled: no output folder selected.")
            return 1
        summary = run(input_dir, output_dir, args.resume, args.registry)
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0 if not summary["error_documents_this_run"] else 1
    except Exception as exc:
        print(f"Extraction failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
