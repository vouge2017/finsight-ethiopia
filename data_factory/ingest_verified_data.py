#!/usr/bin/env python3
"""Guarded additive ingestion of explicitly approved candidate observations.

Default is a dry run. Writing is restricted to this repository's canonical JSON,
requires --apply, and runs the full historical dataset regression gate before and
after. Existing observations are never updated or deleted.
"""
from __future__ import annotations
import argparse, hashlib, json, subprocess, sys, tempfile, re
from pathlib import Path
from typing import Any
ROOT=Path(__file__).resolve().parents[1]
CANONICAL=ROOT/'data'/'verified_dataset.json'
CHECK=ROOT/'scripts'/'check_dataset_regression.js'


def merge_approved(dataset: dict[str,Any], approved: dict[str,Any]) -> tuple[dict[str,Any],dict[str,int]]:
    institutions={x['id'] for x in dataset.get('institutions',[])}
    sources={x['id'] for x in dataset.get('source_documents',[])}
    existing_sources=list(dataset.get('source_documents',[]))
    source_map={x['id']:x for x in existing_sources}
    accepted_sources=[]
    for source in approved.get('source_documents',[]):
        if not source.get('review',{}).get('human_approved') or not source.get('review',{}).get('auditor') or not source.get('review',{}).get('approved_at_utc'):
            raise ValueError('New source documents require explicit human approval, auditor, and timestamp')
        if not re.fullmatch(r'[0-9a-fA-F]{64}',str(source.get('review',{}).get('source_sha256') or '')): raise ValueError('New source document requires reviewer-verified SHA-256')
        required=('id','institution_id','title','fiscal_year','statement_basis','type','status')
        if any(not source.get(k) for k in required): raise ValueError('Approved source document missing required canonical metadata')
        if source['institution_id'] not in institutions: raise ValueError(f"Unknown institution_id for source document: {source['institution_id']}")
        clean={k:v for k,v in source.items() if k!='review'}
        if source['id'] in source_map:
            if source_map[source['id']]!=clean: raise ValueError(f"Source document ID collision: {source['id']}")
        else:
            source_map[source['id']]=clean; accepted_sources.append(clean)
    sources.update(source_map)
    existing=list(dataset.get('observations',[]))
    by_key={(x.get('institution_id'),x.get('source_document_id'),x.get('fiscal_year'),x.get('metric')):x for x in existing}
    added=0; skipped=0; incoming=approved.get('observations',[])
    for raw in incoming:
        review=raw.get('review',{})
        if not review.get('human_approved') or not review.get('auditor') or not review.get('approved_at_utc'):
            raise ValueError('Every incoming observation must carry explicit human approval, auditor identity, and approval timestamp')
        if not re.fullmatch(r'[0-9a-fA-F]{64}',str(review.get('source_sha256') or '')):
            raise ValueError('Every incoming observation must carry a verified 64-character source SHA-256')
        if raw.get('verification_status') not in ('verified_audited','verified_narrative'): raise ValueError('Incoming observations must carry an approved verified_audited or verified_narrative status')
        if raw.get('institution_id') not in institutions: raise ValueError(f"Unknown institution_id: {raw.get('institution_id')}")
        if raw.get('source_document_id') not in sources: raise ValueError(f"Unknown source_document_id: {raw.get('source_document_id')}")
        if raw.get('value') is None: raise ValueError('Approved observation value cannot be missing; missing remains null and is not ingested')
        if not raw.get('metric') or not raw.get('fiscal_year') or not raw.get('pdf_page') or not raw.get('statement_or_section') or not raw.get('verbatim_line_item'):
            raise ValueError('Observation is missing a required metric/period/page/section/line-item citation field')
        key=(raw['institution_id'],raw['source_document_id'],raw['fiscal_year'],raw['metric'])
        if key in by_key:
            prior=by_key[key]
            if prior.get('value')==raw.get('value') and str(prior.get('pdf_page'))==str(raw.get('pdf_page')):
                skipped+=1; continue
            raise ValueError(f'Conflicting observation already exists for key {key}; overwrite is prohibited')
        record={k:v for k,v in raw.items() if k not in ('id','review')}
        seed=json.dumps({k:record.get(k) for k in ('institution_id','source_document_id','fiscal_year','metric','value','pdf_page')},sort_keys=True,separators=(',',':'))
        record['id']='obs_ingest_'+hashlib.sha256(seed.encode()).hexdigest()[:20]
        record['review']=raw['review']
        existing.append(record); by_key[key]=record; added+=1
    result=dict(dataset); result['observations']=existing; result['source_documents']=existing_sources+accepted_sources
    return result,{'incoming':len(incoming),'added':added,'skipped_exact_duplicates':skipped,'sources_added':len(accepted_sources),'total_observations':len(existing)}


def _gate(dataset_path: Path) -> None:
    subprocess.run(['node',str(CHECK),f'--dataset={dataset_path.resolve()}'],cwd=ROOT,check=True,text=True)


def ingest(approved_path:Path,dataset_path:Path,apply:bool=False)->dict[str,Any]:
    approved=json.loads(approved_path.read_text(encoding='utf-8'))
    dataset=json.loads(dataset_path.read_text(encoding='utf-8'))
    _gate(dataset_path)
    merged,stats=merge_approved(dataset,approved)
    changed=stats['added']>0 or stats['sources_added']>0
    if not apply or not changed:
        return {'dry_run':not apply,'changed':False,'stats':stats,'message':'No dataset file was modified.' if not apply else 'No additions required.'}
    original=dataset_path.read_bytes()
    internal=dataset_path.resolve()==CANONICAL.resolve()
    generated=[ROOT/'data'/'verified_dataset.js',ROOT/'data'/'dashen.csv',ROOT/'data'/'wegagen.csv',ROOT/'data'/'boa.csv',ROOT/'data'/'sources.csv'] if internal else []
    backups={path:(path.read_bytes() if path.exists() else None) for path in generated}
    try:
        with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=dataset_path.parent,delete=False,suffix='.tmp') as f:
            json.dump(merged,f,ensure_ascii=False,indent=2); f.write('\n'); temp=Path(f.name)
        temp.replace(dataset_path)
        _gate(dataset_path)
        if internal:
            subprocess.run(['node',str(ROOT/'scripts'/'build_data.js')],cwd=ROOT,check=True,capture_output=True,text=True)
            _gate(dataset_path)
    except Exception:
        dataset_path.write_bytes(original)
        for path,content in backups.items():
            if content is None:
                if path.exists(): path.unlink()
            else: path.write_bytes(content)
        raise
    return {'dry_run':False,'changed':True,'stats':stats,'message':'Additive canonical update passed regression gates.'}


def main()->int:
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--approved',type=Path,required=True,help='approved_observations.json from the human review step'); p.add_argument('--dataset',type=Path,default=CANONICAL); p.add_argument('--apply',action='store_true',help='Write additions to repository canonical data (otherwise dry-run)'); a=p.parse_args()
    try:
        result=ingest(a.approved.expanduser().resolve(),a.dataset.expanduser().resolve(),a.apply); print(json.dumps(result,indent=2)); return 0
    except Exception as exc: print(f'[ERROR] {type(exc).__name__}: {exc}',file=sys.stderr); return 1
if __name__=='__main__': raise SystemExit(main())
