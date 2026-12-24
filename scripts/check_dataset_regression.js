#!/usr/bin/env node
/*
 * Fail CI if an existing canonical source/institution/observation is removed or
 * silently edited. Additions are allowed. Baseline changes are explicit and
 * must be reviewed with the financial-data change that caused them.
 */
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');

const ROOT = path.resolve(__dirname, '..');
const DATA_PATH = path.join(ROOT, 'data', 'verified_dataset.json');
const BASELINE_PATH = path.join(ROOT, 'data', 'dataset_regression_baseline.json');

function canonical(value) {
  if (Array.isArray(value)) return value.map(canonical);
  if (value && typeof value === 'object') {
    return Object.fromEntries(Object.keys(value).sort().map(key => [key, canonical(value[key])]));
  }
  return value;
}

function fingerprint(value) {
  return crypto.createHash('sha256').update(JSON.stringify(canonical(value))).digest('hex');
}

function keyedFingerprints(records, kind) {
  const result = {};
  for (const record of records || []) {
    const id = record && record.id;
    if (typeof id !== 'string' || !id) throw new Error(`${kind} record has no stable id`);
    if (Object.prototype.hasOwnProperty.call(result, id)) throw new Error(`Duplicate ${kind} id: ${id}`);
    result[id] = fingerprint(record);
  }
  return Object.fromEntries(Object.entries(result).sort(([a], [b]) => a.localeCompare(b)));
}

function coverageCounts(observations) {
  const groups = {};
  const metrics = {};
  const statuses = {};
  for (const o of observations || []) {
    const group = `${o.institution_id}|${o.fiscal_year}`;
    groups[group] = (groups[group] || 0) + 1;
    metrics[o.metric] = (metrics[o.metric] || 0) + 1;
    statuses[o.verification_status] = (statuses[o.verification_status] || 0) + 1;
  }
  return {
    institution_year_groups: Object.fromEntries(Object.entries(groups).sort(([a], [b]) => a.localeCompare(b))),
    metric_counts: Object.fromEntries(Object.entries(metrics).sort(([a], [b]) => a.localeCompare(b))),
    verification_status_counts: Object.fromEntries(Object.entries(statuses).sort(([a], [b]) => a.localeCompare(b))),
  };
}

function createBaseline(dataset, reason) {
  if (!reason || reason.trim().length < 12) throw new Error('Baseline generation requires --reason with at least 12 characters for review history');
  const observations = dataset.observations || [];
  const coverage = coverageCounts(observations);
  return {
    schema_version: 1,
    dataset_name: dataset.meta && dataset.meta.name || 'FinSight canonical dataset',
    baseline_status: 'initial_measured_snapshot_review_required',
    baseline_reason: reason.trim(),
    baseline_owner_approval: null,
    source_file: 'data/verified_dataset.json',
    source_dataset_sha256: fingerprint(dataset),
    metadata_fingerprint: fingerprint(dataset.meta || {}),
    counts: {
      institutions: (dataset.institutions || []).length,
      source_documents: (dataset.source_documents || []).length,
      observations: observations.length,
      populated_observations: observations.filter(o => o.value !== null && o.value !== undefined).length,
      institution_year_groups: Object.keys(coverage.institution_year_groups).length,
    },
    institution_fingerprints: keyedFingerprints(dataset.institutions, 'institution'),
    source_document_fingerprints: keyedFingerprints(dataset.source_documents, 'source document'),
    observation_fingerprints: keyedFingerprints(observations, 'observation'),
    ...coverage,
  };
}

