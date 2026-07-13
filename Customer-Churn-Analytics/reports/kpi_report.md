# Customer Churn Analytics – KPI Report
### Phase 3 | Business KPI Engine | Step 1

**Generated:** 2026-07-13 15:51:19
**Platform:** Tech Mahindra – Customer Churn Analytics and Prediction Platform
**Pipeline Runtime:** 0.12 seconds
**Validation Status:** ✅ ALL VALIDATIONS PASSED

---

## 1. Executive Summary

This report presents executive-level business KPIs derived from the
**Customer_Analytics.csv** dataset, which contains **7,043** telecom
customers with 36 feature dimensions.

| Metric | Value |
|---|---|
| Total Customers | 7,043 |
| Active Customers | 5,174 |
| Churned Customers | 1,869 |
| Overall Churn Rate | **26.54%** |
| Retention Rate | **73.46%** |
| Total Revenue | **$16,071,540.92** |
| Average Revenue Per User (ARPU) | **$64.76/month** |
| Average Estimated CLV | **$2,279.58** |
| Premium Customers | 1,102 (15.6%) |
| High Risk Customers | 1,856 (26.4%) |

> **Key Insight:** The overall churn rate of **26.54%** represents
> a significant revenue exposure. With **1,856** customers classified
> as High Risk, proactive retention campaigns are critical to protecting the
> **$16,071,541** revenue base.

---

## 2. Customer KPIs

### 2.1 Customer Base Overview

| KPI | Value | Unit |
|---|---|---|
| Total Customers | 7,043.00 | Count |
| Active Customers | 5,174.00 | Count |
| Churned Customers | 1,869.00 | Count |
| Retention Rate | 73.46 | % |
| Churn Rate | 26.54 | % |
| Premium Customers | 1,102.00 | Count |
| High Risk Customers | 1,856.00 | Count |
| Average Tenure | 32.37 | Months |
| Average Service Count | 4.15 | Services |
| Average Loyalty Score | 42.62 | Score |
| Average Engagement Score | 46.07 | Score |

### 2.2 Customer Segmentation Insights

- **Retention Rate of 73.46%** indicates 73 out of every 100 customers remain active.
- **1,102 Premium Customers** represent the highest-value segment for retention investment.
- **Average Tenure of 32.4 months** suggests a moderately mature customer base.
- **Average Engagement Score of 46.1/100** signals opportunities to deepen service adoption.
- **Average Loyalty Score of 42.6/100** reflects composite tenure, contract, and engagement health.

---

## 3. Revenue KPIs

### 3.1 Revenue Summary

| KPI | Value | Unit |
|---|---|---|
| Total Revenue | $16,071,540.92 | $ |
| Average Revenue Per User | $64.76 | $/Month |
| Average Monthly Charges | $64.76 | $/Month |
| Average Total Charges | $2,281.92 | $ |
| Average Estimated CLV | $2,279.58 | $ |

### 3.2 Revenue by Contract Type

| Contract Type | Customers | Total Revenue ($) | Avg Monthly ($) | Revenue Share (%) |
|---|---|---|---|---|
| Month-to-month | 3,875 | 5,305,861.50 | 66.40 | 33.01 |
| One year | 1,473 | 4,468,450.97 | 65.05 | 27.80 |
| Two year | 1,695 | 6,297,228.45 | 60.77 | 39.18 |

### 3.3 Revenue by Customer Value

| Customer Value | Customers | Total Revenue ($) | Avg CLV ($) | Revenue Share (%) |
|---|---|---|---|---|
| High Value | 1,761 | 10,065,866.60 | 5,712.30 | 62.63 |
| Low Value | 1,761 | 270,118.40 | 153.98 | 1.68 |
| Medium Value | 3,521 | 5,735,555.92 | 1,625.84 | 35.69 |

### 3.4 Revenue by Revenue Segment

| Revenue Segment | Customers | Total Revenue ($) | Avg Monthly ($) | Revenue Share (%) |
|---|---|---|---|---|
| High Revenue | 2,392 | 9,917,993.70 | 97.07 | 61.71 |
| Low Revenue | 2,327 | 1,664,686.20 | 27.76 | 10.36 |
| Medium Revenue | 2,324 | 4,488,861.03 | 68.56 | 27.93 |

### 3.5 Revenue by Internet Service

| Internet Service | Customers | Total Revenue ($) | Avg Monthly ($) | Revenue Share (%) |
|---|---|---|---|---|
| DSL | 2,421 | 5,128,398.22 | 58.10 | 31.91 |
| Fiber optic | 3,096 | 9,923,622.95 | 91.50 | 61.75 |
| No | 1,526 | 1,019,519.75 | 21.08 | 6.34 |

---

## 4. Churn KPIs

### 4.1 Overall Churn Rate

| Metric | Value |
|---|---|
| Total Customers | 7,043 |
| Churned Customers | 1,869 |
| Active Customers | 5,174 |
| **Overall Churn Rate** | **26.54%** |
| **Overall Retention Rate** | **73.46%** |


