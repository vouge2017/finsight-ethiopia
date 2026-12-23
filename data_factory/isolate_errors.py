#!/usr/bin/env python3
"""Summarize encrypted PDFs and page-level extraction errors for manual review.

Reads existing DF-02 per-document JSON outputs; never retries passwords, edits source
PDFs, runs OCR, or stops when one malformed output is encountered.
"""
from __future__ import annotations
import argparse, json, csv
from pathlib import Path
from typing import Any


def inspect(extraction_dir: Path) -> dict[str, Any]:
    docs = extraction_dir / "documents" if (extraction_dir / "documents").is_dir() else extraction_dir
    findings, errors = [], []
    for path in sorted(docs.glob("*.json")):
        try:
            obj = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(obj, dict): raise ValueError("document output is not a JSON object")
            status = obj.get("status")
            page_errors = [p for p in obj.get("pages", []) if isinstance(p, dict) and p.get("page_error")]
            if status == "encrypted" or page_errors:
                findings.append({"document_id": obj.get("document_id", ""), "relative_path": obj.get("relative_path", ""),
                    "status": status or "unknown", "page_error_count": len(page_errors),
                    "page_error_numbers": ",".join(str(p.get("pdf_page")) for p in page_errors),
                    "details": "; ".join(str(e) for e in obj.get("errors", []))})
        except Exception as exc:
            errors.append({"output_file": path.name, "error": f"{type(exc).__name__}: {exc}"})
    return {"documents_reviewed": len(list(docs.glob("*.json"))), "isolated_documents": len(findings),
            "encrypted_documents": sum(r["status"] == "encrypted" for r in findings),
            "documents_with_page_errors": sum(r["page_error_count"] > 0 for r in findings),
            "manual_review_required": True, "findings": findings, "malformed_outputs": errors}


def run(source: Path, output: Path) -> dict[str, Any]:
    if not source.is_dir(): raise ValueError(f"Extraction output folder not found: {source}")
    result = inspect(source); output.mkdir(parents=True, exist_ok=True)
    (output / "isolated_error_summary.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    with (output / "isolated_error_review.csv").open("w", newline="", encoding="utf-8-sig") as f:
        fields = ["document_id", "relative_path", "status", "page_error_count", "page_error_numbers", "details"]
        writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(result["findings"])
    return result


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, required=True, help="DF-02 extraction output folder")
    p.add_argument("--output", type=Path, required=True, help="Review summary output folder")
    a = p.parse_args()
    try:
        result = run(a.input, a.output)
        print(f"Reviewed {result['documents_reviewed']} outputs; isolated {result['isolated_documents']} documents ({result['encrypted_documents']} encrypted, {result['documents_with_page_errors']} with page errors); {len(result['malformed_outputs'])} malformed output(s).")
    except Exception as exc: p.error(str(exc))

if __name__ == "__main__": main()
