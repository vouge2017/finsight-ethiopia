# FinSight Ethiopia — Development Roadmap

Milestones are prioritized by dependency, not by calendar date. Each milestone has
exit criteria so progress is verifiable. **No major rewrite starts before this
assessment is reviewed and approved.**

## M0 — Foundation (Completed)

- Single-file app restructured into `index.html`, `css/`, `js/`
- Security fixes (inline-handler escaping, URL filtering, CSV export sanitization)
- Chart fixes (zero axis, touch tooltips) and charts in Ask FinSight answers
- Automated test suite and GitHub Actions CI

**Exit criteria met:** 16 test groups passing in CI; all views smoke-tested.

## M1 — Verified Data Extraction (In Progress)

- Source citation registry (`data/sources.csv`, 24 documents)
- Verified datasets: Dashen Bank, Wegagen Bank, Bank of Abyssinia
- Extraction validated against accounting identities

**Remaining:** NIB, Zemen, CBO, Hibret, Awash, NBE publications; recover the
Bank of Abyssinia 2023/24 report (server returned HTTP 502).

**Exit criteria:** all initial banks have verified, cited datasets; tests cover each CSV.

## M2 — Data Architecture (Next Priority)

- Separate source documents from financial observations
- Store missing values as NULL, not zero
- Preserve original values/units and statement basis
- Add fiscal period-end dates, restatement versions, and review statuses
- Publish the indicator dictionary into the data layer

**Exit criteria:** data model matches `DATA_ARCHITECTURE.md`; import tests prove NULL
handling and versioning.

## M3 — Complete Verified Dataset

- Finish remaining banks and NBE documents
- Resolve fiscal-year gaps where reports are available
- Separate demo data from verified data in the application

## M4 — Core Intelligence Modules

- Institution directory and bank profiles
- Financial data explorer and arbitrary-indicator rankings
- Saved comparisons and watchlists (persisted)
- Retail banking and digital banking intelligence

## M5 — Document Library and Ingestion

- In-app document storage and viewer
- PDF ingestion and extraction workflows with page-level citations
- Connect documents to observations and the AI retrieval layer

## M6 — AI Financial Research Assistant

Follow `AI_ARCHITECTURE.md` phases: structured Q&A, document retrieval, then LLM
interpretation with evidence guardrails and an evaluation harness.

**Exit criteria:** numerical answers exact, qualitative answers cited to pages, no
fabricated claims in evaluation tests.

## M7 — Remaining Intelligence Modules

- Banking product intelligence
- Macroeconomic intelligence
- Competitor intelligence expansion
- Regulatory research workspace

## M8 — Commercial Workspaces

- Research and publication center
- Strategic advisory workspace
- Customer research request center
- User accounts and research workspaces

## M9 — Monetization

Subscriptions, premium publications, customized research, consulting, data licensing,
enterprise analytics, exportable data products, and future data APIs.
See `COMMERCIALIZATION_PLAN.md`.

## M10 — Launch and Polish

- Merge the current branch via pull request
- Enable static hosting (GitHub Pages) for a live demo
- Premium design and accessibility pass
- Production monitoring and backup

## Pending Non-Code Actions

- Create and merge the pull request for `vibe/restructure-962742`
- Enable GitHub Pages (repository settings)
- Review and approve this assessment before major development

## Approved Priority Clarifications

- **Highest priority is REAL FINANCIAL DATA.** Before additional AI features or UI
  polish, target at minimum: 5 commercial banks with verified figures, at least 3
  fiscal years per bank, page-level citations for every observation, working
  deterministic calculations (ROA, ROE, CTI, LDR, growth rates), and peer comparison
  and deposit intelligence on real data.
- **Data Factory pipeline (M5):** PDF upload → automated extraction → human
  review/approval → publication. Manual entry alone is not sufficient for 50+ reports.
- **Research Publication Center (M8):** FinSight publishes original research products
  (cover page, executive summary, methodology, downloadable PDF). This is distinct
  from the user-facing report generator tool.

## M4 status checkpoint (2026-12-19)

**M4 is not complete.** After reconciling this branch with the merged M3 PR, the canonical dataset has 262 observations across 20 institution-year groups and 30 source documents (seven commercial banks, including CBE, plus an NBE institution record). Three institutions (CBE, CBO, Zemen) have 2023/24 records, but this is not a broad peer sample. Avoid industry-share claims or sector-wide rankings until coverage, comparability, and NBE denominators are adequate.

Completed in this checkpoint: CBE official report URL registry (2021/22–2024/25); null-only NBE aggregate schema for four years; seven standard AI prompts and a provider-agnostic, opt-in live evaluation script with local heuristic self-tests; coverage and pilot-readiness disclosures.

Still required: page-verified CBE/CBO/Zemen/NIB operational metrics; NBE aggregates with page citations; remaining bank extracts and validation; live API testing in a properly configured environment; a real, printable 2023/24 research product after evidence gates pass. The current pilot readiness report is explicitly not for distribution.

### Next execution sequence

1. Obtain/download source reports in an authorized extraction environment; record exact printed and PDF pages, wording, units, and count definitions.
2. Complete prioritized operational fields, then the 2023/24 financial dataset and NBE denominators; validate and human-review each row.
3. Only then build the printable research report and expose industry share with period/basis checks.
4. Run live AI evaluation against a real retrieval context; the current no-context smoke test validates abstention only.

---

## M3 Progress (2026-12-19)

Completed on branch `vibe/m3-data-ai-962742`: real data expansion to 7 banks (P1), optional client-side AI research assistant with fallback (P2), validator enhancements (P5), and comparison/report/banner demo enhancements (P4A/C/D).

**Recommended M4 priorities:**
1. NBE industry aggregates for true market-share calculations (P3 of M3, deferred — requires NBE report extraction).
2. Operational metrics (branches, employees, customers, digital users) for CBE, CBO, Zemen and NIB to enable deposit-per-branch/customer intelligence.
3. Hibret Bank and Awash Bank extraction to reach 9+ banks; retry NIB 2024/25.
4. Register official source URLs for user-provided PDFs (currently `url: null`, status `user_provided`).
5. Deposit-mix intelligence once savings/demand/fixed breakdowns are extracted.
