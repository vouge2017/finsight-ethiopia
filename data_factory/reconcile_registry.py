#!/usr/bin/env python3
"""Read-only reconciliation of a preliminary document registry CSV against
actual files on disk and (optionally) the official DF-01 inventory output.

This tool:
- Validates the preliminary registry schema
- Resolves file paths relative to a selected root folder
- Recalculates SHA256 fingerprints and compares with registered values
- Identifies missing files and changed files
- Optionally cross-references the official DF-01 document_registry.csv
- Produces a reconciliation report

It never modifies source files, never deletes duplicates, and never promotes
preliminary document numbers into canonical IDs.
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

TOOL_VERSION = "0.1.0"

# Expected columns in the preliminary registry CSV (case-insensitive matching)
PRELIMINARY_COLUMNS = {
    "document_number": {"document_number", "document number", "doc_number", "document_number"},
    "file_name": {"file_name", "file name", "filename", "file_name"},
    "relative_path": {"relative_path", "relative path", "rel_path", "path"},
    "size_bytes": {"size_bytes", "size bytes", "size_bytes", "bytes"},
    "sha256": {"sha256", "sha_256", "hash", "checksum"},
}

# Optional columns
OPTIONAL_COLUMNS = {
    "size_mb": {"size_mb", "size mb", "size_mb"},
    "copy_status": {"copy_status", "copy status", "copy_status"},
    "preliminary_status": {"preliminary_status", "preliminary status", "status"},
    "last_modified": {"last_modified", "last modified", "modified"},
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_header(header: str) -> str:
    return header.strip().lower().replace(" ", "_")


def map_columns(fieldnames: list[str]) -> dict[str, str]:
    """Map normalized column names to actual CSV field names."""
    mapping: dict[str, str] = {}
    normalized_to_actual = {normalize_header(f): f for f in fieldnames}
    for canonical, variants in PRELIMINARY_COLUMNS.items():
        for variant in variants:
            nv = normalize_header(variant)
            if nv in normalized_to_actual:
                mapping[canonical] = normalized_to_actual[nv]
                break
    for canonical, variants in OPTIONAL_COLUMNS.items():
        for variant in variants:
            nv = normalize_header(variant)
            if nv in normalized_to_actual:
                mapping[canonical] = normalized_to_actual[nv]
                break
    return mapping


def read_preliminary_csv(path: Path) -> tuple[list[dict[str, Any]], dict[str, str], list[str]]:
    """Read and validate the preliminary registry CSV.

    Returns (rows, column_mapping, errors).
    """
    errors: list[str] = []
    if not path.exists():
        return [], {}, [f"Preliminary CSV not found: {path}"]
    if not path.is_file():
        return [], {}, [f"Preliminary CSV path is not a file: {path}"]

    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fieldnames = reader.fieldnames or []
        if not fieldnames:
            return [], {}, ["Preliminary CSV has no header row"]
        mapping = map_columns(fieldnames)
        missing_required = [c for c in PRELIMINARY_COLUMNS if c not in mapping]
        if missing_required:
            errors.append(f"Missing required columns: {', '.join(missing_required)}")
            errors.append(f"Found columns: {', '.join(fieldnames)}")
            return [], mapping, errors
        rows = list(reader)
    return rows, mapping, errors


def resolve_path(root: Path, relative_path: str) -> Path:
    """Resolve a relative path safely, preventing directory traversal."""
    # Only paths relative to the chosen collection root are accepted.
    clean = relative_path.replace("\\", "/").strip()
    if not clean or clean.startswith("/") or (len(clean) >= 2 and clean[1] == ":"):
        return root / "__INVALID_PATH__"
    candidate = (root / clean).resolve()
    # Ensure the resolved path is still within root
    try:
        candidate.relative_to(root)
    except ValueError:
        return root / "__INVALID_PATH__"
    return candidate


def reconcile(
    prelim_csv: Path,
    doc_root: Path,
    output_dir: Path,
    official_inventory_dir: Path | None = None,
) -> dict[str, Any]:
    """Perform the reconciliation and write the report."""
    root = doc_root.expanduser().resolve()
    out = output_dir.expanduser().resolve()

    if not root.exists() or not root.is_dir():
        raise ValueError(f"Document root folder does not exist: {root}")
    try:
        out.relative_to(root)
    except ValueError:
        pass
    else:
        raise ValueError("Choose a reconciliation output folder outside the document source tree")

    rows, mapping, errors = read_preliminary_csv(prelim_csv)
    if errors:
        raise ValueError("; ".join(errors))

    results: list[dict[str, Any]] = []
    missing_files: list[dict[str, str]] = []
    changed_files: list[dict[str, str]] = []
    matched_files: list[dict[str, str]] = []

    for row in rows:
        doc_num = row.get(mapping.get("document_number", ""), "")
        file_name = row.get(mapping.get("file_name", ""), "")
        rel_path = row.get(mapping.get("relative_path", ""), "")
        reg_sha = row.get(mapping.get("sha256", ""), "").strip().lower()
        reg_size = row.get(mapping.get("size_bytes", ""), "").strip()

        if not rel_path and file_name:
            rel_path = file_name

        resolved = resolve_path(root, rel_path)
        entry = {
            "document_number": doc_num,
            "file_name": file_name,
            "relative_path": rel_path,
            "registered_sha256": reg_sha,
            "registered_size_bytes": reg_size,
        }

        if not resolved.exists():
            entry["status"] = "MISSING"
            entry["actual_sha256"] = ""
            entry["actual_size_bytes"] = ""
            missing_files.append(entry)
        elif not resolved.is_file():
            entry["status"] = "NOT_A_FILE"
            entry["actual_sha256"] = ""
            entry["actual_size_bytes"] = ""
            missing_files.append(entry)
        else:
            actual_sha = sha256_file(resolved)
            actual_size = resolved.stat().st_size
            entry["actual_sha256"] = actual_sha
            entry["actual_size_bytes"] = str(actual_size)

            sha_match = (not reg_sha) or (actual_sha.lower() == reg_sha.lower())
            size_match = (not reg_size) or (actual_size == int(reg_size)) if reg_size.isdigit() else True

            if sha_match and size_match:
                entry["status"] = "MATCHED"
                matched_files.append(entry)
            else:
                entry["status"] = "CHANGED"
                entry["sha_match"] = str(sha_match)
                entry["size_match"] = str(size_match)
                changed_files.append(entry)
        results.append(entry)

    # Optionally cross-reference official DF-01 inventory
    official_matches: list[dict[str, str]] = []
    official_missing: list[dict[str, str]] = []
    if official_inventory_dir:
        inv_dir = official_inventory_dir.expanduser().resolve()
        registry_csv = inv_dir / "document_registry.csv"
        if registry_csv.exists():
            official_by_path: dict[str, dict[str, str]] = {}
            with registry_csv.open("r", encoding="utf-8-sig", newline="") as stream:
                reader = csv.DictReader(stream)
                for r in reader:
                    rp = r.get("relative_path", "")
                    if rp:
                        official_by_path[rp.replace("\\", "/").strip().lower()] = r
            for entry in results:
                rp = entry["relative_path"].replace("\\", "/").strip().lower()
                official = official_by_path.get(rp)
                if official is None:
                    entry["official_inventory_status"] = "NOT_FOUND"
                    official_missing.append(entry)
                else:
                    official_sha = official.get("sha256", "").strip().lower()
                    entry["official_inventory_status"] = "PATH_MATCH"
                    entry["official_sha256"] = official_sha
                    if official_sha and entry.get("actual_sha256") and official_sha != entry["actual_sha256"].lower():
                        entry["official_inventory_status"] = "HASH_MISMATCH"
                    else:
                        official_matches.append(entry)

    # Build summary
    summary = {
        "tool": "FinSight Registry Reconciliation",
        "tool_version": TOOL_VERSION,
        "run_at_utc": datetime.now(timezone.utc).isoformat(),
        "preliminary_csv": str(prelim_csv.resolve()),
        "document_root": str(root),
        "output_directory": str(out),
        "official_inventory_dir": str(official_inventory_dir.resolve()) if official_inventory_dir else None,
        "total_registered": len(results),
        "matched": len(matched_files),
        "changed": len(changed_files),
        "missing": len(missing_files),
        "official_inventory_matches": len(official_matches) if official_inventory_dir else 0,
        "official_inventory_not_found": len(official_missing) if official_inventory_dir else 0,
        "official_inventory_hash_mismatches": sum(1 for row in results if row.get("official_inventory_status") == "HASH_MISMATCH"),
        "important_note": (
            "Preliminary document numbers are NOT canonical IDs. "
            "This reconciliation is read-only and does not modify or delete any files. "
            "MATCHED means the file exists and its SHA256/size match the registration. "
            "CHANGED means the file exists but its content or size differs from registration. "
            "MISSING means the file was not found at the expected path."
        ),
    }

    # Write outputs
    out.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")

    # Full reconciliation report
    report_fields = [
        "document_number", "file_name", "relative_path", "status",
        "registered_sha256", "actual_sha256",
        "registered_size_bytes", "actual_size_bytes",
        "sha_match", "size_match", "official_inventory_status", "official_sha256",
    ]
    report_path = out / f"reconciliation_report_{timestamp}.csv"
    with report_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=report_fields, extrasaction="ignore")
        writer.writeheader()
        for entry in results:
            writer.writerow(entry)

    # Summary JSON
    summary_path = out / f"reconciliation_summary_{timestamp}.json"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # Missing files CSV
    if missing_files:
        missing_path = out / f"reconciliation_missing_{timestamp}.csv"
        with missing_path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=["document_number", "file_name", "relative_path"], extrasaction="ignore")
            writer.writeheader()
            for entry in missing_files:
                writer.writerow(entry)

    # Changed files CSV
    if changed_files:
        changed_path = out / f"reconciliation_changed_{timestamp}.csv"
        with changed_path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=["document_number", "file_name", "relative_path", "registered_sha256", "actual_sha256"], extrasaction="ignore")
            writer.writeheader()
            for entry in changed_files:
                writer.writerow(entry)

    summary["report_path"] = str(report_path)
    summary["summary_path"] = str(summary_path)
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Reconcile a preliminary document registry CSV against files on disk."
    )
    parser.add_argument("--pick", action="store_true", help="Open Windows file/folder pickers for required paths")
    parser.add_argument("--preliminary", type=Path,
                        help="Path to the preliminary registry CSV (e.g. FinSight_Document_List.csv)")
    parser.add_argument("--input", "--documents", dest="documents", type=Path,
                        help="Root folder containing the actual PDF documents; --documents remains a backwards-compatible alias")
    parser.add_argument("--output", type=Path,
                        help="Output folder for reconciliation reports (must be separate from documents)")
    parser.add_argument("--inventory", type=Path, default=None,
                        help="Optional: official DF-01 inventory output folder to cross-reference")
    args = parser.parse_args(argv)

    try:
        preliminary, documents, output, inventory = args.preliminary, args.documents, args.output, args.inventory
        if args.pick or not (preliminary and documents and output):
            import tkinter as tk
            from tkinter import filedialog, messagebox
            root = tk.Tk()
            root.withdraw()
            picked = filedialog.askopenfilename(title="Select FinSight_Document_List.csv", filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]) if preliminary is None else str(preliminary)
            if not picked:
                print("Cancelled: no preliminary registry selected.")
                root.destroy()
                return 2
            preliminary = Path(picked)
            picked = filedialog.askdirectory(title="Select folder containing the registered documents") if documents is None else str(documents)
            if not picked:
                print("Cancelled: no document folder selected.")
                root.destroy()
                return 2
            documents = Path(picked)
            if inventory is None and messagebox.askyesno("Official inventory", "Compare with an existing official DF-01 inventory?"):
                picked = filedialog.askdirectory(title="Select official DF-01 output folder")
                inventory = Path(picked) if picked else None
            picked = filedialog.askdirectory(title="Select a separate folder for reconciliation reports", mustexist=False) if output is None else str(output)
            if not picked:
                print("Cancelled: no report folder selected.")
                root.destroy()
                return 2
            output = Path(picked)
            root.destroy()
        summary = reconcile(preliminary, documents, output, inventory)
        print(json.dumps(summary, indent=2))
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
