#!/usr/bin/env python3
"""Normalize EXT-002 JSON into structured, explicitly unverified review candidates."""
from __future__ import annotations
import argparse, json, re, csv, hashlib
from pathlib import Path
from typing import Any
try:
    from .line_item_matcher import match_line_item
except ImportError:  # direct script execution from this directory
    from line_item_matcher import match_line_item

BS = re.compile(r"assets|liabilit|equity|cash and cash equivalents|deposits", re.I)
PL = re.compile(r"income|revenue|expense|profit|loss|interest|operating", re.I)
CF = re.compile(r"cash flow|cash generated|operating activities|investing activities|financing activities", re.I)
YEAR = re.compile(r"(?P<year>20\d{2})(?:\s*[/\-]\s*(?P<next>\d{2,4}))?(?P<restated>\s*\(?\s*restated\s*\)?)?", re.I)


def normalize_header(header: Any) -> dict[str, Any]:
    raw = str(header or "").strip()
    match = YEAR.search(raw)
    if not match:
        return {"raw": raw or None, "fiscal_year": None, "restated": False, "normalized": raw or None}
    year = int(match.group("year"))
    nxt = match.group("next")
    end = int(("20" + nxt) if nxt and len(nxt) == 2 else nxt) if nxt else None
    restated = bool(match.group("restated"))
    label = f"{year}/{str(end)[-2:]}" if end else str(year)
    if restated: label += " Restated"
    return {"raw": raw, "fiscal_year": year, "fiscal_year_end": end, "restated": restated, "normalized": label}


def classify_statement(payload: dict[str, Any]) -> tuple[str, str]:
    explicit = str(payload.get("statement_type") or "").casefold()
    if any(token in explicit for token in ("cash", "flow")): return "cash_flow", "explicit_metadata"
    if any(token in explicit for token in ("income", "profit", "loss")): return "income_statement", "explicit_metadata"
    if any(token in explicit for token in ("balance", "position")): return "balance_sheet", "explicit_metadata"
    text = " ".join(" ".join(str(c.get(k) or "") for k in ("row_label_verbatim", "column_heading_verbatim")) for c in payload.get("candidates", []))
    scores = {"balance_sheet": len(BS.findall(text)), "income_statement": len(PL.findall(text)), "cash_flow": len(CF.findall(text))}
    winner = max(scores, key=scores.get)
    return (winner, "keyword_candidate") if scores[winner] else ("unclassified", "insufficient_evidence")


def unit_scale(payload: dict[str, Any]) -> dict[str, Any]:
    vals = {c.get("unit_multiplier") for c in payload.get("candidates", []) if c.get("unit_multiplier") is not None}
    vals.discard(None)
    factors = list(vals)
    if len(factors) == 1:
        factor = float(factors[0]); label = {1.0: "ETB", 1000.0: "ETB Thousands", 1000000.0: "ETB Millions"}.get(factor, f"ETB scale x{factor:g}")
        return {"label": label, "multiplier": factor, "status": "candidate_from_extractor_metadata"}
    return {"label": None, "multiplier": None, "status": "missing_or_conflicting_unit_scale"}


def normalize_payload(payload: dict[str, Any], source_file: str = "", source_sha256: str | None = None) -> dict[str, Any]:
    statement, method = classify_statement(payload)
    candidates=[]
    for cell in payload.get("candidates", []):
        match=match_line_item(cell.get("row_label_verbatim"))
        candidates.append({**cell, "normalized_period": normalize_header(cell.get("column_heading_verbatim")), "statement_type_candidate": statement, **match})
    return {"schema_version":"1.0", "source_candidate_file":source_file, "source_document_id":payload.get("source_document_id"), "source_sha256":source_sha256 or payload.get("source_sha256"),
      "source_pdf_name":payload.get("source_pdf_name"), "source_relative_path":payload.get("source_relative_path"), "statement_type_candidate":statement, "classification_method":method,
      "unit_scale":unit_scale(payload), "review_status":"candidate_not_verified", "candidates":candidates,
      "important_note":"Normalization and statement classification are review aids only. Verify source pages, fiscal period, statement basis, restatements, and unit scale before use; no canonical dataset is modified."}