function compareBaseline(dataset, baseline) {
  const errors = [];
  if (baseline.metadata_fingerprint && fingerprint(dataset.meta || {}) !== baseline.metadata_fingerprint) {
    errors.push('Dataset metadata changed; review units, null policy, verification-status definitions, and baseline provenance');
  }
  const currentSets = {
    institution_fingerprints: keyedFingerprints(dataset.institutions, 'institution'),
    source_document_fingerprints: keyedFingerprints(dataset.source_documents, 'source document'),
    observation_fingerprints: keyedFingerprints(dataset.observations, 'observation'),
  };
  const labels = {
    institution_fingerprints: 'institution',
    source_document_fingerprints: 'source document',
    observation_fingerprints: 'observation',
  };
  for (const [field, current] of Object.entries(currentSets)) {
    const previous = baseline[field] || {};
    const label = labels[field];
    for (const id of Object.keys(previous)) {
      if (!Object.prototype.hasOwnProperty.call(current, id)) errors.push(`Removed ${label}: ${id}`);
      else if (current[id] !== previous[id]) errors.push(`Changed ${label} fingerprint: ${id}; review and intentionally update baseline if approved`);
    }
  }

  const counts = {
    institutions: (dataset.institutions || []).length,
    source_documents: (dataset.source_documents || []).length,
    observations: (dataset.observations || []).length,
    populated_observations: (dataset.observations || []).filter(o => o.value !== null && o.value !== undefined).length,
  };
  for (const [key, prior] of Object.entries(baseline.counts || {})) {
    if (key in counts && counts[key] < prior) errors.push(`Count decreased for ${key}: baseline ${prior}, current ${counts[key]}`);
  }

  const coverage = coverageCounts(dataset.observations);
  for (const [key, prior] of Object.entries(baseline.institution_year_groups || {})) {
    const current = coverage.institution_year_groups[key] || 0;
    if (current < prior) errors.push(`Institution-year coverage decreased for ${key}: baseline ${prior}, current ${current}`);
  }
  for (const [metric, prior] of Object.entries(baseline.metric_counts || {})) {
    const current = coverage.metric_counts[metric] || 0;
    if (current < prior) errors.push(`Metric observation count decreased for ${metric}: baseline ${prior}, current ${current}`);
  }
  return { errors, counts, coverage };
}

function readJson(file) {
  return JSON.parse(fs.readFileSync(file, 'utf8'));
}

function main(argv = process.argv.slice(2)) {
  const args = [...argv];
  const write = args.includes('--write-baseline');
  const reasonArg = args.find(arg => arg.startsWith('--reason='));
  const reason = reasonArg ? reasonArg.slice('--reason='.length) : '';
  const datasetArg = args.find(arg => arg.startsWith('--dataset='));
  const datasetPath = datasetArg ? path.resolve(datasetArg.slice('--dataset='.length)) : DATA_PATH;
  const dataset = readJson(datasetPath);
  if (write) {
    const baseline = createBaseline(dataset, reason);
    fs.writeFileSync(BASELINE_PATH, JSON.stringify(baseline, null, 2) + '\n');
    console.log(`Wrote measured dataset regression baseline: ${path.relative(ROOT, BASELINE_PATH)}`);
    console.log(`Status: ${baseline.baseline_status}; owner approval is not inferred.`);
    return 0;
  }
  if (!fs.existsSync(BASELINE_PATH)) {
    console.error(`Missing regression baseline: ${path.relative(ROOT, BASELINE_PATH)}`);
    return 2;
  }
  const baseline = readJson(BASELINE_PATH);
  if (baseline.schema_version !== 1) {
    console.error(`Unsupported baseline schema_version: ${baseline.schema_version}`);
    return 2;
  }
  const result = compareBaseline(dataset, baseline);
  console.log(`Dataset regression check: ${result.counts.observations} observations, ${result.counts.source_documents} source documents, ${result.counts.institutions} institution records`);
  console.log(`Baseline status: ${baseline.baseline_status}; additions are allowed; edits/removals require a reviewed baseline update.`);
  if (result.errors.length) {
    console.error(`FAIL: ${result.errors.length} regression issue(s):`);
    result.errors.slice(0, 100).forEach(error => console.error(`- ${error}`));
    if (result.errors.length > 100) console.error(`... ${result.errors.length - 100} more`);
    return 1;
  }
  console.log('PASS: no baseline source, observation, or coverage regressions detected.');
  return 0;
}

if (require.main === module) process.exitCode = main();

module.exports = { canonical, fingerprint, keyedFingerprints, coverageCounts, createBaseline, compareBaseline, main };
