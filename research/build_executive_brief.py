#!/usr/bin/env python3
"""Build a decision-support executive brief from canonical benchmark data.

Financial benchmark outputs preserve nulls/conflicts and source coverage caveats;
the embedded campaign scenarios are synthetic assumptions only.
"""
from __future__ import annotations
import argparse, html, json, sys
from pathlib import Path
try:
    from .benchmarking_engine import build_benchmarks, load_dataset
except ImportError:
    from benchmarking_engine import build_benchmarks, load_dataset


def _fmt(value, suffix=''):
    return 'Not available' if value is None else f'{value:,.2f}{suffix}'


def build_brief(benchmarks:dict, campaign:dict)->tuple[str,str]:
    year=benchmarks['years'][-1] if benchmarks['years'] else 'No reported period'
    rows=[r for r in benchmarks['metrics'] if r['fiscal_year']==year]
    rows=sorted(rows,key=lambda r:(r['deposits_etb_millions'] is None,-(r['deposits_etb_millions'] or 0)))
    def evidence_text(row):
        refs=[]
        for metric,items in row.get('source_evidence',{}).items():
            for item in items:
                ref=f"{metric}: {item.get('source_document_id')} p.{item.get('pdf_page') or 'n/a'}"
                if ref not in refs: refs.append(ref)
        for ratio,parts in row.get('ratio_evidence',{}).items():
            for part,items in parts.items():
                for item in items:
                    ref=f"{ratio} {part}: {item.get('source_document_id')} p.{item.get('pdf_page') or 'n/a'}"
                    if ref not in refs: refs.append(ref)
        return '; '.join(refs) or 'No included verified source row'
    lines=['# Ethiopian Banking Executive Brief', '',f'**Latest fiscal year in the included verified coverage:** {year}','',
      '> Decision support, not a recommendation. Coverage is incomplete; unresolved conflicts and unverified values are excluded.','',
      '## Deposit position (covered institutions only)','','| Rank | Institution | Deposits (ETB M) | Covered-bank share | Growth | Source references |','|---:|---|---:|---:|---:|---|']
    rank=0
    for row in rows:
        if row['deposits_etb_millions'] is not None: rank+=1
        lines.append(f"| {rank if row['deposits_etb_millions'] is not None else '—'} | {row['institution_name']} | {_fmt(row['deposits_etb_millions'])} | {_fmt(row['deposit_market_share_pct'],'%')} | {_fmt(row['deposit_growth_pct'],'%')} | {evidence_text(row)} |")
    lines += ['', '## Profitability and efficiency','','| Institution | CTI | ROA | ROE | Diagnostics |','|---|---:|---:|---:|---|']
    for row in rows:
        diag='; '.join(x for x in (row.get('roa_diagnostic'),row.get('roe_diagnostic'),row.get('cti_diagnostic')) if x)
        lines.append(f"| {row['institution_name']} | {_fmt(row['cti_pct'],'%')} | {_fmt(row['roa_pct'],'%')} | {_fmt(row['roe_pct'],'%')} | {diag or '—'} |")
    lines += ['', '## Unavailable metrics / data needs','',
      '- Deposit mobilization potential is not quantified: eligible-segment populations, baseline balances/conversion, and behavioral data are unavailable.',
      '- CASA/term split and blended deposit cost are unavailable without source-level product balances and pricing.',
      '- NIM is unavailable without a comparable interest-earning-asset denominator.',
      '- ROA/ROE require strictly adjacent opening balances or an explicitly reviewer-verified adjacent comparative/restatement; gaps produce null rather than a historical proxy.',
      '- Deposit share is calculated only across included banks in the fiscal year and is not a complete-market estimate.',
      '', '## Deposit mobilization scenarios (synthetic only)','',
      'These default campaign cases are illustrative inputs, not institution-specific forecasts or campaign recommendations. Validate eligible segments, customer behavior, funding economics, risk, and comparison design before use.', '',
      '| Scenario | New funded customers | Opening incremental balance (ETB) | Net contribution (ETB) | ROI |','|---|---:|---:|---:|---:|']
    for name,case in campaign['scenarios'].items():
        lines.append(f"| {name} | {case['funded_customers']:,.0f} | {case['opening_incremental_balance_etb']:,.0f} | {case['net_contribution_etb']:,.0f} | {case['roi_pct']:.1f}% |")
    lines += ['', '## Methodology and controls','',benchmarks['methodology']['roa_roe'],benchmarks['methodology']['conflicting_values'],benchmarks['methodology']['missing_values'],'']
    markdown='\n'.join(lines)
    html_rows=''.join('<tr>'+''.join(f'<td>{html.escape(str(cell))}</td>' for cell in (row['institution_name'],_fmt(row['deposits_etb_millions']),_fmt(row['deposit_market_share_pct'],'%'),_fmt(row['deposit_growth_pct'],'%'),_fmt(row['cti_pct'],'%'),_fmt(row['roa_pct'],'%'),_fmt(row['roe_pct'],'%'),evidence_text(row)))+'</tr>' for row in rows)
    html_scenarios=''.join('<tr>'+''.join(f'<td>{html.escape(str(cell))}</td>' for cell in (name,f"{case['funded_customers']:,.0f}",f"{case['opening_incremental_balance_etb']:,.0f}",f"{case['net_contribution_etb']:,.0f}",f"{case['roi_pct']:.1f}%"))+'</tr>' for name,case in campaign['scenarios'].items())
    page='<!doctype html><meta charset="utf-8"><title>Ethiopian Banking Executive Brief</title><style>body{font:16px system-ui;max-width:1100px;margin:2rem auto;color:#172b4d}table{border-collapse:collapse;width:100%;margin:1rem 0}th,td{border:1px solid #ccd4dd;padding:.5rem;text-align:left}th{background:#edf2f7}.warning{background:#fff4df;padding:1rem}</style><h1>Ethiopian Banking Executive Brief</h1><p class="warning"><b>Decision support only.</b> Coverage is incomplete. Share is across included banks only; scenario cases are synthetic assumptions, not institution-specific projections.</p><h2>Deposit position and returns · '+html.escape(year)+'</h2><table><thead><tr><th>Institution</th><th>Deposits ETB M</th><th>Covered-bank share</th><th>Growth</th><th>CTI</th><th>ROA</th><th>ROE</th><th>Source references</th></tr></thead><tbody>'+html_rows+'</tbody></table><h2>Unavailable / limitations</h2><ul><li>Deposit mobilization potential is not quantified without eligible-segment populations and baseline conversion/balance behavior.</li><li>CASA/term split and blended funding cost: unavailable without product balances and prices.</li><li>NIM: unavailable without interest-earning assets.</li><li>ROA/ROE: adjacent-year balances or reviewer-verified adjacent comparative columns only; no gap filling.</li><li>Unresolved source conflicts are excluded.</li></ul><h2>Deposit mobilization scenarios · synthetic</h2><table><thead><tr><th>Scenario</th><th>Funded</th><th>Opening balance ETB</th><th>Net ETB</th><th>ROI</th></tr></thead><tbody>'+html_scenarios+'</tbody></table><p>Validate actual inputs and comparison design; no campaign recommendation is implied.</p>'
    return markdown,page


def main()->int:
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--input',type=Path,default=Path(__file__).resolve().parents[1]/'data'/'verified_dataset.json'); p.add_argument('--output-dir',type=Path,required=True); a=p.parse_args()
    try:
        benchmarks=build_benchmarks(load_dataset(a.input)); sys.path.insert(0,str(Path(__file__).resolve().parents[1])); from scripts.run_deposit_campaign_simulation import simulate
        campaign=simulate(); md,html_page=build_brief(benchmarks,campaign); a.output_dir.mkdir(parents=True,exist_ok=True)
        (a.output_dir/'executive_brief.md').write_text(md+'\n',encoding='utf-8'); (a.output_dir/'executive_brief.html').write_text(html_page+'\n',encoding='utf-8')
        (a.output_dir/'benchmarking.json').write_text(json.dumps(benchmarks,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(f"Executive brief written to {a.output_dir}; {len(benchmarks['metrics'])} bank-year rows, {len(benchmarks['rankings'])} available rankings. Synthetic campaign scenarios clearly labeled."); return 0
    except Exception as exc: print(f'[ERROR] {type(exc).__name__}: {exc}',file=sys.stderr); return 1
if __name__=='__main__': raise SystemExit(main())
