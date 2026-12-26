#!/usr/bin/env python3
"""Human verification gate for normalized financial candidate CSVs.

Batch mode audits and reports; it never approves. Interactive mode requires an
explicit per-row approval after validations. Raw PDFs and canonical data are read-only.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, re, sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HASH = re.compile(r"^[0-9a-f]{64}$", re.I)
SHA_IN_TEXT = re.compile(r"(?i)(?:^|[^0-9a-f])([0-9a-f]{64})(?:$|[^0-9a-f])")


def _source_sha(row: dict[str, Any]) -> str:
    for value in (row.get("source_sha256"),row.get("sha256"),row.get("source_document_id")):
        text=str(value or "").strip()
        if HASH.fullmatch(text): return text.casefold()
        match=SHA_IN_TEXT.search(text)
        if match: return match.group(1).casefold()
    return ""
try:
    from .line_item_matcher import ALIASES, match_line_item
    from .normalize_tables import normalize_header
except ImportError:  # direct script execution from this directory
    from line_item_matcher import ALIASES, match_line_item
    from normalize_tables import normalize_header


def _num(row: dict[str, Any], *keys: str) -> float | None:
    for key in keys:
        value = row.get(key)
        if value not in (None, ""):
            try: return float(value)
            except (TypeError, ValueError):
                token=str(value).strip().replace(",","")
                negative=token.startswith("(") and token.endswith(")")
                if negative: token=token[1:-1]
                if token.endswith("-"): token=token[:-1]; negative=True
                try: return -float(token) if negative else float(token)
                except (TypeError, ValueError): return None
    return None


def _metric_match(row: dict[str, Any]) -> dict[str, Any]:
    explicit=str(row.get('metric') or row.get('canonical_metric_id') or '').strip().casefold()
    label=row.get('row_label_verbatim') or row.get('verbatim_line_item') or ''
    found=match_line_item(label)
    if explicit in ALIASES:
        confidence=_num(row,'line_item_match_confidence')
        return {'canonical_metric_id':explicit,'confidence':confidence if confidence is not None else found['confidence'],'method':row.get('line_item_match_method') or found['method'],'matched_alias':found.get('matched_alias')}
    return found


def _metric(row: dict[str, Any]) -> str:
    return str(_metric_match(row).get('canonical_metric_id') or '')


def _period(row: dict[str, Any]) -> str:
    for key in ("fiscal_year", "period_normalized", "period_raw", "period", "column_heading_verbatim"):
        value=str(row.get(key) or "").strip()
        if value:
            parsed=normalize_header(value)
            if parsed.get("fiscal_year") is not None:
                return str(parsed.get("normalized") or value)
    return ""


def _find_source_pdf(pdf_root: Path, relative: str, filename: str) -> tuple[Path | None,str]:
    root=pdf_root.resolve()
    relative=relative.replace("\\","/")
    if relative:
        candidate=(root/relative).resolve()
        try: candidate.relative_to(root)
        except ValueError: return None,"path_outside_root"
        if candidate.is_file(): return candidate,"found"
    name=Path(filename or relative).name
    if not name: return None,"file_missing"
    matches=[p.resolve() for p in root.rglob(name) if p.is_file()]
    if len(matches)==1:
        try: matches[0].relative_to(root)
        except ValueError: return None,"path_outside_root"
        return matches[0],"found_by_filename"
    return None,"file_missing" if not matches else "ambiguous_filename"


def _is_true(value: Any) -> bool:
    return value is True or str(value or "").strip().casefold() in {"true","1","yes","y","reviewed"}


def validate_rows(rows: list[dict[str, Any]], tolerance: float = 0.01, pdf_root: Path | None = None) -> list[dict[str, Any]]:
    results=[]
    hash_cache: dict[Path,str]={}
    grouped: dict[tuple[str,str,str],dict[str,list[float]]]={}
    for row in rows:
        metric=_metric(row)
        value=_num(row,"normalized_etb_millions","value")
        if metric in {"assets","liabilities","equity"} and value is not None:
            period=_period(row)
            key=(str(row.get("institution_id") or ""),period,str(row.get("source_document_id") or ""))
            grouped.setdefault(key,{}).setdefault(metric,[]).append(value)
    balance_errors={}
    for key, values in grouped.items():
        if all(k in values for k in ("assets","liabilities","equity")):
            if any(len(set(values[k]))>1 for k in ("assets","liabilities","equity")):
                balance_errors[key]="duplicate_conflicting_totals"
                continue
            assets=values['assets'][0]; liabilities=values['liabilities'][0]; equity=values['equity'][0]
            delta=assets-(liabilities+equity)
            allowed=max(abs(assets)*tolerance, 1e-9)
            if abs(delta)>allowed: balance_errors[key]=delta
    for i,row in enumerate(rows, start=1):
        issues=[]; warnings=[]; match=_metric_match(row); metric=str(match.get('canonical_metric_id') or '')
        key=(str(row.get("institution_id") or ""),_period(row),str(row.get("source_document_id") or ""))
        page=_num(row,"source_pdf_page","pdf_page")
        sha=_source_sha(row)
        title=str(row.get("table_title") or row.get("table_title_candidate") or row.get("statement_or_section") or "").strip()
        if not row.get("institution_id"): issues.append("missing_institution_id")
        if not row.get("source_document_id"): issues.append("missing_source_document_id")
        if not _period(row): issues.append("missing_fiscal_year")
        if not metric: issues.append("missing_or_unmapped_metric")
        elif float(match.get('confidence') or 0) < 0.80: issues.append("low_line_item_match_confidence")
        value=_num(row,"normalized_etb_millions","value")
        if value is None: issues.append("missing_or_invalid_normalized_value")
        if _num(row,"raw_value","raw_value_token") is None: issues.append("missing_original_raw_value")
        unit_multiplier=_num(row,"unit_multiplier")
        unit_label=str(row.get("unit_scale_candidate") or row.get("raw_unit") or "").strip().casefold()
        unit_status=str(row.get("unit_scale_status") or "").strip().casefold()
        if not (row.get("raw_unit") or row.get("unit_scale_candidate")): issues.append("missing_original_unit")
        if unit_status=="unverified_scale" or unit_label=="unverified" or unit_multiplier is None or (unit_label=="etb" and not unit_status):
            issues.append("unit_scale_unverified")
        if page is None or page < 1 or int(page) != page: issues.append("invalid_or_missing_source_page")
        if not row.get("printed_page"): issues.append("missing_printed_page_review")
        if not _is_true(row.get("printed_page_reviewed")): issues.append("printed_page_not_reviewer_confirmed")
        if not title: issues.append("missing_table_title")
        if not HASH.fullmatch(sha): issues.append("invalid_or_missing_document_sha256")
        relative=str(row.get("source_relative_path") or "").strip(); filename=str(row.get("source_pdf_name") or "").strip()
        source_hash_status="not_verifiable"
        if pdf_root is None:
            issues.append("source_pdf_root_required_for_hash_verification")
        else:
            source,source_status=_find_source_pdf(pdf_root,relative,filename)
            if source_status=="path_outside_root":
                source_hash_status="path_outside_root";issues.append("source_path_outside_pdf_root")
            elif source is None:
                source_hash_status="file_missing" if source_status=="file_missing" else source_status
                issues.append("source_pdf_not_found" if source_status=="file_missing" else "source_pdf_filename_ambiguous")
            elif HASH.fullmatch(sha):
                if source not in hash_cache:
                    digest=hashlib.sha256()
                    with source.open('rb') as stream:
                        for chunk in iter(lambda:stream.read(1024*1024),b''): digest.update(chunk)
                    hash_cache[source]=digest.hexdigest().casefold()
                source_hash_status="match" if hash_cache[source]==sha else "mismatch"
                if source_hash_status=="mismatch": issues.append("source_sha256_mismatch")
        raw=_num(row,"raw_value","raw_value_token"); multiplier=_num(row,"unit_multiplier")
        stated=_num(row,"normalized_value")
        if raw is not None and multiplier is not None and stated is not None:
            expected=raw*multiplier
            if abs(stated-expected)>max(abs(expected)*tolerance,1e-8): issues.append("scale_consistency_mismatch")
        elif row.get("unit_scale_candidate") and stated is not None:
            # Review CSV's value is ETB before conversion; the explicit unit label
            # distinguishes scale claims, while approval still requires analyst review.
            warnings.append("unit_scale_candidate_reviewer_confirmation_required")
        if metric in {"assets","liabilities","equity"}:
            if key in balance_errors: issues.append("balance_sheet_integrity_failed")
            elif key in grouped and not all(k in grouped[key] for k in ("assets","liabilities","equity")):
                issues.append("balance_sheet_integrity_incomplete_group")
        opening=_num(row,"opening_balance_value"); prior_close=_num(row,"adjacent_year_closing_value")
        if opening is not None or prior_close is not None:
            if opening is None or prior_close is None:
                issues.append("MISSING_ADJACENT_OPENING_BALANCE")
            elif abs(opening-prior_close)>max(abs(prior_close)*tolerance,1e-9):
                issues.append("adjacent_opening_balance_mismatch")
        bs_applicable=metric in {"assets","liabilities","equity"}
        bs_group_pass=not bs_applicable or (key in grouped and all(k in grouped[key] for k in ("assets","liabilities","equity")) and key not in balance_errors)
        result={"row_number":i,"metric":metric or None,"line_item_match":{"confidence":match.get('confidence'),"method":match.get('method'),"matched_alias":match.get('matched_alias')},"checks":{"balance_sheet_integrity":"fail" if "balance_sheet_integrity_failed" in issues else ("pass" if bs_applicable and bs_group_pass else "pass_or_not_applicable"),"scale_consistency":"fail" if "scale_consistency_mismatch" in issues else "pass_or_unverified","adjacent_year_opening_balance":"fail" if any(x in issues for x in ("MISSING_ADJACENT_OPENING_BALANCE","adjacent_opening_balance_mismatch")) else "pass_or_not_applicable","source_citation":"fail" if any(x in issues for x in ("invalid_or_missing_source_page","missing_printed_page_review","printed_page_not_reviewer_confirmed","missing_table_title","invalid_or_missing_document_sha256")) else "pass","source_hash_verification":source_hash_status,"unit_scale":"fail" if "unit_scale_unverified" in issues else "pass"},"issues":issues,"warnings":warnings,"valid_for_human_approval":not issues}
        results.append(result)
    return results


def _deduplicate_rows(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]],int]:
    kept={}; collapsed=0
    for row in rows:
        count=max(1,int(_num(row,"duplicate_count") or 1))
        collapsed+=count-1
        key=(row.get("source_document_id"),row.get("source_pdf_page") or row.get("pdf_page"),row.get("row_label_verbatim") or row.get("verbatim_line_item"),_period(row),row.get("raw_value_token") or row.get("raw_value"))
        if key in kept:
            kept[key]["duplicate_count"]=int(_num(kept[key],"duplicate_count") or 1)+count
            collapsed+=count
        else:
            cooked=dict(row);cooked["duplicate_count"]=count;kept[key]=cooked
    return list(kept.values()),collapsed


def canonical_candidate(row: dict[str, Any], auditor: str, timestamp: str) -> dict[str, Any]:
    metric=_metric(row)
    value=_num(row,"normalized_etb_millions","value")
    raw=_num(row,"raw_value","raw_value_token")
    unit=str(row.get("raw_unit") or row.get("unit_scale_candidate") or "")
    unit_map={"ETB":"Birr","ETB Thousands":"Birr'000","ETB in Thousands":"Birr'000","ETB Millions":"ETB millions","ETB in Millions":"ETB millions"}
    return {"institution_id":row["institution_id"],"source_document_id":row["source_document_id"],
      "fiscal_year":_period(row),"period_end_date":row.get("period_end_date") or None,
      "metric":metric,"value":value,"raw_value":raw,"raw_unit":unit_map.get(unit,unit),
      "pdf_page":str(row.get("source_pdf_page") or row.get("pdf_page")),"printed_page":row.get("printed_page") or None,
      "statement_or_section":row.get("table_title") or row.get("table_title_candidate") or row.get("statement_or_section"),"verbatim_line_item":row.get("row_label_verbatim") or row.get("verbatim_line_item"),
      "verification_status":"verified_narrative","review":{"auditor":auditor,"approved_at_utc":timestamp,"source_sha256":row.get("source_sha256") or row.get("sha256"),"human_approved":True}}


def run(input_csv: Path, output_dir: Path, mode: str, auditor: str | None = None, input_fn=input, pdf_root: Path | None = None, source_registry: Path | None = None) -> dict[str, Any]:
    with input_csv.open("r",newline="",encoding="utf-8-sig") as stream: input_rows=list(csv.DictReader(stream))
    rows,duplicates_collapsed=_deduplicate_rows(input_rows)
    checks=validate_rows(rows,pdf_root=pdf_root)
    approved=[]; decisions=[]
    if mode == "interactive":
        if not auditor or not auditor.strip(): raise ValueError("Interactive approval requires --auditor")
        for row,check in zip(rows,checks):
            decision="n"; mapping_confirmed=False
            if row.get("printed_page") and not _is_true(row.get("printed_page_reviewed")):
                page_reviewed=input_fn(f"Row {check['row_number']} confirm printed page {row.get('printed_page')} against the PDF? [y/N] ").strip().casefold()=="y"
                if page_reviewed:
                    row["printed_page_reviewed"]=True
                    check["issues"]=[issue for issue in check["issues"] if issue!="printed_page_not_reviewer_confirmed"]
                    check["valid_for_human_approval"]=not check["issues"]
                    check["checks"]["source_citation"]="fail" if "missing_printed_page_review" in check["issues"] else "pass"
            if check.get('metric'):
                mapping_confirmed=input_fn(f"Row {check['row_number']} label={row.get('row_label_verbatim')} suggests {check['metric']} (confidence {check.get('line_item_match',{}).get('confidence')}, {check.get('line_item_match',{}).get('method')}). Confirm mapping? [y/N] ").strip().casefold()=="y"
            if check["valid_for_human_approval"] and mapping_confirmed:
                decision=input_fn(f"Row {check['row_number']} review payload={json.dumps(row,ensure_ascii=False)} checks={json.dumps(check['checks'])} warnings={json.dumps(check['warnings'])}. Approve this record? [y/N] ").strip().casefold()
                if decision=="y": approved.append(canonical_candidate(row,auditor.strip(),datetime.now(timezone.utc).isoformat()))
            status="approved" if decision=="y" and check["valid_for_human_approval"] and mapping_confirmed else ("mapping_confirmed_but_not_approved" if mapping_confirmed else "not_approved")
            decisions.append({**check,"mapping_confirmed":mapping_confirmed,"decision":status})
    else: decisions=checks
    output_dir.mkdir(parents=True,exist_ok=True)
    issue_counts={}
    for check in checks:
        for issue in check.get("issues",[]): issue_counts[issue]=issue_counts.get(issue,0)+1
    hash_status_counts={}
    for check in checks:
        status=check.get("checks",{}).get("source_hash_verification","not_verifiable")
        hash_status_counts[status]=hash_status_counts.get(status,0)+1
    report={"source_file":input_csv.name,"mode":mode,"rows_input":len(input_rows),"rows_reviewed":len(rows),"duplicates_collapsed":duplicates_collapsed,"rows_valid":sum(r["valid_for_human_approval"] for r in checks),"rows_approved":len(approved),"issue_code_counts":dict(sorted(issue_counts.items())),"source_hash_status_counts":dict(sorted(hash_status_counts.items())),"results":decisions,"approved_records_require_explicit_human_action":True}
    (output_dir/"candidate_verification_report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    if approved:
        target=output_dir/"approved_observations.json"
        prior=[]
        source_docs=[]
        if source_registry:
            registry_data=json.loads(source_registry.read_text(encoding='utf-8'))
            source_docs=registry_data.get('source_documents',[]) if isinstance(registry_data,dict) else registry_data
            if not isinstance(source_docs,list): raise ValueError('Source registry JSON must be an array or contain source_documents array')
        if target.exists():
            prior_payload=json.loads(target.read_text(encoding="utf-8")); prior=prior_payload.get("observations",[]); source_docs=prior_payload.get('source_documents',[])+source_docs
        (output_dir/"approved_observations.json").write_text(json.dumps({"schema_version":"1.0","observations":prior+approved,"source_documents":source_docs},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return report


def main() -> int:
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--input",type=Path,required=True); p.add_argument("--output",type=Path,required=True); p.add_argument("--mode",choices=("batch","interactive"),default="batch"); p.add_argument("--auditor",help="Required for interactive mode"); p.add_argument("--pdf-root",type=Path,required=True,help="Local PDF root used to recompute and verify each source SHA-256"); p.add_argument("--source-registry",type=Path,help="Optional reviewed JSON source_documents list to carry into approved_observations.json"); a=p.parse_args()
    try:
        result=run(a.input.expanduser().resolve(),a.output.expanduser().resolve(),a.mode,a.auditor,pdf_root=a.pdf_root.expanduser().resolve(),source_registry=a.source_registry.expanduser().resolve() if a.source_registry else None)
        print(f"Reviewed {result['rows_reviewed']} row(s); {result['rows_valid']} pass validation; {result['rows_approved']} explicitly approved.")
        return 0
    except Exception as exc: print(f"[ERROR] {type(exc).__name__}: {exc}",file=sys.stderr); return 1

if __name__=="__main__": raise SystemExit(main())
