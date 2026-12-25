#!/usr/bin/env python3
"""Comparable Ethiopian commercial-bank benchmarks from verified canonical observations.

Ambiguous multi-source metrics, pending-review values, incomparable bases, absent
CASA data, and absent interest-earning assets remain unavailable rather than guessed.
"""
from __future__ import annotations
import argparse, json, re
from pathlib import Path
from typing import Any

VERIFIED={'verified_audited','verified_narrative'}


def year_start(year: Any) -> int | None:
    m=re.search(r'(20\d{2})',str(year or ''))
    return int(m.group(1)) if m else None


def _metric_value(observations: list[dict[str,Any]], sources: dict[str,dict[str,Any]], institution: str, year: str, metric: str) -> dict[str,Any]:
    rows=[o for o in observations if o.get('institution_id')==institution and o.get('fiscal_year')==year and o.get('metric')==metric and o.get('verification_status') in VERIFIED and o.get('value') is not None]
    if not rows: return {'value':None,'basis':None,'diagnostic':'NO_VERIFIED_VALUE','evidence':[]}
    evidence=[{'source_document_id':o.get('source_document_id'),'source_title':sources.get(o.get('source_document_id'),{}).get('title'),'source_url':sources.get(o.get('source_document_id'),{}).get('url'),'pdf_page':o.get('pdf_page'),'statement_basis':sources.get(o.get('source_document_id'),{}).get('statement_basis'),'verification_status':o.get('verification_status')} for o in rows]
    values={float(o['value']) for o in rows}
    bases={sources.get(o.get('source_document_id'),{}).get('statement_basis') for o in rows}
    if len(values)!=1: return {'value':None,'basis':None,'diagnostic':'UNRESOLVED_MULTIPLE_VALUES','evidence':evidence}
    if len(bases)!=1 or None in bases: return {'value':None,'basis':None,'diagnostic':'INCOMPARABLE_OR_MISSING_STATEMENT_BASIS','evidence':evidence}
    return {'value':next(iter(values)),'basis':next(iter(bases)),'diagnostic':None,'evidence':evidence}


def _verified_comparative_value(observations: list[dict[str,Any]], sources: dict[str,dict[str,Any]], institution: str, prior_year: str, report_year: str, metric: str, required_basis: str | None) -> dict[str,Any] | None:
    """Use only explicitly reviewer-verified comparative/restatement columns."""
    rows=[o for o in observations if o.get('institution_id')==institution and o.get('fiscal_year')==prior_year and o.get('metric')==metric and o.get('verification_status') in VERIFIED and o.get('value') is not None and o.get('is_comparative') is True and (o.get('comparative_verified') is True or o.get('restatement_verified') is True) and sources.get(o.get('source_document_id'),{}).get('fiscal_year')==report_year and sources.get(o.get('source_document_id'),{}).get('statement_basis')==required_basis]
    if not rows: return None
    values={float(o['value']) for o in rows}
    if len(values)!=1: return {'value':None,'basis':None,'diagnostic':'UNRESOLVED_VERIFIED_COMPARATIVES','evidence':[]}
    ev=[{'source_document_id':o.get('source_document_id'),'source_title':sources[o.get('source_document_id')].get('title'),'source_url':sources[o.get('source_document_id')].get('url'),'pdf_page':o.get('pdf_page'),'statement_basis':required_basis,'verification_status':o.get('verification_status'),'comparative_verified':True} for o in rows]
    return {'value':next(iter(values)),'basis':required_basis,'diagnostic':None,'evidence':ev}


def _percentile(value: float, peers: list[float], lower_is_better: bool=False) -> float | None:
    if not peers: return None
    rank=sum(x>value if lower_is_better else x<value for x in peers)+0.5*sum(x==value for x in peers)
    return 100*rank/len(peers)


