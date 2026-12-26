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
YEAR = re.compile(r"(?P<year>(?:19|20)\d{2})(?:\s*[/\-–]\s*(?P<next>(?:19|20)?\d{2}))?(?P<restated>\s*\(?\s*restated\s*\)?)?", re.I)
DATE_DAY_FIRST = re.compile(r"\b(?:as\s+at\s+)?\d{1,2}(?:st|nd|rd|th)?\s+(January|February|March|April|May|June|July|August|September|October|November|December)\s*,?\s*((?:19|20)\d{2})\b", re.I)
DATE_MONTH_FIRST = re.compile(r"\b(?:as\s+at\s+)?(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}(?:st|nd|rd|th)?,?\s*((?:19|20)\d{2})\b", re.I)
UNIT_PATTERNS = ((re.compile(r"\b(?:in\s+)?(?:ETB|Birr)\s*['’]?\s*000\b|\b(?:ETB|Birr)\s+thousands?\b", re.I), 1000.0, "ETB Thousands"), (re.compile(r"\b(?:in\s+)?(?:ETB|Birr)\s+millions?\b", re.I), 1000000.0, "ETB Millions"), (re.compile(r"\b(?:in\s+)?(?:ETB|Birr)\s+billions?\b", re.I), 1000000000.0, "ETB Billions"))


INSTITUTION_ALIASES = {
    "wegagen": ("wegagen-bank", "wegagen"), "dashen": ("dashen-bank", "dashen"),
    "cbe": ("commercial-bank-of-ethiopia", "commercial-bank-ethiopia", "cbe"),
    "cbo": ("cooperative-bank-of-oromia", "cooperative-bank-oromia", "cbo"),
    "boa": ("bank-of-abyssinia", "abyssinia-bank", "boa"),
    "nib": ("nib-international-bank", "nib-bank", "nib"),
    "hibret": ("hibret-bank", "united-bank-ethiopia", "hibret"),
    "awash": ("awash-international-bank", "awash-bank", "awash"),
    "zemen": ("zemen-bank", "zemen"),
}
SHA256_PATTERN = re.compile(r"(?i)(?:^|[^0-9a-f])([0-9a-f]{64})(?:$|[^0-9a-f])")


def extract_sha256(value: Any) -> str | None:
    match=SHA256_PATTERN.search(str(value or ""))
    return match.group(1).casefold() if match else None


def institution_from_filename(filename: str) -> tuple[str | None,str]:
    cooked=re.sub(r"[^a-z0-9]+","-",str(filename or "").casefold()).strip("-")
    matches=set()
    for institution,aliases in INSTITUTION_ALIASES.items():
        for alias in aliases:
            key=re.sub(r"[^a-z0-9]+","-",alias.casefold()).strip("-")
            if re.search(rf"(?:^|-){re.escape(key)}(?:-|$)",cooked): matches.add(institution)
    return (next(iter(matches)),"filename") if len(matches)==1 else (None,"unknown")


def fiscal_year_from_filename(filename: str) -> tuple[str | None,str]:
    matches=[];searchable=str(filename or "").replace("\\","/")
    for match in YEAR.finditer(searchable):
        start=int(match.group("year"));end_token=match.group("next")
        if not end_token: continue
        end=int(("20"+end_token) if len(end_token)==2 else end_token)
        if abs(end-start)!=1: continue
        matches.append(f"{start}/{str(end)[-2:]}")
    distinct=set(matches)
    return (next(iter(distinct)),"filename") if len(distinct)==1 else (None,"unknown")


