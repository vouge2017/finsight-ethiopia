#!/usr/bin/env node
/* Structural and evidence-reconciliation checks for candidate advisory packets. */
const fs = require('fs');
const PENDING = new Set(['extracted_pending_review', 'synthetic_demo']);
const TRUSTED = new Set(['verified_audited', 'verified_narrative']);

function validatePacket(packet) {
  const errors = [];
  const add = (where, message) => errors.push(`${where}: ${message}`);
  if (!packet || typeof packet !== 'object' || Array.isArray(packet)) return { ok: false, errors: ['packet: expected a JSON object'] };
  if (packet.schema_version !== '1.0') add('schema_version', 'expected 1.0');
  if (packet.artifact_type !== 'finsight_advisory_evidence_packet') add('artifact_type', 'unexpected packet type');
  if (packet.artifact_status !== 'candidate_evidence_not_a_publication') add('artifact_status', 'packet must remain explicitly non-publication');
  if (!/^\d{4}\/\d{2}$/.test(packet.fiscal_year || '')) add('fiscal_year', 'expected YYYY/YY');
  if (!packet.guardrails || packet.guardrails.industry_market_share_computed !== false) add('guardrails', 'market-share calculation must remain explicitly disabled');
  if (!packet.guardrails || packet.guardrails.unresolved_conflicts_have_null_value !== true) add('guardrails', 'unresolved conflict suppression must be asserted');
  if (!packet.guardrails || packet.guardrails.pending_review_values_are_not_selected !== true) add('guardrails', 'pending-review exclusion must be asserted');
  if (!packet.guardrails || packet.guardrails.derived_estimates_require_explicit_label !== true) add('guardrails', 'estimate labeling must be asserted');
  if (!packet.guardrails || packet.guardrails.requires_financial_and_editorial_review_before_publication !== true) add('guardrails', 'human review before publication must be required');
  if (!Array.isArray(packet.records)) add('records', 'expected an array');
  const records = Array.isArray(packet.records) ? packet.records : [];
  const recordIds = new Set();
  let observationCount = 0;
  for (const [ri, record] of records.entries()) {
    const rp = `records[${ri}]`;
    if (!record || typeof record !== 'object') { add(rp, 'expected object'); continue; }
    if (!record.institution_id || !record.institution_name) add(rp, 'institution id and name are required');
    if (recordIds.has(record.institution_id)) add(rp, `duplicate institution record ${record.institution_id}`);
    recordIds.add(record.institution_id);
    if (record.fiscal_year !== packet.fiscal_year) add(rp, 'fiscal year differs from packet');
    if (!Array.isArray(record.source_documents)) add(rp, 'source_documents must be an array');
    const sources = new Map((Array.isArray(record.source_documents) ? record.source_documents : []).map(d => [d.id, d]));
    if (sources.size !== (record.source_documents || []).length) add(rp, 'duplicate source-document IDs');
    for (const [si, source] of (Array.isArray(record.source_documents) ? record.source_documents : []).entries()) {
      if (!source || !source.id || !source.title) add(`${rp}.source_documents[${si}]`, 'source id and title are required');
    }
    if (!Array.isArray(record.metrics)) { add(rp, 'metrics must be an array'); continue; }
    const metrics = new Set();
    for (const [mi, item] of record.metrics.entries()) {
      const mp = `${rp}.metrics[${mi}]`;
      if (!item || typeof item !== 'object') { add(mp, 'expected object'); continue; }
      if (!item.metric) add(mp, 'metric name is required');
      if (metrics.has(item.metric)) add(mp, `duplicate metric ${item.metric}`);
      metrics.add(item.metric);
      if (!Array.isArray(item.alternatives)) add(mp, 'alternatives must be an array');
      const alternatives = Array.isArray(item.alternatives) ? item.alternatives : [];
      observationCount += alternatives.length;
      const values = new Set();
      const alternativeById = new Map();
      for (const [ai, alt] of alternatives.entries()) {
        const ap = `${mp}.alternatives[${ai}]`;
        if (!alt || typeof alt !== 'object') { add(ap, 'expected object'); continue; }
        if (!alt.observation_id) add(ap, 'observation_id is required');
        if (alternativeById.has(alt.observation_id)) add(ap, `duplicate observation ${alt.observation_id}`);
        alternativeById.set(alt.observation_id, alt);
        if (!alt.source_document_id || !sources.has(alt.source_document_id)) add(ap, 'source document must exist in record source_documents');
        if (!alt.document_title) add(ap, 'source document title is required');
        if (alt.value !== null && alt.value !== undefined) {
          if (typeof alt.value !== 'number' || !Number.isFinite(alt.value)) add(ap, 'value must be a finite number or null');
          else values.add(alt.value);
        }
      }
      const conflict = values.size > 1;
      if (conflict) {
        if (item.value !== null) add(mp, 'unresolved conflicting values must have null selected value');
        if (item.evidence_state !== 'conflict_excluded' || item.verification_status !== 'conflicting_sources') add(mp, 'conflict must be labeled conflict_excluded/conflicting_sources');
        if (item.selected_observation_id !== null) add(mp, 'conflict cannot select an observation');
      } else if (item.selected_observation_id !== null && item.selected_observation_id !== undefined) {
        const chosen = alternativeById.get(item.selected_observation_id);
        if (!chosen) add(mp, 'selected observation must be present in alternatives');
        else {
          if (item.value !== chosen.value) add(mp, 'selected value differs from selected source observation');
          if (item.verification_status !== chosen.verification_status) add(mp, 'verification status differs from selected observation');
          if (PENDING.has(chosen.verification_status) && item.value !== null) add(mp, 'pending/synthetic observation cannot be exposed as selected value');
          if (item.citation && item.citation.source_document_id !== chosen.source_document_id) add(mp, 'citation source differs from selected observation');
        }
      } else if (item.value !== null && item.value !== undefined) add(mp, 'non-null value requires selected observation provenance');
      if (item.evidence_state === 'pending_review_excluded' && item.value !== null) add(mp, 'pending-review metric must have null selected value');
      if (item.verification_status === 'derived_estimated' && item.evidence_state !== 'derived_or_estimated_label_required') add(mp, 'derived estimate must remain explicitly labeled');
      if (item.value !== null && item.value !== undefined) {
        if (!item.citation || !item.citation.source_document_id || !sources.has(item.citation.source_document_id)) add(mp, 'selected non-null value needs a source citation in source_documents');
      }
      if (item.citation && item.citation.source_document_id && !sources.has(item.citation.source_document_id)) add(mp, 'citation source is absent from source_documents');
      if (item.value === null && item.selected_observation_id === null && !item.citation && !['conflict_excluded', 'missing_or_pending', 'pending_review_excluded', 'synthetic_demo_excluded'].includes(item.evidence_state)) add(mp, 'null metric must state why it is unavailable');
    }
  }
  const coverage = packet.coverage || {};
  if (coverage.institutions_with_observations !== records.length) add('coverage', 'institution count does not match records');
  if (coverage.observation_records !== observationCount) add('coverage', 'observation count does not match alternatives');
  if (!Number.isInteger(coverage.canonical_institution_count) || coverage.canonical_institution_count < records.length) add('coverage', 'invalid canonical institution count');
  return { ok: errors.length === 0, errors };
}

function main(argv = process.argv.slice(2)) {
  const file = argv[0];
  if (!file || file === '--help' || file === '-h') {
    console.log('Usage: node scripts/validate_advisory_evidence.js <candidate-packet.json>');
    return file ? 0 : 2;
  }
  try {
    const packet = JSON.parse(fs.readFileSync(file, 'utf8'));
    const result = validatePacket(packet);
    if (result.ok) { console.log('PASS: candidate evidence packet structure and source reconciliation are valid.'); return 0; }
    console.error(`FAIL: ${result.errors.length} evidence packet issue(s):\n${result.errors.map(e => `- ${e}`).join('\n')}`);
    return 1;
  } catch (e) { console.error(`Unable to validate evidence packet: ${e.message}`); return 2; }
}
if (require.main === module) process.exitCode = main();
module.exports = { validatePacket, main };