### 4.2 Churn by Gender

| Gender | Total | Churned | Churn Rate (%) | Retention Rate (%) |
|---|---|---|---|---|
| Female | 3,488 | 939 | 26.92 | 73.08 |
| Male | 3,555 | 930 | 26.16 | 73.84 |

### 4.3 Churn by Contract Type

| Contract | Total | Churned | Churn Rate (%) | Retention Rate (%) |
|---|---|---|---|---|
| Month-to-month | 3,875 | 1,655 | 42.71 | 57.29 |
| One year | 1,473 | 166 | 11.27 | 88.73 |
| Two year | 1,695 | 48 | 2.83 | 97.17 |

### 4.4 Churn by Internet Service

| Internet Service | Total | Churned | Churn Rate (%) | Retention Rate (%) |
|---|---|---|---|---|
| DSL | 2,421 | 459 | 18.96 | 81.04 |
| Fiber optic | 3,096 | 1,297 | 41.89 | 58.11 |
| No | 1,526 | 113 | 7.40 | 92.60 |

### 4.5 Churn by Payment Method

| Payment Method | Total | Churned | Churn Rate (%) | Retention Rate (%) |
|---|---|---|---|---|
| Bank transfer (automatic) | 1,544 | 258 | 16.71 | 83.29 |
| Credit card (automatic) | 1,522 | 232 | 15.24 | 84.76 |
| Electronic check | 2,365 | 1,071 | 45.29 | 54.71 |
| Mailed check | 1,612 | 308 | 19.11 | 80.89 |

### 4.6 Churn by Tenure Group

| Tenure Group | Total | Churned | Churn Rate (%) | Retention Rate (%) |
|---|---|---|---|---|
| Growing Customer | 1,024 | 294 | 28.71 | 71.29 |
| Loyal Customer | 1,594 | 325 | 20.39 | 79.61 |
| New Customer | 2,186 | 1,037 | 47.44 | 52.56 |
| Premium Customer | 2,239 | 213 | 9.51 | 90.49 |

### 4.7 Churn by Revenue Segment

| Revenue Segment | Total | Churned | Churn Rate (%) | Retention Rate (%) |
|---|---|---|---|---|
| High Revenue | 2,392 | 818 | 34.20 | 65.80 |
| Low Revenue | 2,327 | 367 | 15.77 | 84.23 |
| Medium Revenue | 2,324 | 684 | 29.43 | 70.57 |

### 4.8 Churn by Customer Value

| Customer Value | Total | Churned | Churn Rate (%) | Retention Rate (%) |
|---|---|---|---|---|
| High Value | 1,761 | 255 | 14.48 | 85.52 |
| Low Value | 1,761 | 764 | 43.38 | 56.62 |
| Medium Value | 3,521 | 850 | 24.14 | 75.86 |

### 4.9 Churn by Risk Level

| Risk Level | Total | Churned | Churn Rate (%) | Retention Rate (%) |
|---|---|---|---|---|
| High Risk | 1,856 | 1,078 | 58.08 | 41.92 |
| Low Risk | 3,201 | 196 | 6.12 | 93.88 |
| Medium Risk | 1,986 | 595 | 29.96 | 70.04 |

### 4.10 Retention Priority Distribution

| Priority | Customers | Churned | Churn Rate (%) | Base Share (%) |
|---|---|---|---|---|
| HIGH | 199 | 152 | 76.38 | 2.83 |
| LOW | 3,435 | 953 | 27.74 | 48.77 |
| MEDIUM | 3,409 | 764 | 22.41 | 48.40 |

---

## 5. Key Findings

1. **Critical Churn Rate:** The overall churn rate is **26.54%**, which is significantly elevated compared to the telecom industry benchmark of ~15%. Immediate intervention is recommended.

2. **Contract Type is the Strongest Churn Driver:** **Month-to-month** customers churn at a rate of **42.71%** — the highest across all contract types. Converting month-to-month customers to long-term contracts should be the primary retention lever.

3. **Tenure is Inversely Correlated with Churn:** **New Customer** customers exhibit the highest churn rate at **47.44%**, confirming that the first 12 months of the customer relationship are the highest-risk period.

4. **Internet Service Drives Churn Exposure:** **Fiber optic** internet service customers show a churn rate of **41.89%**, likely driven by competition and service quality expectations.

5. **Electronic Check Payment Signals Churn Risk:** **Electronic check** customers have a churn rate of **45.29%** — the highest among all payment methods — suggesting a correlation between payment friction and dissatisfaction.

6. **High Risk Concentration:** **1,856** customers (26.4% of the base) are classified as High Risk, representing a concentrated target list for the retention team.

7. **Premium Customer Protection:** Only **1,102** customers (15.6%) are classified as Premium, yet they represent disproportionate revenue. Their churn should be treated as a P0 priority.

---

## 6. Recommendations

