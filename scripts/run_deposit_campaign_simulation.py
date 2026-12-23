#!/usr/bin/env python3
"""Run a deterministic, synthetic retail-deposit campaign illustration (ETB).

Defaults are demo assumptions, not Ethiopian bank/customer observations or a recommendation.
"""
from __future__ import annotations
import argparse, json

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


def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--output',help='Optional JSON output file; otherwise print to stdout'); args=parser.parse_args()
    result=simulate(); text=json.dumps(result,indent=2)
    if args.output:
        from pathlib import Path
        path=Path(args.output); path.parent.mkdir(parents=True,exist_ok=True); path.write_text(text+'\n',encoding='utf-8'); print(f"Synthetic campaign simulation written to {path}")
    else: print(text)

if __name__=='__main__': main()
