# Month-on-Month KPI Methodology

**Project:** Customer Churn Analytics and Prediction Platform
**Phase:** 3 — Step 2 (Month-on-Month KPI Methodology Design)
**Prepared by:** Data Engineering & Analytics Intern, Tech Mahindra
**Status:** Design document — precedes implementation

---

## 1. Business Problem

The internship assignment requires Month-on-Month (MoM) KPIs and visualizations to demonstrate customer churn trends over time, using the provided Telco churn dataset (`Customer_Analytics.csv`).

## 2. Dataset Limitation

`Customer_Analytics.csv` (7,043 rows, 36 columns) is a **single point-in-time snapshot**, not a time-series or transactional log. Specifically:

- There is no date, timestamp, signup-date, or billing-cycle column in the schema.
- `Churn` / `Churn_Flag` are binary "as of snapshot" labels, not month-tagged events.
- Each `customerID` appears exactly once — there is no repeated observation of the same customer across periods.
- `tenure` is the only time-related field: an integer count of months the customer has been active as of the snapshot (range observed: 0–72 months).

## 3. Why Historical KPIs Cannot Be Directly Calculated

Because no calendar-dated records exist, any attempt to group the raw data by "month" (e.g., grouping on `tenure` and calling it a calendar timeline) would silently relabel a **cross-sectional tenure distribution** as a **time series**. This is technically incorrect and would not withstand review scrutiny — a reviewer asking "which real month does March represent?" could not be given an honest answer under that approach.

## 4. Selected Methodology

**Tenure-Based Cohort Reconstruction, extended with rule-based revenue attribution.**

### Core logic
For each customer with `tenure = n` months:
- The customer is treated as active for **account-months 1 through n** (a relative, cohort-based timeline — "months since acquisition," not a calendar date).
- If `Churn = Yes`, the customer is marked as **churned in account-month n** (their final observed month).
- If `Churn = No`, the customer is marked as **retained/censored** at account-month n (still active at snapshot time, no churn event observed).

This produces a legitimate cohort survival structure — a well-established telecom analytics technique — built entirely from real, observed values (`tenure`, `Churn`, `MonthlyCharges`), with zero invented data.

### Revenue extension
For each active account-month, the customer's `MonthlyCharges` is attributed as that month's revenue contribution. This is a reasonable assumption for telecom billing (monthly recurring charge), not a fabrication, and enables Monthly Revenue and ARPU KPIs.

### Why this approach was chosen over alternatives
| Alternative considered | Reason not selected |
|---|---|
| Synthetic monthly snapshots (randomly assigned calendar dates + simulated noise) | Fabricates data not present in the source; indefensible if questioned |
| Pure scenario/what-if simulation | Represents hypothetical futures, not actual observed churn behavior |
| Reporting `tenure` distribution directly as "MoM KPIs" | Mislabels cross-sectional data as time series — technically incorrect |

Tenure-based cohort reconstruction was selected because it is the only option that is simultaneously **fabrication-free**, **traceable to source fields**, and **capable of producing genuine monthly-trend visuals** (churn rate curve, retention curve, revenue trend).

## 5. Assumptions

1. `tenure` accurately reflects the number of complete months the customer has been active — no gaps or reactivations are assumed.
2. Churned customers churned at the end of their final tenure month (i.e., `tenure` is inclusive of the churn month).
3. `MonthlyCharges` is assumed constant across a customer's full tenure (no mid-tenure price changes, promotions, or plan upgrades are modeled).
4. The account-month axis represents **relative time since acquisition**, not a specific calendar month (e.g., not "January 2024"). This will be explicitly labeled as "Account Month (Relative)" in all outputs and visuals to avoid misrepresentation.
5. Customers with `tenure = 0` are treated as acquired and evaluated within their first partial month.

## 6. Risks

- **Interpretation risk**: Stakeholders unfamiliar with cohort analysis may expect literal calendar months. Mitigated by clear axis labeling and this methodology document.
- **Revenue assumption risk**: Assuming flat `MonthlyCharges` across tenure may slightly misstate revenue for customers who changed plans (not observable in this dataset).
- **Survivorship structure**: Later account-months (e.g., month 70+) naturally have fewer customers (only long-tenured customers reach them), which can make late-month rates statistically noisy. This will be noted in the final report and, where useful, later months may be aggregated into bands.

## 7. Benefits

- Produces genuine, defensible Month-on-Month style KPIs (churn rate, retention rate, revenue, ARPU trends) without inventing any data.
- Fully traceable: any single row in the output can be verified against the source dataset.
- Matches the standard telecom industry practice of cohort/vintage curve analysis for churn.
- Extensible: risk (`Churn_Risk_Score`) and value (`Estimated_CLV`, `Premium_Customer`) KPIs can be layered onto the same monthly structure.

## 8. Implementation Roadmap

| Step | Description | Output |
|---|---|---|
| 1 | Build per-customer account-month cohort table | Intermediate table |
| 2 | Aggregate monthly customer counts (active/new/churned) | `dashboard/monthly_customer_metrics.csv` |
| 3 | Attribute monthly revenue via `MonthlyCharges` | `dashboard/monthly_revenue_metrics.csv` |
| 4 | Calculate churn rate / retention rate per month | Merged into master KPI table |
| 5 | Layer in risk (`Churn_Risk_Score`) and value (`Estimated_CLV`, `Premium_Customer`) KPIs | Merged into master KPI table |
| 6 | Consolidate all monthly tables | `dashboard/monthly_kpis.csv` |
| 7 | Document methodology (this document) | `reports/monthly_kpi_methodology.md` |
| 8 | Build visualizations and narrative report (next phase) | `reports/monthly_kpi_report.md` |

---
*This document defines methodology only. No code, synthetic data, KPI values, or visualizations have been generated at this stage, per project phase scope.*
