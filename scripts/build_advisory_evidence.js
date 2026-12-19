#!/usr/bin/env node
/* Deterministic read-only adapter: canonical observations -> cited evidence packet.
 * This is an input artifact for future advisory outputs, not a report or approval.
 */
const fs = require('fs');
const path = require('path');

const DATA_PATH = path.join(__dirname, '..', 'data', 'verified_dataset.json');
const ALLOWED_STATUSES = new Set(['verified_audited', 'verified_narrative', 'derived_estimated', 'extracted_pending_review', 'synthetic_demo']);

function buildAdvisoryEvidence(dataset, options = {}) {
  const fiscalYear = options.fiscalYear;
  if (!fiscalYear || !/^\d{4}\/\d{2}$/.test(fiscalYear)) throw new Error('Provide a fiscal year in YYYY/YY format');
  const requested = options.institutionIds ? new Set(options.institutionIds) : null;
  const institutions = new Map((dataset.institutions || []).map(i => [i.id, i]));
  const documents = new Map((dataset.source_documents || []).map(d => [d.id, d]));
  const candidates = (dataset.observations || []).filter(o => o.fiscal_year === fiscalYear && (!requested || requested.has(o.institution_id)));
  const byInstitution = new Map();
  for (const obs of candidates) {
    if (!institutions.has(obs.institution_id)) throw new Error(`Observation ${obs.id} has unknown institution ${obs.institution_id}`);
    if (!documents.has(obs.source_document_id)) throw new Error(`Observation ${obs.id} has unknown source document ${obs.source_document_id}`);
    if (!ALLOWED_STATUSES.has(obs.verification_status)) throw new Error(`Observation ${obs.id} has unrecognized verification status ${obs.verification_status}`);
    if (!byInstitution.has(obs.institution_id)) byInstitution.set(obs.institution_id, []);
    byInstitution.get(obs.institution_id).push(obs);
  }

  const records = [...byInstitution.entries()].sort(([a], [b]) => a.localeCompare(b)).map(([institutionId, observations]) => {
    const institution = institutions.get(institutionId);
    const metricGroups = new Map();
    for (const obs of observations) {
      if (!metricGroups.has(obs.metric)) metricGroups.set(obs.metric, []);
      metricGroups.get(obs.metric).push(obs);
    }
    const metrics = [...metricGroups.entries()].sort(([a], [b]) => a.localeCompare(b)).map(([metric, group]) => {
      const valued = group.filter(o => o.value !== null && o.value !== undefined);
      const distinct = new Set(valued.map(o => Number(o.value)));
      const conflicting = distinct.size > 1;
      const selected = conflicting ? null : [...group].sort((a, b) => {
        const aHasValue = a.value !== null && a.value !== undefined;
        const bHasValue = b.value !== null && b.value !== undefined;
        if (aHasValue !== bHasValue) return Number(bHasValue) - Number(aHasValue);
        const aTrusted = ['verified_audited', 'verified_narrative'].includes(a.verification_status);
        const bTrusted = ['verified_audited', 'verified_narrative'].includes(b.verification_status);
        if (aTrusted !== bTrusted) return Number(bTrusted) - Number(aTrusted);
        return Number(!!a.is_comparative) - Number(!!b.is_comparative) || String(a.id).localeCompare(String(b.id));
      })[0];
      const isPending = selected && ['extracted_pending_review', 'synthetic_demo'].includes(selected.verification_status);
      const eligible = !!selected && !conflicting && !isPending && selected.value !== null && selected.value !== undefined;
      const selectedDoc = eligible ? documents.get(selected.source_document_id) : null;
      let evidenceState;
      if (conflicting) evidenceState = 'conflict_excluded';
      else if (isPending && selected.verification_status === 'synthetic_demo') evidenceState = 'synthetic_demo_excluded';
      else if (isPending) evidenceState = 'pending_review_excluded';
      else if (!selected || selected.value === null || selected.value === undefined) evidenceState = 'missing_or_pending';
      else if (selected.verification_status === 'derived_estimated') evidenceState = 'derived_or_estimated_label_required';
      else evidenceState = 'reported_observation_with_citation';
      return {
        metric,
        value: eligible ? selected.value : null,
        raw_value: eligible ? selected.raw_value : null,
        raw_unit: eligible ? selected.raw_unit : null,
        verification_status: conflicting ? 'conflicting_sources' : (eligible ? selected.verification_status : null),
        evidence_state: evidenceState,
        selected_observation_id: eligible ? selected.id : null,
        selected_is_comparative: eligible ? !!selected.is_comparative : null,
        citation: eligible ? {
          source_document_id: selected.source_document_id,
          document_title: selectedDoc.title,
          source_url: selectedDoc.url || null,
          fiscal_year: selected.fiscal_year,
          statement_basis: selectedDoc.statement_basis || 'not_specified',
          statement_or_section: selected.statement_or_section || null,
          pdf_page: selected.pdf_page || null,
          printed_page: selected.printed_page || null,
          verbatim_line_item: selected.verbatim_line_item || null,
        } : null,
        alternatives: group.map(o => {
          const d = documents.get(o.source_document_id);
          return {
            observation_id: o.id,
            value: o.value,
            source_document_id: o.source_document_id,
            document_title: d.title,
            source_url: d.url || null,
            pdf_page: o.pdf_page || null,
            printed_page: o.printed_page || null,
            is_comparative: !!o.is_comparative,
            verification_status: o.verification_status,
            notes: o.notes || null,
          };
        }),
      };
    });
    const sourceIds = [...new Set(observations.map(o => o.source_document_id))].sort();
    return {
      institution_id: institution.id,
      institution_name: institution.name,
      sector: institution.sector || null,
      tier: institution.tier || null,
      fiscal_year: fiscalYear,
      source_documents: sourceIds.map(id => {
        const d = documents.get(id);
        return { id, title: d.title, url: d.url || null, period_end_date: d.period_end_date || null, statement_basis: d.statement_basis || 'not_specified', status: d.status || null };
      }),
      metrics,
    };
  });

  if (requested) {
    const unknown = [...requested].filter(id => !institutions.has(id));
    if (unknown.length) throw new Error(`Unknown institution id(s): ${unknown.join(', ')}`);
  }
  return {
    schema_version: '1.0',
    artifact_type: 'finsight_advisory_evidence_packet',
    artifact_status: 'candidate_evidence_not_a_publication',
    generated_by: 'deterministic local adapter; no AI or network calls',
    fiscal_year: fiscalYear,
    units: dataset.meta && dataset.meta.units || {},
    coverage: { institutions_with_observations: records.length, observation_records: candidates.length, canonical_institution_count: institutions.size },
    guardrails: {
      unresolved_conflicts_have_null_value: true,
      pending_review_values_are_not_selected: true,
      derived_estimates_require_explicit_label: true,
      industry_market_share_computed: false,
      requires_financial_and_editorial_review_before_publication: true,
    },
    records,
  };
}

