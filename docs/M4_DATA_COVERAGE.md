# M4 Data Coverage — Repository Audit

Audit basis: `data/verified_dataset.json` currently in this branch. Blank means no observations in the canonical verified dataset; it does not mean the institution reported zero. The table below reports coverage, not completeness of all financial metrics.

| Institution | Financial years present | Operational fields present in any year (branches / staff / customers / digital users) |
|---|---|---|
| Dashen Bank | 2024/25, 2025/26 | Present in both years (field statuses vary) |
| Wegagen Bank | 2021/22, 2024/25, 2025/26 | Present in all three years (definitions/basis vary) |
| Bank of Abyssinia | 2024/25, 2025/26 | 2025/26 only; 2024/25 operational values are null |
| NIB International Bank | None | None |
| Zemen Bank | None | None |
| Cooperative Bank of Oromia | None | None |
| Hibret Bank | None | None |
| Awash Bank | None | None |
| Commercial Bank of Ethiopia | Not represented as an institution | None |
| National Bank of Ethiopia | No structured observations | None |

## Coverage by requested year

- **2023/24:** no bank-year financial observations in the canonical dataset; the requested pilot cannot make a real-data cross-bank comparison for this period.
- **2021/22:** Wegagen only.
- **2024/25 and 2025/26:** Dashen, Wegagen, and BOA; operational coverage differs by metric/year.
- **CBE 2022/23:** its annual report provides public operational disclosures, but it is not yet an observation in this canonical dataset, and exact printed/PDF page verification is still required before publication.
- The seven-bank M3 status in the supplied specification is not reflected in this checkout's canonical dataset. It must not be represented as seven banks of structured, validated figures until those records are present and tested.

## M4 extraction controls

Operational targets must be null until extracted with institution, fiscal year, metric, value/unit, count definition (customers vs accounts vs members), verbatim wording, printed and PDF page, official URL, reported/derived flag, and review state. ATMs/POS are optional metrics and must remain null when undisclosed. NBE industry values likewise remain null in `data/industry_aggregates.json` until page-level extraction and review.

No market-share denominator is currently available. Display only covered-sample shares until a compatible, verified NBE sector denominator is added; mismatched periods/basis must be flagged rather than silently combined.