def normalize_header(header: Any) -> dict[str, Any]:
    raw = str(header or "").strip()
    restated = bool(re.search(r"\brestated\b", raw, re.I))
    # Explicit Gregorian fiscal-year pairs take precedence over any Ethiopian-calendar note.
    matches=list(YEAR.finditer(raw)); match=next((m for m in matches if m.group("next")),None) or (matches[0] if matches else None)
    if match and (match.group("next") or re.search(r"\b(?:19|20)\d{2}\s*restated\b", raw, re.I)):
        year = int(match.group("year")); nxt = match.group("next")
        end = int(("20" + nxt) if nxt and len(nxt) == 2 else nxt) if nxt else None
        label = f"{year}/{str(end)[-2:]}" if end else str(year)
        if restated: label += " Restated"
        ec = re.search(r"\b((?:19|20)\d{2})\s*(?:E\.?\s*C\.?|Ethiopian calendar)(?![A-Za-z])", raw, re.I)
        return {"raw": raw, "fiscal_year": year, "fiscal_year_end": end, "restated": restated, "normalized": label, "ethiopian_calendar_year": int(ec.group(1)) if ec else None}
    date_match = DATE_DAY_FIRST.search(raw) or DATE_MONTH_FIRST.search(raw)
    if date_match:
        month = date_match.group(1) if DATE_DAY_FIRST.search(raw) else date_match.group(1)
        year = int(date_match.group(2)); month_number=__import__('datetime').datetime.strptime(month[:3], '%b').month
        start = year-1 if month_number == 6 else year
        end = year
        label = f"{start}/{str(end)[-2:]}" if month_number == 6 else str(year)
        if restated: label += " Restated"
        ec = re.search(r"\b((?:19|20)\d{2})\s*(?:E\.?\s*C\.?|Ethiopian calendar)(?![A-Za-z])", raw, re.I)
        return {"raw": raw, "fiscal_year": start, "fiscal_year_end": end if month_number == 6 else None, "restated": restated, "normalized": label, "period_end_date": f"{year}-{month_number:02d}", "ethiopian_calendar_year": int(ec.group(1)) if ec else None}
    ec_only=re.search(r"\b((?:19|20)\d{2})\s*(?:E\.?\s*C\.?|Ethiopian calendar)(?![A-Za-z])",raw,re.I)
    if ec_only and not (match and match.group("next")):
        return {"raw":raw,"fiscal_year":None,"restated":restated,"normalized":raw or None,"ethiopian_calendar_year":int(ec_only.group(1))}
    if match:
        year=int(match.group("year")); nxt=match.group("next")
        end=int(("20"+nxt) if nxt and len(nxt)==2 else nxt) if nxt else None
        label=f"{year}/{str(end)[-2:]}" if end else str(year)
        if restated: label += " Restated"
        ec=re.search(r"\b((?:19|20)\d{2})\s*(?:E\.?\s*C\.?|Ethiopian calendar)(?![A-Za-z])",raw,re.I)
        return {"raw":raw,"fiscal_year":year,"fiscal_year_end":end,"restated":restated,"normalized":label,"ethiopian_calendar_year":int(ec.group(1)) if ec else None}
    # Do not reinterpret an Ethiopian-calendar-only year as Gregorian; retain it for reviewer triage.
    ec=re.search(r"\b((?:19|20)\d{2})\s*(?:E\.?\s*C\.?|Ethiopian calendar)(?![A-Za-z])",raw,re.I)
    if ec: return {"raw":raw,"fiscal_year":None,"restated":restated,"normalized":raw or None,"ethiopian_calendar_year":int(ec.group(1))}
    standalone=re.search(r"\b((?:19|20)\d{2})\b",raw)
    if standalone:
        year=int(standalone.group(1));label=str(year)+(" Restated" if restated else "")
        return {"raw":raw,"fiscal_year":year,"fiscal_year_end":None,"restated":restated,"normalized":label}
    return {"raw":raw or None,"fiscal_year":None,"restated":restated,"normalized":raw or None}


def detect_unit_text(text: Any) -> dict[str, Any] | None:
    value=str(text or "")
    for pattern,multiplier,label in UNIT_PATTERNS:
        if pattern.search(value): return {"label":label,"multiplier":multiplier}
    return None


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
    vals = {float(c.get("unit_multiplier")) for c in payload.get("candidates", []) if c.get("unit_multiplier") is not None}
    text_fields=("unit","unit_label","currency_unit","raw_unit","unit_scale_candidate","unit_of_measure","table_title_candidate","statement_title","header","column_heading_verbatim")
    found=[]
    for key in text_fields:
        item=detect_unit_text(payload.get(key))
        if item: found.append(item)
    for cell in payload.get("candidates", []):
        for key in text_fields:
            item=detect_unit_text(cell.get(key))
            if item: found.append(item)
    text_factors={item["multiplier"] for item in found}
    factors=list(vals)
    if vals=={1.0} and len(text_factors)==1 and next(iter(text_factors))!=1.0:
        item=next(x for x in found if x["multiplier"]==next(iter(text_factors)))
        return {"label":item["label"],"multiplier":item["multiplier"],"status":"candidate_from_text_unit_label","evidence_labels":sorted({x['label'] for x in found}),"overrode_generic_currency_multiplier":True}
    if len(vals)>1 or len(text_factors)>1 or (vals and text_factors and vals != text_factors):
        return {"label":None,"multiplier":None,"status":"missing_or_conflicting_unit_scale","evidence_labels":sorted({x['label'] for x in found})}
    if len(vals)==1:
        factor=next(iter(vals))
        if factor==1.0 and not found:
            return {"label":"unverified","multiplier":None,"status":"unverified_scale","evidence_labels":[]}
        label={1.0:"ETB",1000.0:"ETB Thousands",1000000.0:"ETB Millions",1000000000.0:"ETB Billions"}.get(factor,f"ETB scale x{factor:g}")
        return {"label":label,"multiplier":factor,"status":"candidate_from_extractor_metadata"}
    if len(text_factors)==1:
        item=found[0]
        return {"label":item["label"],"multiplier":item["multiplier"],"status":"candidate_from_text_unit_label","evidence_labels":sorted({x['label'] for x in found})}
    return {"label":"unverified","multiplier":None,"status":"unverified_scale","evidence_labels":sorted({x["label"] for x in found})}