### 6.1 Immediate Actions (0–30 Days)

| # | Action | Target Segment | Expected Impact |
|---|---|---|---|
| 1 | Launch month-to-month to annual contract upgrade campaign | Month-to-month customers | Reduce churn risk by ~20% |
| 2 | Deploy personalised outreach to all High Risk customers | 1,856 High Risk accounts | Intercept potential churners before loss |
| 3 | Offer tenure loyalty bonuses at 6-month and 12-month milestones | New Customer segment | Reduce early-stage churn |
| 4 | Audit Fiber Optic service quality and NPS | Fiber optic subscribers | Address service-driven churn |

### 6.2 Medium-Term Actions (30–90 Days)

| # | Action | Target Segment | Expected Impact |
|---|---|---|---|
| 5 | Incentivise auto-payment adoption (bank transfer / credit card) | Electronic check payers | Reduce payment-friction churn |
| 6 | Design Premium Customer VIP programme | 1,102 Premium accounts | Protect highest-value revenue |
| 7 | Implement proactive service upsell for low-engagement customers | Low Engagement Score | Increase stickiness |
| 8 | Build monthly KPI dashboards in Power BI for executive review | C-Suite & VP Retention | Enable data-driven decisions |

### 6.3 Strategic Recommendations (90+ Days)

| # | Action | Description |
|---|---|---|
| 9 | Develop ML Churn Prediction Model | Use engineered features to build a classification model (Phase 3, Step 2) |
| 10 | Implement real-time churn scoring | Score customers weekly and trigger automated retention workflows |
| 11 | CLV-weighted retention investment | Prioritise retention spend proportional to Estimated_CLV |

---

## 7. KPI Validation Report

**Validation Status:** ✅ ALL VALIDATIONS PASSED

```
[Customer KPIs]
PASS  Customer KPIs: No null values.
PASS  Churn Rate (26.54%) + Retention Rate (73.46%) = 100%
PASS  Active (5,174) + Churned (1,869) = Total (7,043)
PASS  Total Customers matches dataset: 7,043
PASS  All Customer KPI values are non-negative.

[Revenue KPIs]
PASS  Revenue Summary KPIs: No null values.
PASS  Revenue by_contract: Revenue_Share_Pct sums to 100.0%
PASS  Revenue by_customer_value: Revenue_Share_Pct sums to 100.0%
PASS  Revenue by_revenue_segment: Revenue_Share_Pct sums to 100.0%
PASS  Revenue by_internet: Revenue_Share_Pct sums to 100.0%

[Churn KPIs]
PASS  Churn by_gender: No null values.
PASS  Churn by_gender: All Churn + Retention rates sum to 100%.
PASS  Churn by_gender: All Churn_Rate_Pct values in [0, 100].
PASS  Churn by_contract: No null values.
PASS  Churn by_contract: All Churn + Retention rates sum to 100%.
PASS  Churn by_contract: All Churn_Rate_Pct values in [0, 100].
PASS  Churn by_internet: No null values.
PASS  Churn by_internet: All Churn + Retention rates sum to 100%.
PASS  Churn by_internet: All Churn_Rate_Pct values in [0, 100].
PASS  Churn by_payment_method: No null values.
PASS  Churn by_payment_method: All Churn + Retention rates sum to 100%.
PASS  Churn by_payment_method: All Churn_Rate_Pct values in [0, 100].
PASS  Churn by_tenure_group: No null values.
PASS  Churn by_tenure_group: All Churn + Retention rates sum to 100%.
PASS  Churn by_tenure_group: All Churn_Rate_Pct values in [0, 100].
PASS  Churn by_revenue_segment: No null values.
PASS  Churn by_revenue_segment: All Churn + Retention rates sum to 100%.
PASS  Churn by_revenue_segment: All Churn_Rate_Pct values in [0, 100].
PASS  Churn by_customer_value: No null values.
PASS  Churn by_customer_value: All Churn + Retention rates sum to 100%.
PASS  Churn by_customer_value: All Churn_Rate_Pct values in [0, 100].
PASS  Churn by_risk_level: No null values.
PASS  Churn by_risk_level: All Churn + Retention rates sum to 100%.
PASS  Churn by_risk_level: All Churn_Rate_Pct values in [0, 100].
```

---

## 8. Pipeline Metadata

| Attribute | Value |
|---|---|
| Source Dataset | Customer_Analytics.csv |
| Dataset Shape | 7,043 rows × 36 columns |
| KPI Engine Version | 1.0.0 |
| Report Generated | 2026-07-13 15:51:19 |
| Pipeline Runtime | 0.12 seconds |
| Dashboard Exports | customer_kpis.csv, revenue_kpis.csv, churn_kpis.csv |
| Report Path | reports/kpi_report.md |
| Log Path | logs/kpi_engine.log |

---
*This report was automatically generated by the Tech Mahindra Customer Churn Analytics
and Prediction Platform – Business KPI Engine (Phase 3, Step 1).*
