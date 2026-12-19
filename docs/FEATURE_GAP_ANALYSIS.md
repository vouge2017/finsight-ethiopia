# FinSight Ethiopia — Feature Gap Analysis

Status legend:

- **Implemented** — built and functionally tested (automated test or smoke test)
- **Partial** — some functionality exists, but incomplete against the vision
- **UI-only / Mock** — interface exists but is not the real capability (e.g., no AI)
- **Missing** — not implemented
- **External** — requires external services or data to ever be complete

Testing note: "Implemented" below was verified by the automated suite or the smoke test
described in `CURRENT_IMPLEMENTATION.md`. Features not in those tests are marked Partial
or noted accordingly.

| # | Required module | Status | Current state and gap |
|---|---|---|---|
| 1 | Executive intelligence dashboard | **Implemented** | KPIs, ratios, trends, rankings, signals, snapshot table; smoke-tested. Gap: defaults to demo data; no executive personalization |
| 2 | Financial institution directory | **Partial** | Institution selectors and registry table exist; no searchable directory of institution profiles |
| 3 | Bank profiles | **Partial** | Report and Q&A profile cards exist; no dedicated profile page with full history |
| 4 | Historical financial database | **Partial** | `localStorage` + CSV import/export and verified bank CSVs; no server database, versions, or restatements |
| 5 | Financial data explorer | **Partial** | Sector/year filters and metric selectors; no ad-hoc query builder or custom slice exports |
| 6 | Peer benchmarking | **Implemented** | Peer chips, side-by-side table, averages, position pills, chart, gap explanation, CSV export; smoke-tested |
| 7 | Financial ranking engine | **Partial** | Rankings for selected metrics and Q&A rankings; not available for arbitrary indicators |
| 8 | Deposit intelligence | **Implemented** | KPIs, peer trend, gap sizing, tailored actions, simulator handoff; smoke-tested |
| 9 | Retail banking intelligence | **Partial** | Rule-based retail investigation suggestions; no dedicated retail analytics or cohorts |
| 10 | Digital banking intelligence | **Partial** | Digital penetration ratio and digital-user data exist; no dedicated digital banking module |
| 11 | Competitor intelligence | **Partial** | Peer benchmarking exists; no competitor news, strategy, or market-move tracking |
| 12 | Banking product intelligence | **Missing** | No product-level records, pricing, or product analytics |
| 13 | Macroeconomic intelligence | **Missing / External** | No macro indicators; requires NBE/macro data sources |
| 14 | Regulatory research | **Partial** | NBE publications registered in `data/sources.csv`; no directive tracking or regulatory workspace |
| 15 | Document library | **Partial** | Citation registry with URLs and page references; no in-app document storage or viewer |
| 16 | AI financial research assistant | **UI-only / Mock** | Deterministic keyword engine with computed answers and charts; **no LLM and no document retrieval** |
| 17 | Strategic advisory workspace | **Missing** | No advisory engagement workspace; report builder is the closest existing feature |
| 18 | Financial scenario simulator | **Implemented** | Sliders, economics, break-even yield, presets; smoke-tested. Simplified one-year model |
| 19 | Research and publication center | **Missing** | No publications center; only printable briefs |
| 20 | Management report generator | **Implemented** | Three report types with print/PDF and copy; smoke-tested |
| 21 | Customer research request center | **Missing / External** | No request intake; requires backend and commercial workflow |
| 22 | User research workspace | **Missing / External** | No user accounts or workspaces; requires authentication and backend |
| 23 | Saved comparisons and watchlists | **Partial** | Peer selection exists in memory only; nothing persisted, no watchlists |
| 24 | Data administration and verification center | **Implemented (local)** | CSV replace/append, quick add, registry with verification statuses, reset, exports; import tested. Gap: no multi-user review/publishing workflow |
| 25 | Document ingestion and extraction workflows | **Partial** | CSV ingestion works and is tested; PDF extraction was done externally during development, not in the app |

## Summary

- **Implemented:** 6 modules (1, 6, 8, 18, 20, 24)
- **Partial:** 12 modules (2, 3, 4, 5, 7, 9, 10, 11, 14, 15, 23, 25)
- **UI-only / Mock:** 1 module (16 — the current Ask FinSight engine is not AI)
- **Missing:** 6 modules (12, 13, 17, 19, 21, 22)

## Cross-Cutting Gaps

1. **Data architecture:** observations and source documents are not separated; missing
   values import as `0` instead of `null`; original units and statement basis are not
   preserved; restatements are not versioned.
2. **AI architecture:** no structured retrieval layer, document retrieval, LLM
   interpretation, or AI evaluation harness.
3. **Commercial capabilities:** no subscriptions, licensing, APIs, or request workflows.
4. **Design/accessibility:** strong base, but keyboard access for citation tags, modal
   focus handling, and some chart accessibility remain incomplete.

No major rewrite is proposed in this document. Remediation is phased in
`DEVELOPMENT_ROADMAP.md` and requires approval before major changes.

## M4 checkpoint (2026-12-19)

M4 readiness work added a null-only industry aggregate scaffold, CBE official annual-report URL registrations, a seven-question provider-agnostic AI evaluation harness, and a reconciled data coverage audit. The M3 data (seven commercial banks plus NBE, CBE; 262 observations) is present after reconciling with `main`. Operational extraction for the newly added banks, NBE aggregate extraction, live AI provider validation, and the customer-ready 2023/24 research publication remain incomplete. The app has an optional client-side AI engine from M3, but this checkpoint does not validate live provider responses or add document retrieval for operational disclosures. See `M4_DATA_COVERAGE.md` and `AI_LIVE_TEST_RESULTS.md`.

---

## M3 Update (2026-12-19)

- **Module 4 (Historical financial database) / Module 5 (Data explorer):** upgraded — 7 banks with verified data, 20 institution-year records, 262 observations; core audited indicators complete for all records.
- **Module 16 (AI financial research assistant):** upgraded from mock to **partially implemented** — client-side LLM integration (OpenAI/Mistral/Gemini) with trust-compliant prompting, RAG-style context building over `verified_dataset.json`, inline citation links, and automatic keyword-engine fallback. Live API calls require the user's own API key; only mocked-transport tests are run in CI.
- **Module 24 (Data administration & verification):** upgraded — validator now flags restatements, duplicate documents, >200% YoY anomalies and coverage gaps.
- **Module 20 (Management report generator):** upgraded — methodology/limitations section, data-quality disclosures and source reference appendix.
- **Still missing / deferred:** NBE industry aggregates (`data/industry_aggregates.json`, true market-share denominators); deposit-mix visualization; operational metrics (branches/employees/customers/digital users) for the four M3-added banks; Hibret and Awash extraction; NIB 2024/25 (download failed — NIB 2022/23 used instead).
