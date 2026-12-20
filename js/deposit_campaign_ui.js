/* UI helpers for the deposit campaign decision case builder. */
const campaignActions = [
  { activity: 'Confirm segment eligibility, baseline and safeguards', owner: 'Campaign / Risk lead', due: '', budget: 0, status: 'Planned' },
  { activity: 'Run limited activation pilot and record actual spend', owner: 'Branch / Digital lead', due: '', budget: 0, status: 'Planned' },
  { activity: 'Review conversion, retention and comparison design', owner: 'Analytics / Finance', due: '', budget: 0, status: 'Planned' }
];
let campaignExampleLoaded = false;
const campaignInputs = {
  eligible_customers: 'campEligible', reach_rate_pct: 'campReach', response_rate_pct: 'campResponse', funding_rate_pct: 'campFunding',
  average_initial_balance_etb: 'campBalance', retention_rate_pct: 'campRetention', average_holding_months: 'campHolding',
  net_contribution_margin_pct: 'campMargin', incentive_per_funded_customer_etb: 'campIncentive',
  marketing_cost_etb: 'campMarketing', implementation_cost_etb: 'campImplementation'
};
function campaignValue(id) {
  const el = document.getElementById(id);
  return el && el.value !== undefined ? String(el.value) : '';
}
function campaignNumber(id) {
  const raw = campaignValue(id).trim();
  return raw === '' ? NaN : Number(raw);
}
function campaignInputValues() {
  const result = {};
  Object.entries(campaignInputs).forEach(([field, id]) => { result[field] = campaignNumber(id); });
  return result;
}
function campaignStressValues() {
  const get = prefix => ({
    conversion_multiplier: campaignNumber(`camp${prefix}Conversion`),
    retention_multiplier: campaignNumber(`camp${prefix}Retention`),
    holding_multiplier: campaignNumber(`camp${prefix}Holding`)
  });
  return { conservative: get('Low'), base: get('Base'), optimistic: get('High') };
}
function campaignMoney(value) {
  return Number.isFinite(value) ? 'ETB ' + new Intl.NumberFormat('en-ET', { maximumFractionDigits: 0 }).format(value) : '—';
}
function campaignNumberText(value, places = 1) {
  return Number.isFinite(value) ? new Intl.NumberFormat('en-ET', { maximumFractionDigits: places }).format(value) : '—';
}
function campaignEsc(value) {
  return typeof esc === 'function' ? esc(String(value == null ? '' : value)) : String(value == null ? '' : value).replace(/[&<>"']/g, c => ({ '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;' }[c]));
}
function renderCampaignActions() {
  const body = document.getElementById('campaignActions');
  if (!body) return;
  body.innerHTML = campaignActions.map((a, i) => `<tr>
    <td><input aria-label="Activity ${i + 1}" value="${campaignEsc(a.activity)}" oninput="updateCampaignAction(${i},'activity',this.value)"></td>
    <td><input aria-label="Owner role ${i + 1}" value="${campaignEsc(a.owner)}" oninput="updateCampaignAction(${i},'owner',this.value)"></td>
    <td><input aria-label="Due date ${i + 1}" type="date" value="${campaignEsc(a.due)}" onchange="updateCampaignAction(${i},'due',this.value)"></td>
    <td><input aria-label="Budget ETB ${i + 1}" type="number" min="0" value="${campaignEsc(a.budget)}" oninput="updateCampaignAction(${i},'budget',this.value)"></td>
    <td><select aria-label="Action status ${i + 1}" onchange="updateCampaignAction(${i},'status',this.value)">${['Planned','In progress','Complete','Blocked'].map(s => `<option ${a.status === s ? 'selected' : ''}>${s}</option>`).join('')}</select></td>
    <td><button type="button" class="campaign-actions-remove" aria-label="Remove action ${i + 1}" onclick="removeCampaignAction(${i})">Remove</button></td>
  </tr>`).join('');
}
function updateCampaignAction(index, field, value) {
  if (!campaignActions[index]) return;
  campaignActions[index][field] = field === 'budget' ? (value === '' ? 0 : Number(value)) : value;
  renderCampaignCase();
}
function addCampaignAction() {
  campaignActions.push({ activity: '', owner: '', due: '', budget: 0, status: 'Planned' });
  renderCampaignActions();
  renderCampaignCase();
}
function removeCampaignAction(index) {
  if (campaignActions.length <= 1) return;
  campaignActions.splice(index, 1);
  renderCampaignActions();
  renderCampaignCase();
}
function loadSyntheticCampaignExample() {
  const values = {
    campEligible: 10000, campReach: 50, campResponse: 12, campFunding: 45,
    campBalance: 18000, campRetention: 55, campHolding: 7, campMargin: 4.2,
    campIncentive: 150, campMarketing: 350000, campImplementation: 180000
  };
  Object.entries(values).forEach(([id, value]) => { document.getElementById(id).value = value; });
  document.getElementById('campLowConversion').value = 0.7;
  document.getElementById('campLowRetention').value = 0.9;
  document.getElementById('campLowHolding').value = 0.85;
  document.getElementById('campBaseConversion').value = 1;
  document.getElementById('campBaseRetention').value = 1;
  document.getElementById('campBaseHolding').value = 1;
  document.getElementById('campHighConversion').value = 1.25;
  document.getElementById('campHighRetention').value = 1.05;
  document.getElementById('campHighHolding').value = 1.1;
  document.getElementById('campProblem').value = 'Illustrative question: new accounts grow faster than balances. Actual institution-level evidence has not been linked to this synthetic customer scenario.';
  document.getElementById('campHypothesis').value = 'Test whether an opt-in activation proposition improves funded-account conversion and retained average balance versus a comparable group.';
  document.getElementById('campEvidence').value = 'Synthetic example only; no customer evidence. Add reviewed public bank-level source citations separately.';
  document.getElementById('campGaps').value = 'Need actual eligible population, baseline funding, balance distribution, retention, costs, approvals and a comparison design.';
  campaignExampleLoaded = true;
  renderCampaignCase();
}
function renderCampaignCase() {
  const body = document.getElementById('campaignResults');
  if (!body || !globalThis.FinSightDepositCampaign) return;
  const model = globalThis.FinSightDepositCampaign;
  const result = model.calculateCampaignCase(campaignInputValues(), campaignStressValues());
  const validation = document.getElementById('campValidation');
  if (!result.ok) {
    validation.innerHTML = `<span style="color:var(--red)"><strong>Cannot calculate:</strong> ${campaignEsc([...new Set(result.errors)].join('; '))}</span>`;
    body.innerHTML = '<tr><td colspan="8">Correct assumptions to compare scenarios.</td></tr>';
    document.getElementById('campaignBrief').innerHTML = '<strong>Decision status:</strong> incomplete assumptions; no recommendation generated.';
    return;
  }
  validation.innerHTML = campaignExampleLoaded
    ? '<span style="color:var(--amber)"><strong>Synthetic example loaded.</strong> Demonstration assumptions only; not actual customer data, a forecast, or a validated bank margin.</span>'
    : '<span class="muted">User-entered aggregate assumptions. Values are not independently verified; blank values must be completed before a business case is relied on.</span>';
  const labels = { conservative: 'Conservative', base: 'Base', optimistic: 'Optimistic' };
  body.innerHTML = Object.entries(result.scenarios).map(([name, r]) => `<tr>
    <td><strong>${labels[name]}</strong><br><span class="small muted">×${campaignNumberText(r.assumptions.conversion_multiplier,2)} convert · ×${campaignNumberText(r.assumptions.retention_multiplier,2)} retain · ×${campaignNumberText(r.assumptions.holding_multiplier,2)} hold</span></td>
    <td class="num">${campaignNumberText(r.funded_customers,0)}</td><td class="num">${campaignNumberText(r.deposit_exposure_etb_years,0)}</td>
    <td class="num">${campaignMoney(r.estimated_contribution_etb)}</td><td class="num">${campaignMoney(r.total_cost_etb)}</td>
    <td class="num"><strong>${campaignMoney(r.net_contribution_etb)}</strong></td>
    <td class="num">${r.roi_pct === null ? 'N/A (no cost)' : campaignNumberText(r.roi_pct,1) + '%'}</td>
    <td class="num">${r.break_even_margin_pct === null ? 'N/A' : campaignNumberText(r.break_even_margin_pct,2) + '%'}</td>
  </tr>`).join('');
  const base = result.scenarios.base;
  const status = campaignValue('campHypothesisStatus');
  const caseName = campaignEsc(campaignValue('campName') || 'Untitled campaign case');
  const recommendations = campaignValue('campDecision').trim();
  const caution = 'This is a deterministic assumption scenario, not a validated forecast or approval. A positive model result does not prove incremental impact or recoverable peer gap.';
  document.getElementById('campaignBrief').innerHTML = `<strong>${caseName}</strong><br>
    <strong>Hypothesis status:</strong> ${campaignEsc(status)}. <strong>Base case:</strong> ${campaignNumberText(base.funded_customers,0)} funded accounts; ${campaignMoney(base.retained_balance_at_horizon_etb)} retained balance at horizon; ${campaignMoney(base.estimated_contribution_etb)} estimated contribution less ${campaignMoney(base.total_cost_etb)} total costs = <strong>${campaignMoney(base.net_contribution_etb)}</strong> net. Break-even margin: ${base.break_even_margin_pct === null ? 'not calculable' : campaignNumberText(base.break_even_margin_pct,2) + '%'}.<br>
    <strong>Decision owner:</strong> human reviewer. ${recommendations ? `<strong>Recorded option:</strong> ${campaignEsc(recommendations)}<br>` : '<strong>No management decision recorded.</strong><br>'}
    ${campaignValue('campProblem').trim() ? `<strong>Problem:</strong> ${campaignEsc(campaignValue('campProblem'))}<br>` : ''}
    ${campaignValue('campHypothesis').trim() ? `<strong>Hypothesis:</strong> ${campaignEsc(campaignValue('campHypothesis'))}<br>` : ''}
    ${campaignValue('campEvidence').trim() ? `<strong>Evidence notes (unverified text, not citations validated here):</strong> ${campaignEsc(campaignValue('campEvidence'))}<br>` : ''}
    ${campaignValue('campGaps').trim() ? `<strong>Counter-evidence / gaps:</strong> ${campaignEsc(campaignValue('campGaps'))}<br>` : ''}
    <span class="muted">${caution}</span>`;
}
function campaignCasePayload() {
  const result = globalThis.FinSightDepositCampaign.calculateCampaignCase(campaignInputValues(), campaignStressValues());
  return {
    schema_version: '1.0', artifact_type: 'finsight_deposit_campaign_decision_case',
    data_status: campaignExampleLoaded ? 'synthetic_example_assumptions' : 'user_entered_aggregate_assumptions_not_verified',
    publication_status: 'draft_internal_review_required', generated_at_utc: new Date().toISOString(),
    case: {
      name: campaignValue('campName'), initiative_type: campaignValue('campInitiativeType'), target_segment_label: campaignValue('campSegment'),
      proposition_and_message_draft: campaignValue('campProposition'), channels_and_contact_plan: campaignValue('campChannels'),
      problem: campaignValue('campProblem'), hypothesis: campaignValue('campHypothesis'),
      evidence_notes_unverified: campaignValue('campEvidence'), counter_evidence_and_gaps: campaignValue('campGaps'),
      hypothesis_status: campaignValue('campHypothesisStatus'), decision_checkpoint: campaignValue('campCheckpoint'),
      assumptions: campaignInputValues(), scenario_stress_multipliers: campaignStressValues(),
      results: result, implementation_actions: campaignActions.map(a => ({ ...a })),
      monitoring_targets_and_actuals: {
        new_funded_accounts: { target: campaignNumber('kpiTargetAccounts'), actual: campaignNumber('kpiActualAccounts') },
        incremental_average_balance_etb: { target: campaignNumber('kpiTargetBalance'), actual: campaignNumber('kpiActualBalance') },
        retention_90d_pct: { target: campaignNumber('kpiTargetRetention'), actual: campaignNumber('kpiActualRetention') },
        spend_etb: { target: campaignNumber('kpiTargetSpend'), actual: campaignNumber('kpiActualSpend') }
      },
      management_decision: campaignValue('campDecision'), risks_and_approvals: campaignValue('campRisks'), next_review: campaignValue('campNextReview')
    },
    model_limitations: [
      'User-entered planning assumptions only; not a customer or account record.',
      'Deposit balances are not revenue. Contribution is ETB-years multiplied by a user-provided annual net contribution margin.',
      'Average retention share over holding period is simplified; concentration, attrition timing and balance distributions are not modeled.',
      'Before/after differences and target attainment are descriptive, not causal impact.',
      'No peer gap is treated as guaranteed recoverable deposits; no financial, compliance, or management approval is implied.'
    ]
  };
}
function exportCampaignCase() {
  const payload = campaignCasePayload();
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = 'finsight-deposit-campaign-case.json';
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}
renderCampaignActions();
if (typeof module !== 'undefined' && module.exports) {
  module.exports = { campaignActions, campaignInputs, campaignInputValues, campaignStressValues, addCampaignAction, removeCampaignAction, updateCampaignAction, loadSyntheticCampaignExample, renderCampaignCase, campaignCasePayload, exportCampaignCase };
}
