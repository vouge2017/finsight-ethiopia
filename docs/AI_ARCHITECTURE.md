# FinSight Ethiopia — AI Architecture

## 1. Current State

The **Ask FinSight** panel is **not AI**. It is a deterministic, rule-based research
engine:

- Keyword routing (institution name, sources, MFI/coop, branch, ROA/ROE, cost, default
  deposit-growth ranking)
- Numeric answers computed directly from loaded records using the same deterministic
  ratio functions as the rest of the app
- Source citations via `[Src]` links and page references
- Charts generated for ranking answers

What this means honestly:

- Numerical answers are real computations over the loaded dataset
- There is **no language model**, **no document retrieval**, and **no AI interpretation**
- Keyword matching is brittle for natural-language questions
- There is no formal insufficient-evidence or anti-fabrication framework beyond empty states

## 2. Required AI Principles

1. Structured financial data retrieval for numerical questions
2. Document retrieval for qualitative questions
3. Deterministic functions for financial calculations
4. Language models for interpretation and explanation only
5. Evidence for material financial claims
6. No fabricated financial information or citations
7. Clear separation of evidence, interpretation, assumptions, scenarios, recommendations
8. Report insufficient evidence when appropriate
9. Keep the application model-independent

## 3. Target Architecture

```
User question
     |
     v
[Intent classifier]  -- numerical? document? comparison? scenario?
     |
     +--> [Structured data retrieval]  --> exact figures from financial_observations
     |                                      (parameterized queries, no LLM math)
     |
     +--> [Document retrieval / RAG]   --> relevant document pages and excerpts
     |                                      (page-level citations required)
     |
     +--> [Calculation service]        --> deterministic ratios, growth, scenarios
     |                                      (shared with dashboard/simulator)
     |
     +--> [Interpretation service]     --> LLM explains results in plain language
                                              (provider-agnostic model interface)
     |
     v
[Evidence & guardrails layer]
  - citations attached to material claims
  - no invented figures or sources
  - labels: Evidence / Interpretation / Assumption / Scenario / Recommendation
  - explicit "insufficient evidence" responses
     |
     v
Answer with sources
```

### Components

- **Structured data service:** parameterized queries over the normalized observation
  model; returns exact values, never LLM-generated numbers
- **Document retrieval service:** indexes source documents by page; retrieves passages
  for qualitative questions (strategy, risk, management commentary)
- **Calculation service:** reuses existing deterministic functions for ratios, growth,
  benchmarking, and scenario economics
- **Interpretation service:** model-independent LLM interface; the provider/model can be
  changed without changing application logic
- **Evidence and guardrails:** citation enforcement, claim labeling, hallucination
  checks, and insufficient-evidence handling
- **Evaluation harness:** golden question/answer tests for numerical accuracy, citation
  correctness, and refusal behavior

## 4. Phased Implementation

### Phase 1 — Structured Q&A upgrade (no LLM)
- Replace brittle keyword routing with typed intents
- Add explicit insufficient-evidence responses
- Expand golden tests for numerical questions

### Phase 2 — Document retrieval
- Build the document library and page-level index
- Add retrieval for qualitative questions with page citations

### Phase 3 — LLM interpretation
- Add interpretation on top of retrieved evidence
- Enforce claim labeling and citation requirements
- Run evaluation harness before enabling for users

## 5. Non-Negotiables

- The LLM must never calculate or invent financial figures
- Every material financial claim must link to structured data or a document page
- Interpretation, assumptions, scenarios, and recommendations must be visibly distinct
  from reported evidence
- The system must remain usable if the model provider changes or is unavailable

## 5. Trust Framework (Approved Addition)

Every AI-generated output must be labeled and distinguish:

1. **OBSERVED FACTS** — values retrieved from verified source documents with page citations.
2. **CALCULATED RESULTS** — ratios and derived values computed by deterministic formulas, never by the model.
3. **AI INTERPRETATIONS** — language-model explanations based on retrieved evidence.
4. **HYPOTHESES** — possible explanations that require further investigation.
5. **RECOMMENDATIONS** — strategic suggestions clearly labeled as advisory opinions.
6. **LIMITATIONS** — missing data, coverage gaps, methodological constraints, period comparability issues.

No AI-generated financial figure may appear without being linked to either a source
citation or a deterministic calculation. Every published observation carries a
verification status, a responsible reviewer, and a review date.

### Framework Mapping

- **TRACEABILITY:** structured data retrieval + document retrieval with page-level citations (§2).
- **EXPLAINABILITY:** deterministic calculation service; every ratio returns its formula, input values, and comparability warnings (`DATA_ARCHITECTURE.md` §7.3).
- **CREDIBILITY:** the six labels above — observed facts, calculated results, AI interpretations, hypotheses, recommendations, limitations.
- **LIMITATIONS:** explicit limitations label plus insufficient-evidence responses.
- **VERIFICATION:** verification status, responsible reviewer, and review/last-reviewed date on every published observation.
