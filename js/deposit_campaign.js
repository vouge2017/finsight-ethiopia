/* Deterministic planning model for user-entered deposit campaign scenarios.
 * Amounts are ETB unless stated. These are estimates, not customer/account facts.
 */
(function (root) {
  'use strict';

  const FIELDS = [
    'eligible_customers', 'reach_rate_pct', 'response_rate_pct', 'funding_rate_pct',
    'average_initial_balance_etb', 'retention_rate_pct', 'average_holding_months',
    'net_contribution_margin_pct', 'incentive_per_funded_customer_etb',
    'marketing_cost_etb', 'implementation_cost_etb'
  ];

  function validateInputs(input) {
    const errors = [];
    for (const field of FIELDS) {
      const value = Number(input[field]);
      if (!Number.isFinite(value)) errors.push(`${field} must be a finite number`);
      else if (field !== 'net_contribution_margin_pct' && value < 0) errors.push(`${field} must be non-negative`);
    }
    for (const field of ['reach_rate_pct', 'response_rate_pct', 'funding_rate_pct', 'retention_rate_pct']) {
      const value = Number(input[field]);
      if (Number.isFinite(value) && value > 100) errors.push(`${field} cannot exceed 100`);
    }
    const holding = Number(input.average_holding_months);
    if (Number.isFinite(holding) && holding > 12) errors.push('average_holding_months cannot exceed the 12-month evaluation horizon');
    return errors;
  }

  function calculateScenario(input, stress = {}) {
    const errors = validateInputs(input);
    const conversionMultiplier = stress.conversion_multiplier === undefined ? 1 : Number(stress.conversion_multiplier);
    const retentionMultiplier = stress.retention_multiplier === undefined ? 1 : Number(stress.retention_multiplier);
    const holdingMultiplier = stress.holding_multiplier === undefined ? 1 : Number(stress.holding_multiplier);
    for (const [name, value] of Object.entries({ conversion_multiplier: conversionMultiplier, retention_multiplier: retentionMultiplier, holding_multiplier: holdingMultiplier })) {
      if (!Number.isFinite(value) || value < 0 || value > 5) errors.push(`${name} must be between 0 and 5`);
    }
    if (errors.length) return { ok: false, errors };

    const eligible = Number(input.eligible_customers);
    const reached = eligible * Number(input.reach_rate_pct) / 100;
    const responses = reached * Number(input.response_rate_pct) / 100;
    const funded = Math.min(responses, responses * Number(input.funding_rate_pct) / 100 * conversionMultiplier);
    const startBalance = funded * Number(input.average_initial_balance_etb);
    const retentionPct = Math.min(100, Number(input.retention_rate_pct) * retentionMultiplier);
    const holdingMonths = Math.min(12, Number(input.average_holding_months) * holdingMultiplier);
    const retainedBalanceAtHorizon = startBalance * retentionPct / 100;
    // Approximate deposit exposure in ETB-years; retention is an average retained share
    // over the stated average holding period, not an extra annual revenue stream.
    const balanceYears = startBalance * retentionPct / 100 * holdingMonths / 12;
    const contribution = balanceYears * Number(input.net_contribution_margin_pct) / 100;
    const perCustomerIncentives = funded * Number(input.incentive_per_funded_customer_etb);
    const fixedCosts = Number(input.marketing_cost_etb) + Number(input.implementation_cost_etb);
    const totalCost = perCustomerIncentives + fixedCosts;
    const netContribution = contribution - totalCost;
    const roiPct = totalCost > 0 ? netContribution / totalCost * 100 : null;
    const breakEvenMarginPct = balanceYears > 0 ? totalCost / balanceYears * 100 : null;
    const unitContributionBeforeIncentive = funded > 0 ? contribution / funded - Number(input.incentive_per_funded_customer_etb) : null;
    const breakEvenFundedCustomers = unitContributionBeforeIncentive > 0 ? fixedCosts / unitContributionBeforeIncentive : null;

    return {
      ok: true,
      assumptions: { ...input, ...stress, conversion_multiplier: conversionMultiplier, retention_multiplier: retentionMultiplier, holding_multiplier: holdingMultiplier, effective_retention_rate_pct: retentionPct, effective_holding_months: holdingMonths },
      reached_customers: reached,
      responding_customers: responses,
      funded_customers: funded,
      opening_incremental_balance_etb: startBalance,
      retained_balance_at_horizon_etb: retainedBalanceAtHorizon,
      deposit_exposure_etb_years: balanceYears,
      estimated_contribution_etb: contribution,
      incentive_cost_etb: perCustomerIncentives,
      fixed_costs_etb: fixedCosts,
      total_cost_etb: totalCost,
      net_contribution_etb: netContribution,
      roi_pct: roiPct,
      break_even_margin_pct: breakEvenMarginPct,
      break_even_funded_customers: breakEvenFundedCustomers,
    };
  }

  function calculateCampaignCase(input, stresses) {
    const cases = {};
    for (const name of ['conservative', 'base', 'optimistic']) {
      cases[name] = calculateScenario(input, (stresses && stresses[name]) || {});
    }
    return { ok: Object.values(cases).every(result => result.ok), errors: Object.values(cases).flatMap(result => result.errors || []), scenarios: cases };
  }

  function buildCampaignStructure(input) {
    const casa = Number(input.casa_mix_pct), term = Number(input.term_mix_pct);
    const casaCost = Number(input.casa_cost_pct), termCost = Number(input.term_cost_pct);
    const errors = [];
    if (![casa, term, casaCost, termCost].every(Number.isFinite)) errors.push('Mix and funding costs must be finite numbers');
    if (Number.isFinite(casa) && Number.isFinite(term) && Math.abs(casa + term - 100) > 0.001) errors.push('CASA and term mix must sum to 100%');
    if (errors.length) return { ok: false, errors };
    return { ok: true, mix: { casa_pct: casa, term_pct: term }, blended_cost_of_funds_pct: casa * casaCost / 100 + term * termCost / 100,
      channel_targets: { branch_pct: Number(input.branch_target_pct), digital_pct: Number(input.digital_target_pct) },
      channel_mix_valid: Number(input.branch_target_pct) + Number(input.digital_target_pct) === 100 };
  }

  function evaluateImpact(data) {
    const out = { method: data && data.method || 'pre_post', estimate: null, diagnostics: [], interpretation: 'Descriptive; not causal without a valid comparison design.' };
    if (!data) return out;
    if (data.method === 'difference_in_differences') {
      const vals = [data.treatment_before, data.treatment_after, data.comparison_before, data.comparison_after].map(Number);
      if (vals.some(v => !Number.isFinite(v))) out.diagnostics.push('Four finite group-period observations are required.');
      else out.estimate = (vals[1] - vals[0]) - (vals[3] - vals[2]);
    } else {
      const before = Number(data.before), after = Number(data.after);
      if (Number.isFinite(before) && Number.isFinite(after)) out.estimate = after - before;
      else out.diagnostics.push('Finite before and after values are required.');
    }
    return out;
  }

  function buildExecutiveDashboard(caseData) {
    return { schema_version: '1.0', title: 'Retail Deposit Mobilization Decision Dashboard',
      panels: ['problem_diagnosis', 'hypothesis_evaluation', 'campaign_structure', 'scenario_comparison', 'impact_evaluation'],
      data_status: 'user_entered_estimates_unverified', campaign: caseData || null,
      guardrails: ['CASA and term mix explicitly shown', 'Branch and digital targets explicitly shown', 'Scenario values are estimates, not commitments', 'Impact estimates require reviewed baseline and comparison design'] };
  }

  function buildExecutiveAdvisory(data) {
    const scenarios = data && data.scenarios || {};
    return { audience: 'retail_banking_executive', status: 'decision_support_not_approval', diagnosis: data && data.diagnosis || null,
      hypotheses: data && data.hypotheses || [], recommended_next_steps: data && data.next_steps || [],
      scenario_summary: Object.fromEntries(Object.entries(scenarios).map(([key, value]) => [key, value && value.ok ? { net_contribution_etb: value.net_contribution_etb, roi_pct: value.roi_pct } : null])),
      impact: evaluateImpact(data && data.impact), caveat: 'Validate assumptions, funding costs, eligibility, safeguards, and evaluation design before authorizing a campaign.' };
  }

  const api = { FIELDS, validateInputs, calculateScenario, calculateCampaignCase, buildCampaignStructure, evaluateImpact, buildExecutiveDashboard, buildExecutiveAdvisory };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.FinSightDepositCampaign = api;
})(typeof globalThis !== 'undefined' ? globalThis : window);
