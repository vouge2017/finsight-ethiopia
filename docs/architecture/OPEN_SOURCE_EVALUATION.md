# Open-Source Technical Evaluation: Hire-Your-McK

**Status:** Preliminary source review — founder/advisor decision required; no adoption approved
**Review date:** 2026-12-19
**External repository:** [brianlee0113/hire-your-mck](https://github.com/brianlee0113/hire-your-mck)
**Reviewed revision:** `main` at `2b393bc611f60e5f052c3ccb0157936045c11f8b` (2026-11-30)
**Latest tagged release at review:** [v1.4.0](https://github.com/brianlee0113/hire-your-mck/releases/tag/v1.4.0) (2026-11-27)

> This is a read-only technical, licensing, and product-fit assessment. External code was inspected, not installed or executed. It is not legal advice, a security audit, a benchmark, a procurement approval, or permission to incorporate code. No FinSight application code, financial data, or DF-01 implementation was changed for this assessment. Findings are proposed for founder/advisor review before any external component is implemented or copied.

## Executive summary

Hire-Your-McK is a Python/Claude-oriented consulting presentation-generation project, not a financial data platform or financial-analysis engine. At the reviewed commit it contains two materially distinct paths:

1. A root `src/` text-to-PowerPoint application with a Claude API-backed converter and optional multi-agent pipeline, plus Python-PPTX rendering.
2. A separately structured `renderer/` storyline-spec renderer that produces editable PPTX charts/shapes and a source/calculation workbook; its CLI consumes JSON and does not call a model. The included `tools/spec/check.py` is a substantial deterministic specification checker, and `tools/spec/verify.py` re-fetches public sources to compare excerpts.

The repo's own code is MIT licensed. PyPI metadata for the declared Python packages shows permissive licenses for the principal runtime dependencies checked. That is a promising preliminary commercial-use posture, but **not a complete legal clearance**: transitive dependency closure, package/runtime license notices, fonts, sample/reference assets, third-party content, model/provider terms, and attribution obligations have not been exhaustively audited. Optional PDF verification dependency PyMuPDF is dual-licensed AGPL-3.0 or commercial; avoid it in a proprietary distribution unless counsel confirms the chosen license/usage path, or select an alternative.

Potentially useful *ideas* for FinSight are the data-point/source schema, visible missing-data placeholders, calculation provenance and source workbook, and machine-checkable evidence workflow. They must not replace FinSight's canonical dataset, deterministic analytics, financial definitions, human approval gates, or model-independent AI architecture. The most practical path to evaluate is an **independent adapter or prototype** that exports already-approved FinSight research facts into a report specification. Any reuse of code should be a separate, explicitly approved licensing and security task.

## 1. Repository identity, state, and structure

GitHub API metadata at review time identifies `main` as the default branch, the repository as not archived or disabled, with last push 2026-11-30. The latest release is v1.4.0 (2026-11-27). GitHub reported Python as the sole detected language; this is a detection summary, not proof that the repository contains only Python. Star/fork counts are volatile popularity signals and were not used as quality evidence.

Top-level structure at the pinned revision includes `.claude-plugin/`, `plugin/`, `skill/`, `renderer/`, `src/`, `templates/`, `tools/`, `docs/`, `README.md`, `LICENSE`, and root `requirements.txt`.

| Area | Source-level role (reviewed) |
|---|---|
| `src/main.py`, `src/converter.py`, `src/api_client.py` | CLI and text conversion; Claude Messages API client uses `ANTHROPIC_API_KEY`. |
| `src/agents/` | Strategist, data analyst, slide composer and QA critic; orchestrator runs the first two in parallel, composes, then retries QA up to twice. |
| `src/parser.py`, `src/generator.py`, `src/config.py` | Parse dot/dash slide input and generate PPTX with native charts and shapes, layouts/themes. |
| `renderer/` | Separate JSON storyline-to-PPTX/XLSX renderer, with native PowerPoint charts/shapes. |
| `tools/spec/check.py`, `tools/spec/verify.py` | Static schema/business-rule QA and optional HTTP source-excerpt recheck. |
| `docs/spec/` and `skill/` | Spec schema/examples and instructions for producing/compiling decks. |
| `tools/build_skill.py`, `plugin/` | Assemble Claude Skill/plugin artifacts and their packaged scripts. |

README describes a Claude Skill, editable PowerPoint, per-slide Excel source workbook, and Claude Code/Claude.ai workflows; it says the product was built and tested on Claude and mentions other Agent Skills-compatible agents. Treat compatibility and user-facing workflow statements as project claims; actual source shows a direct Anthropic API dependency for the root agent pipeline and no provider adapter there.

### Installation/dependency separation

- Root `requirements.txt`: `python-pptx>=1.0.0`, `anthropic>=0.40.0`, `python-dotenv>=1.0.0`, `openpyxl>=3.1`, `pillow>=9.0`.
- `tools/build_skill.py` writes the plugin renderer's `plugin/skills/hire-your-mck/scripts/requirements.txt`: `python-pptx>=1.0.0`, `openpyxl>=3.1`, `jsonschema>=4.0`, `pillow>=9.0`.
- `tools/spec/verify.py` uses Python standard-library networking for HTTP, `openpyxl` for XLSX and optionally PyMuPDF or `pypdf` for PDF text. README mentions optional `pymupdf` for PDF verification.
- The renderer CLI (`python -m renderer <spec.json>`) reads JSON and generates `.pptx` and `-sources.xlsx`; source indicates it does not invoke an LLM. A user can therefore author a spec manually or upstream and render without API access, subject to its Python dependencies.
- The root text-to-deck path is different: `src/api_client.py` explicitly requires an Anthropic key and calls Claude. The `--agents` mode uses multiple calls, including Sonnet and Opus model IDs, and QA/composer retries can increase usage. There is no local-model/offline implementation visible in this inspected path.

## 2. License and commercial use assessment

### Confirmed at pinned revision

The root `LICENSE` is standard MIT, copyright Brian Lee, 2026. It permits use, copying, modification, merging, publication, distribution, sublicensing, and sale, provided the copyright and permission notice are included in copies or substantial portions; it disclaims warranty and liability. The plugin manifest also labels the plugin MIT. GitHub visibility alone is not the basis for this conclusion; the checked-in license is.

PyPI package metadata queried during review showed: `python-pptx` MIT; `openpyxl` MIT; `anthropic` Apache-2.0; `python-dotenv` BSD-3-Clause. Pillow and jsonschema metadata did not return a clear license classifier in that query, so their exact distribution license notices and complete dependency trees remain to verify. PyMuPDF metadata identifies dual licensing (AGPL-3.0 or Artifex commercial); its optional status does not automatically impose AGPL on a user who does not use it, but integration/distribution and network-service consequences require legal review.

### Not cleared / required before commercial incorporation

- Audit the exact versions and full transitive dependency closure, license texts, notices, and any bundled binaries at the proposed pinned version.
- Review all fonts and any images, sample decks, reference decks, icons, and templates. `src/config.py` says its root themes are its own and no company master is used; that code comment is not independent asset provenance evidence.
- Determine whether any generated examples contain third-party material; examples are not automatically safe for reuse.
- Review provider terms, privacy/data handling, retention, and model-specific commercial terms separately from the repository's MIT license. The LLM pipeline sends input text to Anthropic's API; this is not a local/offline path.
- Preserve MIT copyright/license notices for copied or substantial source portions; document modifications and origin. Have counsel approve any distribution model and optional AGPL dependency decision.

**Preliminary conclusion:** repository code is *potentially commercially usable under MIT*, subject to notice retention and the unresolved dependency/asset/provider review above. This is not a blanket commercial clearance and does not approve copying or integration.

## 3. Capability matrix (source-backed)

| Capability | Evidence in reviewed source | Assessment for FinSight |
|---|---|---|
| Narrative-to-storyline/deck | `src/agents/{strategist,data_analyst,slide_composer,qa_critic}.py`; `src/api_client.py`; `src/agents/orchestrator.py` | LLM-generated story and slide specs; not a verified financial research workflow. |
| Multi-agent orchestration | `src/agents/orchestrator.py`: parallel strategist/data analyst, composer, critic loop with up to two retries; falls back to single-call converter | Design pattern only. No evidence this protects factual claims or produces reproducible financial answers. |
| PPTX output | `src/generator.py`; `renderer/pptx_render.py` | Editable elements and native charts are implemented. Requires output QA in target PowerPoint-compatible applications. |
| Source workbook | `renderer/xlsx_render.py` | Creates per-slide source sheets, source index, missing-data rows and a Calculations sheet with Excel formulas for supported derived points. A source workbook records metadata; it does not certify underlying evidence or formula correctness. |
| Source links/excerpts | Spec fields consumed by renderer/checker; `tools/spec/check.py`; `tools/spec/verify.py` | Useful traceability structure. URL/excerpt matching is not an authoritative source validation, identity, or human approval. |
| Deterministic QA | `tools/spec/check.py` | Significant static rules for schema, traceability, estimates, source tiers/recency, corroboration, issue trees, hypothesis verdicts and placeholders. Rule success does not establish truth, domain validity, or Ethiopian applicability. |
| Web source recheck | `tools/spec/verify.py` | Makes HTTP requests and checks excerpt text/near matches; dynamic page changes, PDFs, table parsing, inaccessible sources, and false matches remain risks. It is not secure browsing or source authentication. |
| Missing evidence representation | Renderer README and checker include ghost slides/placeholders, “?” and missing data requirements | Concept aligns with abstention; no guarantee all workflow paths prevent unsupported statements. Root path defaults source text to “Team analysis” (`src/config.py`), which is not a real citation. |
| Financial analytics | `src/agents/data_analyst.py` prompts extraction; renderer supports generic calculations | No Ethiopian bank accounting model or validated FinSight indicator definitions. Model-extracted numeric values are not deterministic calculations. |
| Local/offline model | No local model/provider adapter found in inspected `src/api_client.py`; renderer is model-free when fed JSON | Renderer can be offline with local inputs/dependencies; text-to-deck LLM generation is not local/offline as implemented. Do not conflate these. |
| Security/privacy | API key read from environment; verifier fetches user-specified source URLs | No security audit, data-flow threat model, SSRF review, or confidential-input policy completed. Do not pass confidential financial data without separate approval. |

Checker specifics include source-tier/date requirements (`V-03`, `V-04`), excerpt verification fields and second-source checks (`V-05`, `V-06`), estimates and formulas (`B-08`), and issue-tree/hypothesis rules (`T-01` to `T-04`). These rules are valuable workflow scaffolding, but many checks examine required fields or string/numeric consistency; they cannot verify that the research is economically sound, sources are independent in reality, calculations fit Ethiopian reporting practice, or AI assertions are correct.

## 4. Architecture comparison with FinSight controls

FinSight references reviewed: `AGENTS.md`; `MASTER_EXECUTION_PLAN.md`; `PROJECT_STATUS.md`; `TASK_BOARD.md`; `docs/data_factory/DATA_FACTORY_MASTER_PLAN.md`; `docs/AI_ARCHITECTURE.md`; `docs/DATA_ARCHITECTURE.md`; `docs/FINANCIAL_INDICATOR_DICTIONARY.md`; and `js/analytics.js`. The root control files and status/task docs in this worktree are existing untracked project work; this evaluation leaves them untouched.

| FinSight control/principle | Hire-Your-McK comparison | Required boundary |
|---|---|---|
| Canonical financial observations, provenance and version history (`DATA_ARCHITECTURE.md`, Data Factory plan) | Has a report-oriented source/data-point spec with source references, excerpts, locators, periods and formula fields; not a canonical institution/observation registry or restatement/versioning system. | Any integration must consume approved, versioned FinSight records read-only; no write-back or changes to canonical data. |
| Deterministic financial functions (`AI_ARCHITECTURE.md`; indicator dictionary; `js/analytics.js`) | Renderer can express formula-based derived data and workbook formulas. Root agent prompts ask an LLM to extract numeric values; no shared calculation service or implementation of FinSight's ROA/ROE/CTI/LDR conventions. | FinSight's deterministic formulas remain sole authority. Recompute/validate through FinSight, never accept model math or spreadsheet output as canonical. |
| Evidence labels, citations and abstention (`AI_ARCHITECTURE.md`) | Explicit sources, evidence grades, missing placeholders, “?” and citation-oriented rules are a partial conceptual fit. | Preserve OBSERVED FACT, CALCULATED RESULT, AI INTERPRETATION, HYPOTHESIS, RECOMMENDATION and LIMITATION labels, page-level evidence, explicit insufficiency, and reviewer/date status. |
| Provider-independent interpretation layer | Root API client is Anthropic-specific and hardcodes model IDs. | Do not adopt its AI client as FinSight architecture; a separate provider-neutral adapter is required if model assistance is ever approved. |
| Human review / no publication of candidates (`MASTER_EXECUTION_PLAN.md`, `TASK_BOARD.md`, Data Factory plan) | Checker can flag data and reports missing points, but inspected code does not establish FinSight's responsible reviewer, approval state, reviewed observation publication control, or immutable change history. | Candidate narrative and extracted facts must remain unpublished until FinSight reviewer approval; acceptance needs auditable reviewer identity/date and correction history. |
| DF-01 scope and source-file safety | Repo has optional PDF/source verification and source ingestion-adjacent utilities; it is not DF-01 inventory/integrity tooling. | Do not replace, modify, or feed into DF-01 as a substitute. Keep raw PDFs outside public Git and source folders immutable. |
| Ethiopian suitability and methodology | Generic consulting frameworks/source grading; no evidence of NBE reporting basis, Ethiopian fiscal periods, ETB units, local bank statement comparability, Islamic finance, or FinSight's indicator caveats. | Require domain mapping and professional review; do not represent output as Ethiopian financial intelligence without validated data and methodology. |

## 5. Reuse/component matrix (proposals, not adoption)

| Component/idea | Reuse posture | Conditions / assessment |
|---|---|---|
| Storyline JSON and evidence-oriented data-point model | **Adapt concept; evaluate independent schema** | Compare fields with FinSight observation/source entities, retain page/printed-page distinction, raw and normalized units, status, reviewer, and version lineage. Do not merge schemas before governance review. |
| PPTX renderer and templates | **Prototype only, separate sandbox** | Test approved FinSight data export using synthetic/approved data; inspect fonts, chart accuracy, layout and accessibility. No import into application until output, dependency, and license reviews pass. |
| Source workbook / calculation explanation | **Promising product experiment** | Distinguish reported inputs vs derived numbers, show formulas, citations, periods, caveats and missing data. Independently reconcile formulas against FinSight engine. Workbook formula cells are not a substitute for the deterministic source of truth. |
| `tools/spec/check.py` rules | **Translate selected rules, do not directly trust as FinSight validation** | Potential candidates: missing-source checks, period/source completeness, placeholders, derived-from links, formula visibility, and duplicate/dependency-aware citation checks. Rewrite under FinSight governance and cover Ethiopian methodology. |
| `tools/spec/verify.py` | **Do not use as a trusted source verifier without security review** | Network fetching of spec URLs has SSRF, untrusted content, redirect and availability risks; excerpt matching is not evidence approval. Review URL policy, allowlists, timeouts, size limits and sandboxing before any future use. |
| Claude plugin/skill and prompts | **Do not adopt as FinSight AI layer** | Anthropic-specific, aimed at general consulting decks; inspect prompt/data disclosure, provider terms and outputs. FinSight requires provider-neutrality and evidence-grounded outputs. |
| Root `src/` agent pipeline | **No direct integration proposed** | Relies on LLM calls for numeric extraction and slide composition; retries and fallback do not provide factual verification. Cost depends on inputs, selected models, calls and retries; not measured. |
| Theme/font/sample assets | **No reuse until provenance cleared** | Need asset-by-asset ownership/license and compatibility review. |

## 6. Local model and cost assessment

There is **no implemented local model path** in the inspected root pipeline. `src/api_client.py` requires `ANTHROPIC_API_KEY`, imports `anthropic`, and calls Anthropic Messages API with fixed model identifiers. The multi-agent mode uses a strategist with an Opus identifier and other agents with Sonnet defaults; QA retries can trigger repeated composer calls. No token/cost accounting, budgets, caching, benchmark, latency report, or hardware-sizing evidence was found in reviewed source. Therefore cost cannot be responsibly estimated from repository data.

The separate renderer is model-independent after it receives a valid JSON spec. It can be run without an LLM call; that does not make the full authoring workflow local, private, or offline. `tools/spec/verify.py` additionally accesses public URLs, so verification itself requires network access. Local dependency installation may also need package retrieval unless already provisioned.

For any FinSight local-model study, use task AI-001 as governing work and require founder hardware specifications; compare model license/commercial terms, memory, latency, structured extraction accuracy, citation fidelity, abstention, and reviewer time. Keep the model optional, non-authoritative, and downstream of retrieval; no cost, offline, or quality claim is supported here.

## 7. FinSight Advisory Studio evaluation proposal

This is a product hypothesis, not an approved feature. Consider a controlled prototype that turns **already reviewed** FinSight data and source material into an advisor-ready research brief or client slide deck, paired with an auditable workbook.

Suggested flow: approved FinSight observation/source snapshot → deterministic indicator calculations and comparability warnings → human-authored or human-approved findings → optional provider-neutral wording assistance → renderer spec → PPTX plus source/calculation workbook → financial and editorial review → explicit publication/export approval. AI may propose language or organization only; every material financial statement must map to an approved source observation or deterministic result. Recommendations, assumptions and hypotheses remain visibly distinguished from evidence.

Potential customer value to test: reduce formatting and citation-packaging time for research/advisory deliverables without reducing review quality. Do not promise automated investment advice, credit decisions, complete bank coverage, current data, or regulatory suitability. Test only with synthetic or explicitly approved non-confidential inputs until data handling and vendor terms are approved.

**Proposed evaluation tasks (IDs are proposals; add to task board only after founder approval):**

- **OSS-002 — License, dependency and asset clearance:** pin candidate commit; resolve full dependency licenses/notices, fonts/assets/example provenance, provider terms and distribution obligations with counsel.
- **ADV-001 — Advisory Studio workflow discovery:** interview advisors/founder; define report types, audience, evidence/review workflow, confidentiality class and measurable baseline time.
- **ADV-002 — Synthetic-data renderer prototype:** isolated, non-production proof of concept; FinSight-approved schema adapter; no canonical data writes; validate editable charts, citations and workbook outputs.
- **ADV-003 — Financial/evidence acceptance rubric:** golden cases for source/page traceability, deterministic formulas, fiscal-period comparability, missing-value abstention, recommendation labeling and reviewer sign-off.
- **AI-001 — Local model hardware fit (existing task):** follow existing blocker on founder hardware specs; do not infer resources or model performance.
- **AI-002 — Grounded AI evaluation (existing task):** retain evidence-set, citation match, factual accuracy, abstention, cost/latency and human review gates.
- **SEC-OSS-001 — External renderer/network/security review:** threat model JSON/spec parsing, URL fetch/redirect/SSRF, untrusted content and generated files before any integration.

## 8. Risks, limitations, and decision gates

1. **Evidence risk:** a linked URL or matching excerpt can still be wrong, stale, non-primary, misinterpreted, or unrelated to the claim.
2. **Financial-method risk:** generic consulting workflows do not encode FinSight definitions, statements basis, fiscal periods, unit conversion, missing-value semantics, or restatement controls.
3. **Model risk:** direct Claude dependency and natural-language extraction may invent, normalize, omit or misattribute figures; deterministic rendering only displays the supplied values.
4. **Security/privacy risk:** verifier URL fetching and LLM data transmission need separate threat/privacy review. No security audit was performed.
5. **License risk:** MIT repository license is confirmed, but dependency, transitive, fonts/assets and sample content clearance remains incomplete; PyMuPDF is AGPL/commercial dual-licensed.
6. **Operational risk:** release activity does not establish maintenance guarantees, support, security response, or suitability for FinSight production.
7. **Output risk:** editable PowerPoint/Excel does not itself guarantee compatibility, accessibility, formula recalculation, or source integrity across office suites.

Before implementation: founder/advisor decides whether product discovery is worthwhile; counsel clears candidate assets/dependencies; architecture/security review approves data boundaries and URL behavior; financial reviewer accepts schema/formula/citation rubric; a synthetic isolated prototype passes its evaluation; only then consider integration proposal. No gate is met by this report alone.

## 9. Sources and review method

Primary external sources inspected at the pinned revision:

- [Repository](https://github.com/brianlee0113/hire-your-mck)
- [Pinned commit](https://github.com/brianlee0113/hire-your-mck/commit/2b393bc611f60e5f052c3ccb0157936045c11f8b)
- [`LICENSE`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/LICENSE)
- [`README.md`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/README.md)
- [`requirements.txt`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/requirements.txt)
- [`src/api_client.py`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/src/api_client.py), [`src/main.py`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/src/main.py), [`src/agents/orchestrator.py`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/src/agents/orchestrator.py)
- [`renderer/README.md`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/renderer/README.md), [`renderer/__main__.py`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/renderer/__main__.py), [`renderer/xlsx_render.py`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/renderer/xlsx_render.py)
- [`tools/spec/check.py`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/tools/spec/check.py), [`tools/spec/verify.py`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/tools/spec/verify.py), [`tools/build_skill.py`](https://github.com/brianlee0113/hire-your-mck/blob/2b393bc611f60e5f052c3ccb0157936045c11f8b/tools/build_skill.py)
- [v1.4.0 release](https://github.com/brianlee0113/hire-your-mck/releases/tag/v1.4.0)
- Package license metadata queried from PyPI for `python-pptx`, `anthropic`, `python-dotenv`, `openpyxl`, `pillow`, `jsonschema`, and `pymupdf`; metadata is preliminary and not a substitute for inspecting exact installed distribution notices and transitive dependencies.

FinSight control sources are linked by their repository paths above. Review was static/read-only. No external package was installed; no external program, test suite, renderer, verifier, builder, or generated example was executed. No performance or output-quality benchmark was conducted.

## Proposed disposition

**For founder/advisor review: evaluate the renderer/workbook concept in an isolated synthetic-data prototype; do not adopt the Claude agents or any code/dependency yet.** The strongest fit is a presentation/output layer fed by approved FinSight facts, not a financial intelligence, data extraction, or AI decision engine. Keep the existing FinSight evidence, methodology, deterministic calculation, review and DF-01 controls authoritative. Record an explicit approve/reject/defer decision before any follow-on implementation.
