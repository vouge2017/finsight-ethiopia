# Ethiopian Banking Competitive Intelligence
## Pilot Edition — 2023/24

**Publication status: RESEARCH DESIGN / NOT FOR CUSTOMER DISTRIBUTION**  
**Evidence status:** Current repository data does not support the requested 2023/24 multi-bank comparison. This document is a candid pilot-readiness report, not a claims-based banking-sector research report.

### 1. Executive summary

FinSight's reconciled canonical dataset contains 2023/24 observations for Commercial Bank of Ethiopia, Cooperative Bank of Oromia, and Zemen Bank, in addition to data for Dashen, Wegagen, and Bank of Abyssinia in other years. Three 2023/24 institutions are not the requested broad peer sample; operational measures are incomplete, NBE industry aggregates are not extracted, and comparability requires review. This file therefore does not rank all banks, estimate market shares, or make broad best/worst claims. Publishing those conclusions as sector-wide findings would overstate coverage.

**Decision:** do not distribute a 2023/24 competitive ranking or make sector-level claims from this dataset. First complete period-aligned bank extraction and NBE aggregate extraction, then regenerate this report from tested data.

### 2. Data coverage and methodology

The canonical source is `data/verified_dataset.json`; it contains field-level verification states and source-page metadata. The automated validator reports 109 observations checked and zero validation errors at the time of this report. This validates schema/accounting rules for existing records; it does not prove full-market coverage or independently re-audit the reports.

Coverage by bank and year is documented in [`../M4_DATA_COVERAGE.md`](../M4_DATA_COVERAGE.md). Three bank-year records are available for 2023/24 (CBE, CBO, Zemen), but this is insufficient for a broad competitive ranking. There are no extracted NBE industry aggregates yet. Operational metrics are not complete for the target cohort. Ratios and growth must be calculated deterministically from comparable, available inputs; missing inputs remain null, and non-consecutive years must not be presented as YoY.

### 3. Industry overview

Not reported. NBE sector totals have not been extracted and page-verified. Consequently no “share of industry” denominator is available.

### 4. Financial performance comparison

Some financial indicators can be computed for the three available 2023/24 institution records, subject to source and comparability review. A broad all-bank comparison and industry rankings are **not supported** by this sample. No sector-wide best/worst performer labels are published here.

### 5. Deposit mobilization

A 2023/24 deposit-growth series and period-aligned branch productivity comparison are unavailable. Customer/account definitions and operational coverage must be reconciled before interpreting deposit per customer or per branch.

### 6. Competitive positioning

No 2023/24 market or covered-peer ranking is published. Covered-sample percentages are not market share. Do not compare across non-matching fiscal years or statement bases without a visible warning.

### 7. Strategic observations

**Evidence-based observation:** the data layer is not yet sufficient for this requested period and breadth. This is a research-production limitation, not evidence of any bank's performance. No causal or strategic inference is made.

### 8. Limitations and release gates

Before this becomes a customer-ready research output:

1. Add 2023/24 audited observations for a comparable multi-bank sample, with source URLs, page-level citations, units, and review statuses.
2. Extract NBE sector aggregates for compatible years and document period/basis definitions.
3. Complete operational data with customers vs accounts distinctions and page citations.
4. Run validator, data coverage tests, and manual citation review; disclose missing data per metric.
5. Generate the printable report from the verified dataset and have a human research reviewer sign off.

### 9. Source references

- FinSight canonical dataset: `data/verified_dataset.json` (Dashen 2024/25–2025/26; Wegagen 2021/22, 2024/25–2025/26; BOA 2024/25–2025/26).
- Source documents and URLs are listed within that dataset. These references do not provide 2023/24 peer data for the requested cohort.
- Detailed coverage audit: [`../M4_DATA_COVERAGE.md`](../M4_DATA_COVERAGE.md).

**Use restriction:** this readiness report must not be presented as the requested professional 2023/24 competitive intelligence edition. It transparently records why that deliverable is blocked, rather than fabricating findings.
