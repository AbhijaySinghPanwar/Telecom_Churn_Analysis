# 💡 Business Insights Documentation

**Platform:** TechM-Customer-Churn-Analytics  
**Dataset:** ABC Telecom — 7,043 Customer Records  
**Generated From:** `reports/business_insights_report.md`, `reports/kpi_report.md`  
**Author:** Tech Mahindra – Data Science & Analytics

---

## Executive Summary

ABC Telecom's customer base of **7,043 subscribers** faces a churn rate of **26.54%** — significantly above the telecom industry benchmark of 15–20%. A total of **1,856 customers** are classified as High Churn Risk, and **199 customers** require **immediate retention intervention**. The average estimated Customer Lifetime Value (CLV) is **$2,279.58**, underscoring the financial urgency of reducing churn.

> 💰 **Revenue at risk:** With 1,869 churned customers averaging $64.76/month, the monthly recurring revenue loss is approximately **$121,000/month** — equivalent to **$1.45M annually**.

---

## Key Business KPIs

### Customer Health Metrics

| KPI | Value | Benchmark | Status |
|-----|-------|-----------|--------|
| Total Customers | 7,043 | — | ✅ |
| Churn Rate | **26.54%** | 15–20% | 🔴 Above Benchmark |
| Retention Rate | 73.46% | 80–85% | 🟡 Below Target |
| High Risk Customers | 1,856 (26.4%) | <10% | 🔴 Critical |
| Premium Customers | 1,102 (15.6%) | >20% | 🟡 Growth Opportunity |
| Average Tenure | 32.37 months | >36 months | 🟡 Moderate |
| Average Loyalty Score | 42.62 / 100 | >60 | 🔴 Low |
| Average Engagement Score | 46.07 / 100 | >65 | 🟡 Moderate |

### Revenue Metrics

| KPI | Value |
|-----|-------|
| Total Revenue | **$16,071,540.92** |
| ARPU | **$64.76/month** |
| Average Total Charges | **$2,281.92** |
| Average Estimated CLV | **$2,279.58** |
| High-Value Customer Revenue Share | **62.63%** |
| Fiber Optic Revenue Share | **61.75%** |

---

## Churn Analysis by Dimension

### Churn by Contract Type

```mermaid
xychart-beta
    title "Churn Rate by Contract Type"
    x-axis ["Month-to-month", "One year", "Two year"]
    bar [42.71, 11.27, 2.83]
```

| Contract Type | Customers | Churned | Churn Rate | Revenue Share |
|--------------|-----------|---------|-----------|---------------|
| **Month-to-month** | 3,875 | 1,655 | **42.71%** 🔴 | 33.01% |
| One year | 1,473 | 166 | 11.27% 🟡 | 27.80% |
| Two year | 1,695 | 48 | **2.83%** ✅ | 39.18% |

> **Key Insight:** Month-to-month customers churn at **15× the rate** of two-year contract customers. Converting even 20% of month-to-month customers to annual contracts could reduce overall churn by ~5 percentage points.

---

### Churn by Internet Service

| Internet Service | Customers | Churned | Churn Rate | Revenue Share |
|----------------|-----------|---------|-----------|---------------|
| **Fiber optic** | 3,096 | 1,297 | **41.89%** 🔴 | 61.75% |
| DSL | 2,421 | 459 | 18.96% 🟡 | 31.91% |
| No internet | 1,526 | 113 | 7.40% ✅ | 6.34% |

> **Key Insight:** Fiber optic customers represent the **highest revenue segment** (61.75% of total revenue) yet churn at **41.89%** — a critical profit paradox. Service quality investment here has the highest ROI.

---

### Churn by Payment Method

| Payment Method | Customers | Churned | Churn Rate |
|---------------|-----------|---------|-----------|
| **Electronic check** | 2,365 | 1,071 | **45.29%** 🔴 |
| Mailed check | 1,612 | 308 | 19.11% 🟡 |
| Bank transfer (auto) | 1,544 | 258 | 16.71% ✅ |
| Credit card (auto) | 1,522 | 232 | 15.24% ✅ |

> **Key Insight:** Electronic check payers churn at **3× the rate** of automatic payment users. Auto-pay migration campaigns have a clear, measurable impact on retention.

---

### Churn by Tenure Group

| Tenure Group | Customers | Churned | Churn Rate | Retention Rate |
|-------------|-----------|---------|-----------|----------------|
| **New Customer** (0–12 mo) | 2,186 | 1,037 | **47.44%** 🔴 | 52.56% |
| Growing Customer (13–24 mo) | 1,024 | 294 | 28.71% 🟡 | 71.29% |
| Loyal Customer (25–48 mo) | 1,594 | 325 | 20.39% 🟡 | 79.61% |
| Premium Customer (49+ mo) | 2,239 | 213 | **9.51%** ✅ | 90.49% |

> **Key Insight:** Nearly **half of all new customers** churn within the first year. The onboarding experience is the single most impactful intervention point.

---

### Churn by Risk Level

| Risk Level | Customers | Churned | Churn Rate | Recommended Action |
|-----------|-----------|---------|-----------|-------------------|
| **High Risk** | 1,856 | 1,078 | **58.08%** 🔴 | Immediate personalized outreach |
| Medium Risk | 1,986 | 595 | 29.96% 🟡 | Proactive engagement campaigns |
| Low Risk | 3,201 | 196 | 6.12% ✅ | Standard lifecycle marketing |

---

### Churn by Revenue Segment