def run(input_dir: Path, output_dir: Path, pdf_root: Path | None = None) -> dict[str, int]:
    if not input_dir.is_dir(): raise ValueError(f"Input directory not found: {input_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)
    files=sorted(input_dir.rglob("table_candidates_*.json"))
    done=0; errors=[]; review_rows=[]
    for path in files:
        try:
            payload=json.loads(path.read_text(encoding="utf-8"))
            digest=payload.get("source_sha256")
            if not digest and pdf_root is not None and payload.get("source_relative_path"):
                source=(pdf_root/str(payload["source_relative_path"])).resolve()
                source.relative_to(pdf_root.resolve())
                if source.is_file():
                    h=hashlib.sha256()
                    with source.open("rb") as stream:
                        for chunk in iter(lambda:stream.read(1024*1024),b""): h.update(chunk)
                    digest=h.hexdigest()
            result=normalize_payload(payload, path.name, digest)
            target=output_dir / f"normalized_{path.stem}.json"
            target.write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
            for cell in result["candidates"]:
                review_rows.append({"source_candidate_file":path.name,"source_document_id":result.get("source_document_id"),"source_sha256":cell.get("source_sha256") or result.get("source_sha256"),"source_pdf_name":result.get("source_pdf_name"),"source_relative_path":result.get("source_relative_path"),"table_title_candidate":cell.get("table_title_candidate"),"metric":cell.get("canonical_metric_id"),"line_item_match_confidence":cell.get("confidence"),"line_item_match_method":cell.get("method"),"statement_type_candidate":result["statement_type_candidate"],"unit_scale_candidate":result["unit_scale"]["label"],"row_label_verbatim":cell.get("row_label_verbatim"),"period_raw":cell.get("column_heading_verbatim"),"period_normalized":cell.get("normalized_period",{}).get("normalized"),"raw_value_token":cell.get("raw_value_token"),"raw_unit":result["unit_scale"]["label"],"normalized_value":cell.get("normalized_value"),"normalized_etb_millions":(float(cell["normalized_value"])/1_000_000 if cell.get("normalized_value") is not None and cell.get("unit_multiplier") is not None and cell.get("currency")=="ETB" else None),"unit_multiplier":cell.get("unit_multiplier"),"currency":cell.get("currency"),"source_pdf_page":cell.get("source_pdf_page"),"review_status":"candidate_not_verified"})
            done+=1
        except Exception as exc: errors.append({"file":str(path),"error":f"{type(exc).__name__}: {exc}"})
    with (output_dir / "financial_review_candidates.csv").open("w",newline="",encoding="utf-8-sig") as stream:
        fields=["source_candidate_file","source_document_id","source_sha256","source_pdf_name","source_relative_path","table_title_candidate","metric","line_item_match_confidence","line_item_match_method","statement_type_candidate","unit_scale_candidate","row_label_verbatim","period_raw","period_normalized","raw_value_token","raw_unit","normalized_value","normalized_etb_millions","unit_multiplier","currency","source_pdf_page","review_status"]
        writer=csv.DictWriter(stream,fieldnames=fields); writer.writeheader(); writer.writerows(review_rows)
    (output_dir / "normalization_summary.json").write_text(json.dumps({"files_found":len(files),"files_normalized":done,"candidate_rows":len(review_rows),"errors":errors,"review_required":True},indent=2)+"\n",encoding="utf-8")
    return {"files_found":len(files),"files_normalized":done,"candidate_rows":len(review_rows),"errors":len(errors)}


def main() -> int:
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--input",type=Path,required=True,help="Folder of raw table_candidates_*.json"); p.add_argument("--output",type=Path,required=True,help="Review-candidate output folder (e.g. 07_Financial_Candidates)"); p.add_argument("--pdf-root",type=Path,help="Optional source PDF root; recompute SHA-256 where raw EXT-002 output predates embedded hashes"); a=p.parse_args()
    try:
        result=run(a.input.expanduser().resolve(),a.output.expanduser().resolve(),a.pdf_root.expanduser().resolve() if a.pdf_root else None); print(f"Normalized {result['files_normalized']}/{result['files_found']} candidate files; {result['errors']} errors; all outputs require review."); return 1 if result['errors'] else 0
    except Exception as exc: p.error(str(exc))

if __name__ == "__main__": raise SystemExit(main())
