#!/usr/bin/env python3
"""Run a deterministic, synthetic retail-deposit campaign illustration (ETB).

Defaults are demo assumptions, not Ethiopian bank/customer observations or a recommendation.
"""
from __future__ import annotations
import argparse, csv, html, json, sys

DEFAULTS = {
    "eligible_customers": 10000, "reach_rate_pct": 50, "response_rate_pct": 12,
    "funding_rate_pct": 45, "average_initial_balance_etb": 18000,
    "retention_rate_pct": 55, "average_holding_months": 7,
    "net_contribution_margin_pct": 4.2, "incentive_per_funded_customer_etb": 150,
    "marketing_cost_etb": 350000, "implementation_cost_etb": 180000,
    "casa_mix_pct": 70, "term_mix_pct": 30, "casa_cost_pct": 2, "term_cost_pct": 8,
    "branch_target_pct": 60, "digital_target_pct": 40,
}
SCENARIOS = {"Conservative":(.7,.9,.85), "Base":(1,1,1), "Optimistic":(1.25,1.05,1.1)}


def simulate(p=DEFAULTS):
    funding_cost = (p['casa_mix_pct']*p['casa_cost_pct'] + p['term_mix_pct']*p['term_cost_pct']) / 100
    output={"status":"synthetic_illustration_unverified","assumptions":dict(p),"blended_cost_of_funds_pct":funding_cost,
      "channel_mix_valid":p['branch_target_pct']+p['digital_target_pct']==100,"scenarios":{},
      "guardrail":"Planning estimates only. Validate actual funding costs, eligibility, customer behavior, risk and comparison design before decision.",
      "impact_evaluation":{"method":"not_run","note":"Provide reviewed treatment/comparison before-after observations to estimate DiD; pre/post alone is descriptive, not causal."}}
    for name,(conv,ret,hold) in SCENARIOS.items():
        reached=p['eligible_customers']*p['reach_rate_pct']/100
        responding=reached*p['response_rate_pct']/100
        funded=min(responding,responding*p['funding_rate_pct']/100*conv)
        balance=funded*p['average_initial_balance_etb']
        retention=min(100,p['retention_rate_pct']*ret)
        months=min(12,p['average_holding_months']*hold)
        exposure=balance*retention/100*months/12
        contribution=exposure*p['net_contribution_margin_pct']/100
        costs=funded*p['incentive_per_funded_customer_etb']+p['marketing_cost_etb']+p['implementation_cost_etb']
        net=contribution-costs
        output['scenarios'][name]={"reached_customers":reached,"responding_customers":responding,"funded_customers":funded,
          "opening_incremental_balance_etb":balance,"deposit_exposure_etb_years":exposure,"estimated_contribution_etb":contribution,
          "campaign_cost_etb":costs,"net_contribution_etb":net,"roi_pct":net/costs*100 if costs else None,
          "cost_of_funds_pct":funding_cost}
    return output


def export_csv(result, path):
    from pathlib import Path
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    fields=['scenario','funded_customers','opening_incremental_balance_etb','deposit_exposure_etb_years','estimated_contribution_etb','campaign_cost_etb','net_contribution_etb','roi_pct','cost_of_funds_pct','status']
    with path.open('w',newline='',encoding='utf-8-sig') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields,extrasaction='ignore'); writer.writeheader()
        for name, row in result['scenarios'].items(): writer.writerow({'scenario':name,**row,'status':result['status']})
    return path


def export_html(result, path):
    from pathlib import Path
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    rows=''.join('<tr>'+''.join(f'<td>{html.escape(str(v))}</td>' for v in [name,row['funded_customers'],row['opening_incremental_balance_etb'],row['estimated_contribution_etb'],row['campaign_cost_etb'],row['net_contribution_etb'],row['roi_pct']])+'</tr>' for name,row in result['scenarios'].items())
    document='<!doctype html><meta charset="utf-8"><title>Retail deposit campaign simulation</title><h1>Retail deposit campaign simulation</h1><p><strong>Synthetic illustration; not a bank forecast or recommendation.</strong></p><p>Blended cost of funds: '+html.escape(str(result['blended_cost_of_funds_pct']))+'% · Channel mix valid: '+html.escape(str(result['channel_mix_valid']))+'</p><table border="1"><thead><tr><th>Scenario</th><th>Funded customers</th><th>Opening balance ETB</th><th>Contribution ETB</th><th>Cost ETB</th><th>Net ETB</th><th>ROI %</th></tr></thead><tbody>'+rows+'</tbody></table><p>'+html.escape(result['guardrail'])+'</p><p>'+html.escape(result['impact_evaluation']['note'])+'</p>'
    path.write_text(document+'\n',encoding='utf-8'); return path


def export_png(result, path):
    try: from PIL import Image, ImageDraw
    except ImportError as exc: raise RuntimeError('PNG export requires Pillow; install data_factory/requirements.txt') from exc
    from pathlib import Path
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    lines=['Retail deposit campaign · Synthetic illustration',f"Blended cost of funds: {result['blended_cost_of_funds_pct']:.2f}%",'']
    for name,row in result['scenarios'].items():
        lines += [f"{name}: funded {row['funded_customers']:,.0f} | net ETB {row['net_contribution_etb']:,.0f} | ROI {row['roi_pct']:.1f}%"]
    lines += ['', 'Assumptions are illustrative; not a forecast or campaign recommendation.']
    image=Image.new('RGB',(1200,340+len(lines)*8),'white'); draw=ImageDraw.Draw(image); y=24
    for line in lines: draw.text((28,y),line,fill='#17324d'); y+=32
    image.save(path); return path


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',help='Optional JSON output file; otherwise print JSON to stdout when no export selected')
    parser.add_argument('--output-dir',default='18_Advisor_Reports',help='Export directory (default: 18_Advisor_Reports)')
    parser.add_argument('--csv',action='store_true',help='Export scenario summary CSV')
    parser.add_argument('--html',action='store_true',help='Export standalone HTML summary')
    parser.add_argument('--png',action='store_true',help='Export PNG summary (requires Pillow)')
    args=parser.parse_args(); result=simulate(); written=[]
    if args.output:
        from pathlib import Path
        path=Path(args.output); path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8'); written.append(path)
    out=__import__('pathlib').Path(args.output_dir)
    try:
        for enabled,extension,func in ((args.csv,'csv',export_csv),(args.html,'html',export_html),(args.png,'png',export_png)):
            if enabled: written.append(func(result,out/f'deposit_campaign_simulation.{extension}'))
    except (RuntimeError, OSError) as exc:
        print(f'[ERROR] Campaign export failed: {exc}',file=sys.stderr); raise SystemExit(1)
    if written: print('Campaign simulation exports: '+'; '.join(str(path) for path in written))
    elif not args.output: print(json.dumps(result,indent=2))

if __name__=='__main__': main()
