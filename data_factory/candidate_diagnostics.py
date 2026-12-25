#!/usr/bin/env python3
"""Read-only diagnostics for candidate CSV mapping, scale, and fiscal-year parsing."""
from __future__ import annotations
import argparse, csv, json, re
from collections import Counter
from pathlib import Path
from typing import Any
try:
    from .line_item_matcher import match_line_item
except ImportError:
    from line_item_matcher import match_line_item

YEAR = re.compile(r"(?:19|20)\d{2}\s*(?:[/\-–]\s*(?:(?:19|20)?\d{2}))?")
UNIT = re.compile(r"\b(?:ETB|Birr)\s*(?:in\s*)?(?:millions?|thousands?|000s?|billions?)\b|\b(?:millions?|thousands?|billions?)\s+of\s+(?:ETB|Birr)\b", re.I)
LABEL_FIELDS = ("row_label_verbatim", "verbatim_line_item", "line_item", "particulars", "description", "label")
YEAR_FIELDS = ("fiscal_year", "period_normalized", "year", "column_header", "header", "period")
UNIT_FIELDS = ("raw_unit", "unit_scale_candidate", "unit", "column_header", "header")

def _first(row: dict[str, Any], fields: tuple[str, ...]) -> str:
    return next((str(row.get(k) or "").strip() for k in fields if row.get(k)), "")

def diagnose(path: Path, top: int = 50) -> dict[str, Any]:
    with path.open(newline="", encoding="utf-8-sig") as stream:
        rows=list(csv.DictReader(stream))
    unmapped=Counter(); units=0; years=0
    for row in rows:
        label=_first(row,LABEL_FIELDS)
        if label and not match_line_item(label).get("canonical_metric_id"):
            unmapped[label]+=1
        unit=_first(row,UNIT_FIELDS)
        if unit and (UNIT.search(unit) or unit.casefold() in {"etb", "birr", "birr'000", "etb thousands", "etb millions"}): units+=1
        header=_first(row,YEAR_FIELDS)
        if header and YEAR.search(header): years+=1
    total=len(rows)
    return {"input":path.name,"rows":total,"unmapped_label_rows":sum(unmapped.values()),"unmapped_unique_labels":len(unmapped),"top_unmapped_labels":[{"label":label,"count":count} for label,count in unmapped.most_common(top)],"unit_scale_detected_rows":units,"unit_scale_detection_rate":units/total if total else None,"fiscal_year_header_parsed_rows":years,"fiscal_year_header_parse_rate":years/total if total else None,"disclaimer":"Heuristic diagnostics only; not a validation, approval, or extraction-accuracy result."}

def main() -> int:
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("input",type=Path,nargs="?",default=Path("financial_review_candidates.csv")); p.add_argument("--top",type=int,default=50); p.add_argument("--output",type=Path); a=p.parse_args()
    if a.top<1: p.error("--top must be positive")
    result=diagnose(a.input,a.top); text=json.dumps(result,ensure_ascii=False,indent=2)+"\n"
    if a.output: a.output.write_text(text,encoding="utf-8")
    else: print(text,end="")
    return 0
if __name__=="__main__": raise SystemExit(main())