def deduplicate_candidates(candidates: list[dict[str, Any]]) -> tuple[list[dict[str, Any]],int]:
    kept: dict[tuple[Any,...],dict[str,Any]]={}; collapsed=0
    for candidate in candidates:
        period=(candidate.get("normalized_period") or {}).get("normalized") or candidate.get("fiscal_year") or candidate.get("period_raw")
        key=(candidate.get("source_document_id"),candidate.get("source_pdf_page"),candidate.get("row_label_verbatim"),period,candidate.get("raw_value_token"))
        if key in kept:
            kept[key]["duplicate_count"]=int(kept[key].get("duplicate_count",1))+1; collapsed+=1
        else:
            kept[key]=dict(candidate); kept[key]["duplicate_count"]=max(1,int(candidate.get("duplicate_count",1) or 1))
    return list(kept.values()),collapsed


def normalize_payload(payload: dict[str, Any], source_file: str = "", source_sha256: str | None = None, filename: str | None = None) -> dict[str, Any]:
    statement, method = classify_statement(payload)
    source_name=str(filename or payload.get("source_pdf_name") or payload.get("source_relative_path") or source_file or "")
    institution_id,institution_source=institution_from_filename(source_name)
    filename_period,filename_period_source=fiscal_year_from_filename(source_name)
    digest=source_sha256 or payload.get("source_sha256") or extract_sha256(payload.get("source_document_id"))
    candidates=[]
    for cell in payload.get("candidates", []):
        match=match_line_item(cell.get("row_label_verbatim"))
        period=normalize_header(cell.get("column_heading_verbatim"))
        has_header_period=period.get("fiscal_year") is not None
        fiscal_year=period.get("normalized") if has_header_period else filename_period
        fiscal_source="header" if has_header_period else ("filename" if filename_period else "unknown")
        candidates.append({**cell,"normalized_period":period,"period_raw":str(cell.get("column_heading_verbatim") or "") if has_header_period else None,"column_type":"period" if has_header_period else cell.get("column_type") or "value","institution_id":institution_id,"institution_id_source":institution_source,"fiscal_year":fiscal_year,"fiscal_year_source":fiscal_source,"statement_type_candidate":statement,**match})
    candidates,duplicates_collapsed=deduplicate_candidates(candidates)
    scale=unit_scale(payload)
    return {"schema_version":"1.0","source_candidate_file":source_file,"source_document_id":payload.get("source_document_id"),"source_sha256":digest,
      "source_pdf_name":source_name or None,"source_relative_path":payload.get("source_relative_path"),"institution_id":institution_id,"institution_id_source":institution_source,
      "fiscal_year":filename_period,"fiscal_year_source":filename_period_source,"statement_type_candidate":statement,"classification_method":method,
      "unit_scale":scale,"duplicates_collapsed":duplicates_collapsed,"review_status":"candidate_not_verified","candidates":candidates,
      "important_note":"Filename/header identity and unit scales are candidates only. Verify exact institution, period, scale and PDF evidence; no canonical dataset is modified."}