function parseArgs(argv) {
  const options = { fiscalYear: null, institutionIds: null, output: null, overwrite: false };
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === '--year') options.fiscalYear = argv[++i];
    else if (argv[i] === '--institutions') options.institutionIds = (argv[++i] || '').split(',').filter(Boolean);
    else if (argv[i] === '--output') options.output = argv[++i];
    else if (argv[i] === '--overwrite') options.overwrite = true;
    else if (argv[i] === '--help' || argv[i] === '-h') options.help = true;
    else throw new Error(`Unknown argument: ${argv[i]}`);
  }
  return options;
}

function main(argv = process.argv.slice(2)) {
  try {
    const options = parseArgs(argv);
    if (options.help) {
      console.log('Usage: node scripts/build_advisory_evidence.js --year YYYY/YY [--institutions id,id] [--output file.json [--overwrite]]');
      console.log('No output path writes JSON to stdout. The artifact remains a candidate evidence packet, not a publication.');
      return 0;
    }
    const packet = buildAdvisoryEvidence(JSON.parse(fs.readFileSync(DATA_PATH, 'utf8')), options);
    const output = JSON.stringify(packet, null, 2) + '\n';
    if (!options.output) process.stdout.write(output);
    else {
      const outPath = path.resolve(options.output);
      if (fs.existsSync(outPath) && !options.overwrite) throw new Error(`Refusing to overwrite ${outPath}; pass --overwrite after review or select a new file`);
      fs.mkdirSync(path.dirname(outPath), { recursive: true });
      fs.writeFileSync(outPath, output, { flag: options.overwrite ? 'w' : 'wx' });
      console.log(`Wrote candidate evidence packet: ${outPath}`);
    }
    return 0;
  } catch (error) {
    console.error(`Evidence packet failed: ${error.message}`);
    return 2;
  }
}

if (require.main === module) process.exitCode = main();
module.exports = { buildAdvisoryEvidence, parseArgs, main };