def build_benchmarks(dataset: dict[str,Any]) -> dict[str,Any]:
    institutions={i['id']:i for i in dataset.get('institutions',[])}
    sources={s['id']:s for s in dataset.get('source_documents',[])}
    observations=dataset.get('observations',[])
    banks=[i for i in institutions.values() if str(i.get('sector','')).casefold()=='commercial bank']
    years=sorted({str(o['fiscal_year']) for o in observations if o.get('institution_id') in {b['id'] for b in banks} and year_start(o.get('fiscal_year')) is not None},key=lambda y:(year_start(y),y))
    rows=[]
    for bank in banks:
        bid=bank['id']
        for year in years:
            vals={m:_metric_value(observations,sources,bid,year,m) for m in ('deposits','nii','opex','total_operating_income','net_profit','assets','equity')}
            deposits=vals['deposits']['value']; basis=vals['deposits']['basis']
            start=year_start(year); prior_year=next((candidate for candidate in years if year_start(candidate)==start-1),None) if start else None
            growth=None; growth_diag='MISSING_ADJACENT_OPENING_BALANCE'
            if deposits is not None and prior_year:
                prior=_metric_value(observations,sources,bid,prior_year,'deposits')
                comparative=_verified_comparative_value(observations,sources,bid,prior_year,year,'deposits',basis)
                if comparative is not None: prior=comparative
                if prior['value'] is not None and prior['basis']==basis and start-year_start(prior_year)==1 and prior['value']>0:
                    growth=(deposits-prior['value'])/prior['value']*100; growth_diag=None
                elif prior['diagnostic']=='UNRESOLVED_MULTIPLE_VALUES': growth_diag='UNRESOLVED_PRIOR_YEAR_DEPOSIT_VALUES'
                elif prior['basis'] and prior['basis']!=basis: growth_diag='INCOMPARABLE_STATEMENT_BASIS'
            elif deposits is not None: growth_diag='MISSING_ADJACENT_OPENING_BALANCE'
            cti=None; cti_diag=None
            op=vals['opex']; income=vals['total_operating_income']
            if op['value'] is None or income['value'] is None: cti_diag='MISSING_OPERATING_INCOME_OR_OPEX'
            elif op['basis']!=income['basis']: cti_diag='INCOMPARABLE_STATEMENT_BASIS'
            elif income['value']<=0: cti_diag='NONPOSITIVE_OPERATING_INCOME'
            else: cti=op['value']/income['value']*100
            ratios={}
            for label,metric in [('roa','assets'),('roe','equity')]:
                current=vals[metric]; opening=None; diagnostic='MISSING_ADJACENT_OPENING_BALANCE'; adjacent_evidence=[]
                if prior_year:
                    prev=_metric_value(observations,sources,bid,prior_year,metric)
                    comparative=_verified_comparative_value(observations,sources,bid,prior_year,year,metric,current['basis'])
                    if comparative is not None: prev=comparative
                    adjacent_evidence=prev.get('evidence',[])
                    if current['value'] is not None and prev['value'] is not None and current['basis']==prev['basis'] and start-year_start(prior_year)==1:
                        opening=(current['value']+prev['value'])/2; diagnostic=None
                    elif current['value'] is not None and prev['basis'] and current['basis']!=prev['basis']: diagnostic='INCOMPARABLE_STATEMENT_BASIS'
                    elif current['value'] is not None and prev['diagnostic']=='UNRESOLVED_MULTIPLE_VALUES': diagnostic='UNRESOLVED_ADJACENT_BALANCE_VALUES'
                if diagnostic is None and vals['net_profit']['value'] is not None and vals['net_profit']['basis']==current['basis'] and opening and opening>0:
                    ratios[label]={'value':vals['net_profit']['value']/opening*100,'diagnostic':None,'opening_balance_evidence':current['evidence']+adjacent_evidence,'net_profit_evidence':vals['net_profit']['evidence']}
                else:
                    ratios[label]={'value':None,'diagnostic':diagnostic or 'MISSING_NET_PROFIT_OR_ADJACENT_BALANCE','opening_balance_evidence':current['evidence']+adjacent_evidence,'net_profit_evidence':vals['net_profit']['evidence']}
            rows.append({'institution_id':bid,'institution_name':bank['name'],'fiscal_year':year,
              'deposits_etb_millions':deposits,'deposit_growth_pct':growth,'deposit_growth_diagnostic':growth_diag,
              'deposit_market_share_pct':None,'deposit_market_share_coverage_count':0,'deposit_mobilization_potential_etb':None,'mobilization_potential_diagnostic':'NOT_AVAILABLE_NO_SEGMENT_OR_BASELINE','casa_mix_pct':None,'term_deposit_mix_pct':None,'blended_cost_of_funds_pct':None,
              'funding_mix_diagnostic':'NOT_AVAILABLE_NO_CASA_TERM_BREAKDOWN',
              'nim_pct':None,'nim_diagnostic':'NOT_AVAILABLE_NO_INTEREST_EARNING_ASSETS',
              'cti_pct':cti,'cti_diagnostic':cti_diag,
              'roa_pct':ratios['roa']['value'],'roa_diagnostic':ratios['roa']['diagnostic'],
              'roe_pct':ratios['roe']['value'],'roe_diagnostic':ratios['roe']['diagnostic'],
              'source_evidence':{m:v['evidence'] for m,v in vals.items()},'ratio_evidence':{'roa':{'balances':ratios['roa']['opening_balance_evidence'],'net_profit':ratios['roa']['net_profit_evidence']},'roe':{'balances':ratios['roe']['opening_balance_evidence'],'net_profit':ratios['roe']['net_profit_evidence']}}})
    for year in years:
        subset=[r for r in rows if r['fiscal_year']==year]
        year_rows=[r for r in subset if r['deposits_etb_millions'] is not None]
        total=sum(r['deposits_etb_millions'] for r in year_rows)
        if total>0:
            for row in subset:
                row['deposit_market_share_coverage_count']=len(year_rows)
            for row in year_rows: row['deposit_market_share_pct']=row['deposits_etb_millions']/total*100
    lower={'cti_pct'}; metric_fields=['deposit_market_share_pct','deposit_growth_pct','casa_mix_pct','term_deposit_mix_pct','blended_cost_of_funds_pct','nim_pct','cti_pct','roa_pct','roe_pct']
    rankings=[]
    for year in years:
        subset=[r for r in rows if r['fiscal_year']==year]
        for field in metric_fields:
            available=[r for r in subset if r.get(field) is not None]
            ordered=sorted(available,key=lambda r:r[field],reverse=field not in lower)
            peers=[r[field] for r in available]
            for rank,row in enumerate(ordered,1):
                rankings.append({'fiscal_year':year,'metric':field,'institution_id':row['institution_id'],'institution_name':row['institution_name'],'value':row[field],'rank':rank,'peer_count':len(ordered),'percentile':round(_percentile(row[field],peers,field in lower),2),'source_evidence':row['source_evidence'],'ratio_evidence':row['ratio_evidence']})
    return {'schema_version':'1.0','dataset_version':dataset.get('meta',{}).get('version'),'institution_count':len(banks),'years':years,
      'metrics':rows,'rankings':rankings,
      'methodology':{'eligible_statuses':sorted(VERIFIED),'only_commercial_banks':True,'conflicting_values':'Excluded as unresolved; no source selected automatically.','roa_roe':'Net profit divided by average current and strictly adjacent prior-year assets/equity; an explicitly marked and reviewer-verified comparative/restatement may substitute for the adjacent prior closing column. No first-year proxy or non-adjacent gap filling.','market_share':'Share of deposits among covered commercial banks for that fiscal year only; coverage is incomplete and this is not a full market estimate.','deposit_mobilization_potential':'Unavailable without segment-level eligible population and baseline behavior; aggregate deposit rankings are not a mobilization estimate.','casa_term_cost_of_funds':'Unavailable unless underlying canonical CASA/term balances and pricing are present.','nim':'Unavailable without interest-earning assets and comparable interest-income basis.','missing_values':'Null with diagnostic; never treated as zero.'}}


def load_dataset(path:Path)->dict[str,Any]: return json.loads(path.read_text(encoding='utf-8'))


def main()->int:
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--input','--dataset',dest='input',type=Path,default=Path(__file__).resolve().parents[1]/'data'/'verified_dataset.json'); p.add_argument('--output',type=Path,required=True); a=p.parse_args()
    try:
        report=build_benchmarks(load_dataset(a.input)); a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); print(f"Benchmark report: {len(report['metrics'])} bank-year rows; {len(report['rankings'])} ranked values; unavailable inputs remain null. Output: {a.output}"); return 0
    except Exception as exc: print(f'[ERROR] {type(exc).__name__}: {exc}',file=__import__('sys').stderr); return 1
if __name__=='__main__': raise SystemExit(main())