def run(input_dir: Path, output_dir: Path, pdf_root: Path | None = None) -> dict[str, int]:
    if not input_dir.is_dir(): raise ValueError(f"Input directory not found: {input_dir}")
    output_dir.mkdir(parents=True,exist_ok=True); files=sorted(input_dir.rglob("table_candidates_*.json"))
    done=0;errors=[];review_rows=[];duplicates_collapsed=0
    for path in files:
        try:
            payload=json.loads(path.read_text(encoding="utf-8")); filename=str(payload.get("source_pdf_name") or payload.get("source_relative_path") or path.stem)
            digest=payload.get("source_sha256") or extract_sha256(payload.get("source_document_id"))
            if not digest and pdf_root is not None:
                rel=str(payload.get("source_relative_path") or filename)
                source=(pdf_root/rel).resolve();source.relative_to(pdf_root.resolve())
                if source.is_file():
                    h=hashlib.sha256()
                    with source.open("rb") as stream:
                        for chunk in iter(lambda:stream.read(1024*1024),b""): h.update(chunk)
                    digest=h.hexdigest()
            result=normalize_payload(payload,path.name,digest,filename)
            duplicates_collapsed+=result.get("duplicates_collapsed",0)
            target=output_dir/f"normalized_{path.stem}.json"
            target.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
            scale=result["unit_scale"]
            for cell in result["candidates"]:
                unit_multiplier=scale.get("multiplier")
                normalized_value=cell.get("normalized_value")
                review_rows.append({
                    "source_candidate_file":path.name,"source_document_id":result.get("source_document_id"),"source_sha256":result.get("source_sha256"),
                    "source_pdf_name":result.get("source_pdf_name"),"source_relative_path":result.get("source_relative_path") or filename,
                    "institution_id":cell.get("institution_id"),"institution_id_source":cell.get("institution_id_source"),
                    "fiscal_year":cell.get("fiscal_year"),"fiscal_year_source":cell.get("fiscal_year_source"),
                    "table_title_candidate":cell.get("table_title_candidate"),"metric":cell.get("canonical_metric_id"),
                    "line_item_match_confidence":cell.get("confidence"),"line_item_match_method":cell.get("method"),
                    "statement_type_candidate":result["statement_type_candidate"],"unit_scale_candidate":scale["label"],"unit_scale_status":scale["status"],
                    "row_label_verbatim":cell.get("row_label_verbatim"),"period_raw":cell.get("period_raw"),
                    "period_normalized":cell.get("fiscal_year"),"column_type":cell.get("column_type") or "value",
                    "raw_value_token":cell.get("raw_value_token"),"raw_unit":scale["label"],"normalized_value":normalized_value,
                    "normalized_etb_millions":(float(normalized_value)/1_000_000 if normalized_value is not None and unit_multiplier is not None and (cell.get("currency") or "ETB")=="ETB" else None),
                    "unit_multiplier":unit_multiplier,"currency":cell.get("currency") or ("ETB" if scale.get("multiplier") is not None else None),
                    "source_pdf_page":cell.get("source_pdf_page"),"printed_page_reviewed":"","duplicate_count":cell.get("duplicate_count",1),"review_status":"candidate_not_verified"})
            done+=1
        except Exception as exc: errors.append({"file":str(path),"error":f"{type(exc).__name__}: {exc}"})
    deduped={};
    for row in review_rows:
        key=(row.get("source_document_id"),row.get("source_pdf_page"),row.get("row_label_verbatim"),row.get("period_normalized"),row.get("raw_value_token"))
        if key in deduped:
            deduped[key]["duplicate_count"]+=int(row.get("duplicate_count",1) or 1);duplicates_collapsed+=int(row.get("duplicate_count",1) or 1)
        else: deduped[key]=dict(row)
    review_rows=list(deduped.values())
    fields=["source_candidate_file","source_document_id","source_sha256","source_pdf_name","source_relative_path","institution_id","institution_id_source","fiscal_year","fiscal_year_source","table_title_candidate","metric","line_item_match_confidence","line_item_match_method","statement_type_candidate","unit_scale_candidate","unit_scale_status","row_label_verbatim","period_raw","period_normalized","column_type","raw_value_token","raw_unit","normalized_value","normalized_etb_millions","unit_multiplier","currency","source_pdf_page","printed_page_reviewed","duplicate_count","review_status"]
    with (output_dir/"financial_review_candidates.csv").open("w",newline="",encoding="utf-8-sig") as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(review_rows)
    summary={"files_found":len(files),"files_normalized":done,"candidate_rows":len(review_rows),"duplicates_collapsed":duplicates_collapsed,"errors":errors,"review_required":True}
    (output_dir/"normalization_summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    return {"files_found":len(files),"files_normalized":done,"candidate_rows":len(review_rows),"duplicates_collapsed":duplicates_collapsed,"errors":len(errors)}


def main() -> int:
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--input",type=Path,required=True,help="Folder of raw table_candidates_*.json"); p.add_argument("--output",type=Path,required=True,help="Review-candidate output folder (e.g. 07_Financial_Candidates)"); p.add_argument("--pdf-root",type=Path,help="Optional source PDF root; recompute SHA-256 where raw EXT-002 output predates embedded hashes"); a=p.parse_args()
    try:
        result=run(a.input.expanduser().resolve(),a.output.expanduser().resolve(),a.pdf_root.expanduser().resolve() if a.pdf_root else None); print(f"Normalized {result['files_normalized']}/{result['files_found']} candidate files; {result['errors']} errors; all outputs require review."); return 1 if result['errors'] else 0
    except Exception as exc: p.error(str(exc))

if __name__ == "__main__": raise SystemExit(main())
