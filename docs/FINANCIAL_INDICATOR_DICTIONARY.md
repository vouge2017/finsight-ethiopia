# FinSight Ethiopia — Financial Indicator Dictionary

This dictionary records the indicators currently implemented, their formulas, units,
and known caveats. It is the baseline for the future `indicator_definitions` data table.

**General unit:** monetary values are stored in **ETB millions**. Customer and digital
user counts are stored in **thousands**.

## 1. Reported Fields

| Indicator | Definition | Caveats |
|---|---|---|
| Total assets | Reported total assets | Statement basis (standalone/consolidated) must be recorded going forward |
| Customer deposits | Reported customer deposits | BOA includes interest-free customer deposits; Wegagen excludes interbank deposits |
| Loans & advances | Reported loans and advances | Dashen includes IFB financing; BOA is net of provision; definitions differ by bank |
| Total equity | Reported total equity | — |
| Net interest income (NII) | Interest income − interest expense | As reported |
| Non-interest income | Operating income excluding NII | Wegagen excludes Net Trading Income from reported operating income |
| Operating expenses (OpEx) | Personnel + depreciation/amortization + other operating expenses | Excludes impairment charges and interest expense |
| Net profit | Reported profit after tax | — |
| Branches | Reported branch count including outlets | — |
| Employees | Staff count | Dashen: permanent staff; Wegagen: total staff incl. contract; BOA: permanent staff |
| Customers | Account holders / depositors | Accounts, not necessarily unique customers |
| Digital users | Mobile/digital subscribers | Super App or mobile banking subscribers, as reported |

## 2. Calculated Indicators

All calculated indicators use deterministic functions. Growth comparisons use the previous
available fiscal year and expose a multi-year CAGR rather than label a gap as YoY. ROA/ROE
use an average balance only when a consecutive opening-year balance is available; non-adjacent
balance records are not averaged pending financial-methodology review.

| Indicator | Formula | Notes |
|---|---|---|
| Operating income | NII + non-interest income | Before impairment charges. Requires both components unless a complete reported total is available; an undisclosed component is not treated as zero. |

The application suppresses Cost-to-Income (CTI) when neither both income components nor a complete reported total is available. Partial income must not be silently treated as full operating income.
| ROA | Net profit ÷ average assets × 100 | Uses average opening/closing assets only when a consecutive prior fiscal-year balance is available; first available year may use closing balance as a proxy and should be labeled. If the prior available record is non-adjacent, the standard annual ratio is suppressed pending methodology review. |
| ROE | Net profit ÷ average equity × 100 | Same adjacency, first-year proxy, and suppression rule as ROA |
| Cost-to-Income (CTI) | OpEx ÷ operating income × 100 | Lower is better; excludes impairments |
| Loan-to-Deposit (LDR) | Loans ÷ deposits × 100 | Neutral indicator; interpretation depends on funding model |
| Deposit per branch | Deposits ÷ branches | ETB millions per branch |
| Deposit per employee | Deposits ÷ employees | ETB millions per employee; sensitive to staff definition |
| Average deposit per customer | Deposits ÷ customers × 1000 | ETB per account holder |
| Digital penetration | Digital users ÷ customers × 100 | % of account holders with digital subscription |
| Deposit growth | (Current deposits − prior deposits) ÷ prior deposits × 100 | YoY only when consecutive years exist; gaps span multiple years |
| Asset growth | (Current assets − prior assets) ÷ prior assets × 100 | Same year-gap caveat |
| Loan growth | (Current loans − prior loans) ÷ prior loans × 100 | Same year-gap caveat |
| Profit growth | (Current profit − prior profit) ÷ prior profit × 100 | Same year-gap caveat |
| Customer growth | (Current customers − prior customers) ÷ prior customers × 100 | Same year-gap caveat |

## 3. Scenario Simulator Indicators

Simplified one-year steady-state model; all assumptions are user-editable.

| Indicator | Formula |
|---|---|
| Gross new deposits | Opening base × target growth % |
| Retained new deposits | Gross new deposits × retention % |
| Deployable funds | Retained deposits × (1 − reserve/liquidity buffer %) |
| Interest income | Deployable funds × lending yield % |
| Interest expense | Retained deposits × interest cost % |
| Net annual contribution | Interest income − interest expense − campaign cost |
| Break-even yield | (Interest expense + campaign cost) ÷ deployable funds × 100 |

Not included: loan-loss provisions, tax, and ongoing servicing overhead (stated in the UI).

## 4. Known Data Caveats by Institution

- **Dashen Bank:** each year uses its own audited report; the 2025/26 report reclassifies
  some 2024/25 line items. Loans include IFB financing.
- **Wegagen Bank:** parent-bank separate statements; Net Trading Income is excluded from
  reported operating income; deposits exclude interbank deposits; 2024/25 growth spans
  three years because 2022/23 and 2023/24 reports are missing.
- **Bank of Abyssinia:** 2024/25 uses comparative figures from the 2025/26 report;
  operational metrics for 2024/25 are unavailable; loans are net of provision; 2025/26
  customer and mobile-user counts are approximate.

## 5. Governance

- New indicators must be added here with formula, unit, direction, and caveats
- Reported and calculated values must remain distinguishable in the data model
- Missing values must be NULL, never zero
- Indicator definitions must be versioned when formulas change