| Revenue Segment | Customers | Churned | Churn Rate | Revenue Share |
|----------------|-----------|---------|-----------|---------------|
| **High Revenue** | 2,392 | 818 | **34.20%** 🔴 | 61.71% |
| Medium Revenue | 2,324 | 684 | 29.43% 🟡 | 27.93% |
| Low Revenue | 2,327 | 367 | 15.77% ✅ | 10.36% |

> **Key Insight:** High Revenue customers generate **61.71% of total revenue** yet churn at 34.20%. Losing a high-revenue customer costs 3× more than losing a low-revenue one — these require VIP-level retention treatment.

---

## Top 10 Business Insights

1. **Critical Churn Rate:** At **26.54%**, the churn rate is significantly above the industry benchmark of 15–20%. Immediate intervention is required.

2. **Contract Type is the Strongest Churn Driver:** Month-to-month customers churn at **42.71%** — nearly 1.6× the overall average. Contract migration is the #1 retention lever.

3. **Tenure is the Best Churn Predictor:** New customers (0–12 months) churn at **47.44%** — the highest of any segment. The first year is the most critical period.

4. **Fiber Optic Paradox:** Fiber optic customers generate 61.75% of revenue but churn at **41.89%**. This is the most business-critical risk concentration.

5. **Electronic Check Payment Signal:** Electronic check payers churn at **45.29%** — 3× the rate of automatic payment users. Payment friction is a real churn driver.

6. **High Risk Concentration:** 1,856 customers (26.4%) are classified as High Risk with a **58.08% churn rate**. A targeted list for the retention team exists.

7. **Premium Customer Vulnerability:** Only 1,102 customers (15.6%) are Premium, yet they carry disproportionate CLV. Their churn should be treated as a P0 priority.

8. **Bimodal Risk Distribution:** The mean churn risk score of 40.2/100 with a bimodal pattern suggests **two clearly separable risk populations** — making segmentation-based campaigns highly effective.

9. **Strongest Churn Correlation:** `tenure` has the strongest negative correlation with churn (r = -0.35). Loyalty programs that reward tenure are evidence-backed.

10. **199 Customers Need Immediate Intervention:** The HIGH retention priority segment (month-to-month + high charges + <12 months tenure) has a **76.38% churn rate** — these customers are almost certainly leaving without intervention.

---

## Retention Priority Matrix

```mermaid
quadrantChart
    title Customer Retention Priority Matrix
    x-axis Low CLV --> High CLV
    y-axis Low Churn Risk --> High Churn Risk
    quadrant-1 "URGENT ACTION\n(High CLV + High Risk)"
    quadrant-2 "MONITOR CLOSELY\n(Low CLV + High Risk)"
    quadrant-3 "STANDARD CARE\n(Low CLV + Low Risk)"
    quadrant-4 "PROTECT & GROW\n(High CLV + Low Risk)"
    Fiber Optic Month-to-Month: [0.8, 0.85]
    Electronic Check New Customers: [0.35, 0.9]
    Two-Year Premium Customers: [0.9, 0.1]
    Annual Contract Mid-Tenure: [0.6, 0.3]
    DSL Long-Tenure: [0.5, 0.2]
```

---

## Business Recommendations

### 🚨 Priority 1 — Immediate Actions (0–30 Days)

| # | Action | Target | Expected Impact |
|---|--------|--------|----------------|
| 1 | Launch targeted retention for **199 HIGH priority** customers | HIGH retention priority list | Prevent ~152 imminent churns |
| 2 | Contract upgrade campaign with discount incentives | 3,875 month-to-month customers | ~20% churn reduction |
| 3 | New customer onboarding overhaul — 6/12-month milestones | New customers (2,186) | Reduce 47.44% early churn |
| 4 | Fiber optic NPS audit and dedicated success managers | 3,096 fiber customers | Understand and address root causes |

### 📅 Priority 2 — Medium-Term Actions (30–90 Days)

| # | Action | Target | Expected Impact |
|---|--------|--------|----------------|
| 5 | Auto-pay migration campaign with incentives | 2,365 electronic check payers | 15–20% churn reduction in segment |
| 6 | Premium Customer VIP programme | 1,102 premium customers | Protect $10M revenue segment |
| 7 | Service bundling upsell | Customers with <3 services | Increase stickiness + ARPU |
| 8 | Power BI monthly KPI reviews | C-Suite and VP Retention | Enable data-driven decisions |

### 🔭 Priority 3 — Strategic Initiatives (90+ Days)

| # | Initiative | Description |
|---|-----------|-------------|
| 9 | Real-time churn scoring | Score customers weekly via automated pipeline |
| 10 | CLV-weighted retention investment | Spend proportional to predicted lifetime value |
| 11 | A/B testing framework | Measure ROI of retention campaigns |
| 12 | Peer-influence network analysis | Community detection for propagation effects |

---

## Revenue Opportunity Sizing

| Opportunity | Revenue Impact (Annual) |
|-------------|------------------------|
| Reduce churn rate from 26.54% to 20% | +$1.3M (retained customers × ARPU × 12) |
| Convert 50% of electronic check payers to auto-pay | +$400K (estimated 15% churn reduction) |
| Contract upgrade for 20% of month-to-month customers | +$320K (reduced early exits) |
| Premium Customer protection programme | +$260K (prevent 10% premium churn) |
| **Total Addressable Retention Opportunity** | **~$2.3M annually** |

---

*Business Insights derived from `src/05_eda.py`, `src/06_kpi_engine.py`, and `src/08_churn_prediction.py`*  
*Report generated: 2026-07-03 | Dataset: Customer_Analytics.csv (7,043 rows)*
