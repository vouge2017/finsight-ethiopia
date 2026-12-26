#!/usr/bin/env python3
"""Run a deterministic, synthetic retail-deposit campaign illustration (ETB).

Defaults are demo assumptions, not Ethiopian bank/customer observations or a recommendation.
"""
from __future__ import annotations
import argparse, csv, json, sys

DEFAULTS = {
    "eligible_customers": 10000, "reach_rate_pct": 50,
    "funding_rate_pct": 45, "average_initial_balance_etb": 18000,
    "retention_rate_pct": 55, "average_holding_months": 7,
    "asset_yield_pct": 13.5, "incentive_per_funded_customer_etb": 150,
    "marketing_cost_etb": 350000, "implementation_cost_etb": 180000,
    "casa_mix_pct": 70, "term_mix_pct": 30, "casa_cost_pct": 2, "term_cost_pct": 8,
    "branch_target_pct": 60, "digital_target_pct": 40,
}
SCENARIOS = {"Conservative":(.70,.90,.85), "Base":(1,1,1), "Optimistic":(1.25,1.10,1.1)}


def simulate(p=DEFAULTS):
    funding_cost = (p['casa_mix_pct']*p['casa_cost_pct'] + p['term_mix_pct']*p['term_cost_pct']) / 100
    output={"status":"synthetic_illustration_unverified","assumptions":dict(p),"blended_cost_of_funds_pct":funding_cost,
      "channel_mix_valid":p['branch_target_pct']+p['digital_target_pct']==100,"scenarios":{},
      "guardrail":"Planning estimates only. Validate actual funding costs, eligibility, customer behavior, risk and comparison design before decision.",
      "impact_evaluation":{"method":"not_run","note":"Provide reviewed treatment/comparison before-after observations to estimate DiD; pre/post alone is descriptive, not causal."}}
    for name,(conv,ret,hold) in SCENARIOS.items():
        reached=p['eligible_customers']*p['reach_rate_pct']/100
        funded=min(reached,reached*p['funding_rate_pct']/100*conv)
        balance=funded*p['average_initial_balance_etb']
        retention=min(100,p['retention_rate_pct']*ret)
        months=min(12,p['average_holding_months']*hold)
        exposure=balance*retention/100*months/12
        asset_yield=float(p.get('asset_yield_pct',p.get('net_contribution_margin_pct',13.5)))
        contribution=exposure*(asset_yield-funding_cost)/100
        costs=funded*p['incentive_per_funded_customer_etb']+p['marketing_cost_etb']+p['implementation_cost_etb']
        net=contribution-costs
        output['scenarios'][name]={"reached_customers":reached,"responding_customers":funded,"funded_customers":funded,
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
    defaults=json.dumps(result['assumptions'])
    document='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>FinSight | ALCO Deposit Economics</title><style>
:root{--bg:#f8fafc;--panel:#fff;--ink:#0f172a;--muted:#64748b;--line:#e2e8f0;--navy:#0f172a;--blue:#2563eb}*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:13px/1.5 Inter,system-ui,sans-serif;font-variant-numeric:tabular-nums}.top{background:var(--navy);color:white;padding:16px 22px}.top strong{letter-spacing:.1em}.wrap{padding:18px;max-width:1440px;margin:auto}.notice{border-left:3px solid #f59e0b;padding:10px;background:#fffbeb;color:#78350f}.layout{display:grid;grid-template-columns:300px 1fr;gap:14px}.panel{background:var(--panel);border:1px solid var(--line);border-radius:5px;padding:14px;margin-bottom:14px}h2{font-size:13px;text-transform:uppercase;letter-spacing:.08em;margin:0 0 12px}.control{display:grid;grid-template-columns:1fr;gap:5px;margin:9px 0}.control label{color:var(--muted);display:flex;justify-content:space-between;gap:8px}.control output{color:var(--ink);font-weight:700}input{width:100%;accent-color:var(--blue)}details{border-bottom:1px solid var(--line);padding:9px 0}summary{font-weight:700;cursor:pointer;color:var(--ink)}.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}.card{border:1px solid var(--line);padding:11px;border-radius:4px}.card b{font-size:18px;display:block}.small{color:var(--muted);font-size:11px}.table{width:100%;border-collapse:collapse}.table td,.table th{padding:8px;border-bottom:1px solid var(--line);text-align:right}.table td:first-child,.table th:first-child{text-align:left}.matrix td{min-width:105px;text-align:center!important}.cell{padding:9px 5px}.pos{background:#dcfce7}.neg{background:#fee2e2}.near{background:#fef3c7}.positive{color:#047857}.negative{color:#b91c1c}.warning{color:#b45309}.matrix .small{color:#334155;font-weight:650}.bridge{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}.bar{height:10px;background:#dbeafe}.bar i{display:block;height:100%;background:#2563eb}.bar i.positive{background:#059669}.bar i.negative{background:#dc2626}.bar i.warning{background:#d97706}.theme{float:right}@media(max-width:850px){.layout{grid-template-columns:1fr}.cards,.bridge{grid-template-columns:repeat(2,1fr)}}@media print{.controls,.theme{display:none!important}body{background:white}.panel{break-inside:avoid}.wrap{max-width:none}}
</style><header class="top"><strong>FINSIGHT / ALCO & RETAIL DEPOSIT UNIT ECONOMICS</strong><span class="small"> · SYNTHETIC PLANNING MODEL</span><button class="theme" onclick="print()">Print board pack</button></header><main class="wrap"><p class="notice"><b>Illustrative only.</b> Not a bank forecast, verified customer behavior, pricing proposal, or campaign recommendation. Before/after movement is not causal impact; DiD requires reviewed treatment and comparison groups.</p><div class="layout"><aside class="panel controls"><h2>Live assumptions</h2><div id="controls"></div></aside><section><div class="panel"><h2>Funding economics · live base case</h2><div class="cards" id="cards"></div></div><div class="panel"><h2>Funding Cost & Spread Bridge</h2><div id="bridge"></div></div><div class="panel"><h2>2-Way Sensitivity · Average Balance × Retention / CASA Mix</h2><div class="small">Green = positive modeled net contribution · red = negative · amber = near breakeven. The sign-change boundary is the modeled breakeven frontier; values are model outputs, not sourced estimates.</div><div style="overflow:auto"><table class="table matrix" id="matrix"></table></div></div><div class="panel"><h2>Conservative / Base / Optimistic</h2><table class="table" id="scenarios"></table><p class="small">DiD readiness: NOT READY — define eligible treatment and comparison cohorts, pre-period outcome, launch date, contamination controls, and sample sufficiency before causal claims.</p></div></section></div></main><script>
const base='''+defaults+''';const groups=[['1. Funnel & Reach',[['eligible_customers','Eligible segment size',1,1000000,1000],['reach_rate_pct','Reach %',1,100,1],['funding_rate_pct','Conversion %',0,100,1],['average_initial_balance_etb','Avg initial balance',100,500000,1000],['average_holding_months','Holding months',1,12,1],['retention_rate_pct','Retention %',1,100,1]]],['2. Product Mix & Rates',[['casa_mix_pct','CASA mix %',0,100,1],['casa_cost_pct','CASA funding cost %',0,30,.25],['term_cost_pct','Term funding cost %',0,30,.25],['asset_yield_pct','Asset yield %',0,40,.25]]],['3. Fixed & Acquisition Costs',[['marketing_cost_etb','Marketing costs',0,100000000,10000],['implementation_cost_etb','Implementation costs',0,100000000,10000],['incentive_per_funded_customer_etb','Incentive per funded',0,100000,50]]]];let p={...base};const isMoney=k=>k.includes('_etb'),fmtInput=(k,v)=>isMoney(k)?'ETB '+Math.round(v).toLocaleString('en-US'):Number(v).toLocaleString('en-US',{maximumFractionDigits:2});function inputs(){document.querySelector('#controls').innerHTML=groups.map(([title,fields])=>`<details open><summary>${title}</summary>${fields.map(([k,label,min,max,step])=>`<div class="control"><label for="${k}">${label}<output id="out-${k}">${fmtInput(k,p[k])}</output></label><input id="${k}" data-k="${k}" type="range" min="${min}" max="${max}" step="${step}" value="${p[k]}"></div>`).join('')}</details>`).join('');document.querySelectorAll('[data-k]').forEach(e=>e.oninput=()=>{p[e.dataset.k]=Number(e.value);document.querySelector('#out-'+e.dataset.k).value=fmtInput(e.dataset.k,e.value);render()})}function calc(balance=p.average_initial_balance_etb,ret=p.retention_rate_pct,casa=p.casa_mix_pct,hold=p.average_holding_months,fundFactor=1){ret=Math.min(100,ret);hold=Math.min(12,hold);let funded=p.eligible_customers*p.reach_rate_pct/100*p.funding_rate_pct/100*fundFactor;funded=Math.min(p.eligible_customers*p.reach_rate_pct/100,funded);let principal=funded*balance,term=100-casa,cof=(casa*p.casa_cost_pct+term*p.term_cost_pct)/100,exposure=principal*ret/100*hold/12,gross=exposure*(p.asset_yield_pct-cof)/100,cost=p.marketing_cost_etb+p.implementation_cost_etb+funded*p.incentive_per_funded_customer_etb,net=gross-cost;return {funded,principal,cof,spread:p.asset_yield_pct-cof,exposure,gross,cost,net,roi:cost?net/cost*100:null,payback:gross>0?cost/(gross/hold):null}}const money=n=>'ETB '+Math.round(n||0).toLocaleString('en-US'),percent=n=>n==null?'—':Number(n).toFixed(2)+'%';function render(){let c=calc();document.querySelector('#cards').innerHTML=[['Blended CoF',percent(c.cof),null],['Net spread',percent(c.spread),c.spread],['Net contribution',money(c.net),c.net],['Modeled ROI',percent(c.roi),c.roi]].map(x=>`<div class="card"><span class="small">${x[0]}</span><b class="${x[2]==null?'':((x[0]==='Net spread'&&Math.abs(x[2])<.25)||(x[0]==='Modeled ROI'&&Math.abs(x[2])<5)||(x[0]==='Net contribution'&&Math.abs(x[2])<p.marketing_cost_etb*.05))?'warning':x[2]>0?'positive':'negative'}">${x[1]}</b></div>`).join('');document.querySelector('#bridge').innerHTML=`<div class="bridge">${[['Blended cost of funds',Math.round(c.cof*100)+' bps'],['Asset yield',Math.round(p.asset_yield_pct*100)+' bps'],['Net spread over CoF',Math.round(c.spread*100)+' bps'],['Payback',c.payback?c.payback.toFixed(1)+' months':'Not reached']].map(x=>`<div class="card"><span class="small">${x[0]}</span><b>${x[1]}</b></div>`).join('')}</div><p>Acquisition cost per ETB 1M mobilized: <b>${c.principal?money(c.cost/(c.principal/1000000)):'—'}</b> · Principal: ${money(c.principal)} · Contribution before costs: ${money(c.gross)}</p><p class="small">ROI scale indicator (capped at 100%); use the signed KPI above.</p><div class="bar"><i class="${Math.abs(c.roi||0)<5?'warning':c.roi>0?'positive':'negative'}" style="width:${Math.min(100,Math.abs(c.roi||0))}%"></i></div>`;let balances=[p.average_initial_balance_etb*.6,p.average_initial_balance_etb*.8,p.average_initial_balance_etb,p.average_initial_balance_etb*1.2,p.average_initial_balance_etb*1.4],holds=[3,6,9,12];document.querySelector('#matrix').innerHTML=`<thead><tr><th>Avg Balance ETB · Holding months (CASA fixed ${p.casa_mix_pct}%)</th>`+holds.map(v=>`<th>${v} months</th>`).join('')+'</tr></thead><tbody>'+balances.map(b=>`<tr><th>${money(b)}</th>${holds.map(h=>{let x=calc(b,p.retention_rate_pct,p.casa_mix_pct,h);let cl=Math.abs(x.net)<p.marketing_cost_etb*.05?'near':x.net>=0?'pos':'neg';return `<td class="cell ${cl}">${money(x.net)}<br><span class="small">ROI ${percent(x.roi)}</span></td>`}).join('')}</tr>`).join('')+'</tbody>';let scenarios=[['Conservative',.70,.90,.85],['Base',1,1,1],['Optimistic',1.25,1.10,1.1]];document.querySelector('#scenarios').innerHTML='<thead><tr><th>Scenario</th><th>Funded</th><th>CoF</th><th>Spread</th><th>Net contribution</th><th>ROI</th></tr></thead><tbody>'+scenarios.map(([n,f,r,h])=>{let x=calc(p.average_initial_balance_etb,p.retention_rate_pct*r,p.casa_mix_pct,p.average_holding_months*h,f);return `<tr><td>${n}</td><td>${Math.round(x.funded).toLocaleString()}</td><td>${percent(x.cof)}</td><td>${percent(x.spread)}</td><td>${money(x.net)}</td><td>${percent(x.roi)}</td></tr>`}).join('')+'</tbody>'}inputs();render();</script></html>'''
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
