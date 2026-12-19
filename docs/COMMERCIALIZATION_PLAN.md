# FinSight Ethiopia — Commercialization Plan

## 1. Commercial Model

FinSight Ethiopia monetizes its three pillars through connected offerings:

| Pillar | Offerings |
|---|---|
| Financial data | Licensed historical datasets, standardized indicators, institution profiles, Excel/CSV data products, benchmarking packages, future data APIs |
| Research & advisory | Premium research publications, competitor intelligence reports, retail banking research, customized research requests, consulting engagements |
| AI software | Source-grounded research assistant, document intelligence, scenario modeling, enterprise analytics |

## 2. Customer Segments and Fit

- **Banking executives / strategy & planning:** executive dashboards, peer benchmarking,
  management reports, scenario simulation
- **Retail banking & product teams:** deposit intelligence, digital banking intelligence,
  product intelligence
- **Finance departments:** standardized historical data, ratios, data exports
- **R&D and researchers:** document library, historical datasets, AI research assistant
- **Consultants:** customized research requests, benchmarking packages, advisory delivery
- **Investors:** institution profiles, historical financials, industry research
- **MFIs and cooperative institutions:** sector-specific benchmarking and data products

## 3. Subscription Tiers (To Be Validated)

| Tier | Target | Typical contents |
|---|---|---|
| Individual | Researchers, students, individual professionals | Dashboard, selected datasets, basic reports |
| Professional | Consultants, analysts, product teams | Full data explorer, benchmarking, AI research, exports |
| Institutional | Banks, MFIs, SACCO unions, investors, enterprises | Multi-user workspaces, licensed datasets, custom research, enterprise analytics |

Pricing should be set through customer discovery in Ethiopia before launch. Any price
points are **hypotheses to validate**, not commitments.

## 4. Revenue Streams

1. Individual and professional subscriptions
2. Institutional/enterprise subscriptions
3. Premium research publications
4. Customized research requests
5. Consulting services
6. Data licensing (historical and standardized datasets)
7. Enterprise analytics and AI deployments
8. Exportable data products and future API access

## 5. Go-to-Market (Ethiopia First)

- Direct engagement with banks, MFIs, SACCO unions, and consulting firms
- Research partnerships with universities, think tanks, and investment firms
- Syndication of standardized datasets and publications
- Executive briefings and scenario workshops as entry-point offerings

## 6. Dependencies and Recurring Service Costs

**Current (approximately zero recurring cost):**

- GitHub repository and Actions (within existing account limits)
- Static hosting via GitHub Pages (free tier; not yet enabled)
- Zero runtime package dependencies

**Future recurring costs:**

- Backend hosting and managed database
- Object storage for source documents
- LLM API usage based on queries/tokens
- PDF/OCR document-processing infrastructure
- Authentication, transactional email, and monitoring

## 7. Unit Economics Notes

- Data licensing and institutional subscriptions should carry the strongest margins
- AI features must track cost per query to keep interpretation affordable
- Document ingestion cost should be amortized across licensed datasets
- Custom research and consulting complement, rather than replace, subscription revenue

## 8. Phasing

Monetization features follow `DEVELOPMENT_ROADMAP.md`: data products after M2–M4,
publications and request workflows after M5/M8, and licensing/API offerings after M9.
No paid functionality is included in the current implementation.

## 9. Publication Center vs Report Generator

The **Research Publication Center** is FinSight's own publishing channel for original
research products (cover page, executive summary, methodology, downloadable PDF) — a
direct revenue and brand-authority channel. The **report generator** is a user-facing
productivity tool that creates documents from user inputs. Both are planned; they are
not interchangeable.
