# M4 Data Coverage — Repository Audit

Audit basis: reconciled canonical `data/verified_dataset.json` after merging M3 from remote `main` (262 observations, 30 source documents). Blank means no observation; it does not mean the institution reported zero. Values/coverage below describe the repository's current structured records, not full market coverage.

| Institution | Financial years present | Operational metrics (`branches`, `employees`, `customers_k`, `digital_users_k`) |
|---|---|---|
| Dashen Bank | 2024/25, 2025/26 | Present in both years; field statuses vary |
| Wegagen Bank | 2021/22, 2024/25, 2025/26 | Present in all three years; definitions/basis vary |
| Bank of Abyssinia | 2024/25, 2025/26 | Present in 2025/26; 2024/25 operational values null |
| Commercial Bank of Ethiopia | 2021/22, 2022/23, 2023/24 | Not represented as structured operational observations |
| Cooperative Bank of Oromia | 2021/22, 2022/23, 2023/24, 2024/25 | Not represented as structured operational observations |
| Zemen Bank | 2022/23, 2023/24, 2024/25, 2025/26 | Not represented as structured operational observations |
| NIB International Bank | 2021/22, 2022/23 | Not represented as structured operational observations |
| Hibret Bank | None | None |
| Awash Bank | None | None |
| National Bank of Ethiopia | No bank-level financial observations | No structured sector aggregate values |

## Coverage by requested year

- **2023/24:** CBE, CBO, and Zemen have records; this is not the requested broad peer sample and lacks complete operational data and NBE sector aggregates. A partial comparison is not a full-market conclusion.
- **2021/22:** CBE, CBO, NIB, and Wegagen have records.
- **2024/25:** Dashen, Wegagen, BOA, CBO, and Zemen have records.
- **2025/26:** Dashen, Wegagen, BOA, and Zemen have records.
- The canonical set contains 10 institution entries (including NBE) and 20 institution-year groups, not 20 full years per individual bank. See M3 records in the canonical JSON and its validator output.

## M4 extraction controls

Operational targets must be null until extracted with institution, fiscal year, metric, value/unit, count definition (customers vs accounts vs members), verbatim wording, printed and PDF page, official URL, reported/derived flag, and review state. ATMs/POS are not currently structured observations. NBE industry values remain null in `data/industry_aggregates.json` until page-level extraction and review.

No market-share denominator is available. Display only covered-sample shares until compatible, verified NBE sector data exists; mismatched periods/bases must be flagged rather than silently combined.
