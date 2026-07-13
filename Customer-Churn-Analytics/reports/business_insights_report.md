# Business Insights Report
*Generated: 2026-07-13 15:50:56 | Dataset: Customer_Analytics.csv | Rows: 7,043*

---

## Executive Summary

ABC Telecom's customer base of **7,043 subscribers** faces a churn rate of **26.54%** — significantly impacting monthly recurring revenue. A total of **1,856 customers** have been identified as High Churn Risk, and **199 customers** require immediate retention intervention. The average estimated Customer Lifetime Value is **$2,279.58**, underscoring the financial urgency of reducing churn.

---

## Top 10 Business Insights

1. **Overall Churn Rate**: 26.54% (1,869 customers). Industry average for telecom is 15–25%; this dataset is at the high end.

2. **Churn Rate by Gender**: 'Female' has the highest churn rate at 26.9%.

3. **Churn Rate by Contract Type**: 'Month-to-month' has the highest churn rate at 42.7%.

4. **Churn Rate by Internet Service**: 'Fiber optic' has the highest churn rate at 41.9%.

5. **Q1 – Highest churn by contract**: 'Month-to-month' contracts churn at 42.7% — nearly 1.6x the overall average.

6. **Q2 – Highest churn by payment method**: 'Electronic check' has the highest churn rate at 45.3%. Automatic payment methods correlate with lower churn.

7. **Q3 – Highest churn by internet service**: 'Fiber optic' customers churn at 41.9% — likely due to competitive pressure and unmet expectations.

8. **Churn Risk Level**: 1,856 customers (26.4%) are classified as High Risk — this is the immediate intervention priority.

9. **Risk Score Distribution**: Mean score 40.2/100. The bimodal pattern suggests two clearly separable risk populations.

10. **Churn Correlations**: Strongest positive predictor of churn: 'Churn_Risk_Score' (r=0.49). Strongest negative predictor: 'tenure' (r=-0.35). This confirms tenure and loyalty are protective factors against churn.

---

## High Risk Customer Segments

| Segment | Customers | Churn Rate |
|---|---|---|
| Contract: Month-to-month | 3,875 | 42.7% |
| Contract: One year | 1,473 | 11.3% |
| Contract: Two year | 1,695 | 2.8% |
| Tenure: New Customer | 2,186 | 47.4% |
| Tenure: Growing Customer | 1,024 | 28.7% |
| Tenure: Loyal Customer | 1,594 | 20.4% |
| Tenure: Premium Customer | 2,239 | 9.5% |

---

## Revenue Opportunities

- **Premium customers** (1,102, 15.6% of base) generate disproportionately high revenue and must be protected at all costs.
- **Low Revenue segment customers** present an upsell opportunity if retention is secured.
- **Fiber optic customers** have the highest ARPU but also the highest churn — a critical profit paradox requiring urgent product and CX intervention.

---

## Retention Opportunities

- **199 HIGH priority customers**: Month-to-month + High charges + <12 months tenure. Immediate outreach required.
- **Electronic check payers** have the highest churn rate — consider incentivising auto-pay migration.
- **Customers without TechSupport or OnlineSecurity** are at elevated risk — bundled upsells could simultaneously improve retention and ARPU.

---

## Customer Behaviour Observations

- **Service Count**: Average customer subscribes to 4.1 services. Low-engagement customers (1–2 services) are prime upsell targets.
- **Service Adoption**: 'PhoneService' has the highest adoption (90.3%). Security and support add-ons have notably lower take-up, representing growth opportunities.
- **Internet Service**: Fiber optic dominates premium spend. DSL customers represent a potential upgrade pipeline.
- **Gender Distribution**: 'Male' is the dominant group at 50.5% of the 7,043-customer base.
- **Senior Citizen Distribution**: 'Non-Senior' is the dominant group at 83.8% of the 7,043-customer base.

---

## Executive Recommendations

- **Priority 1 – Immediate**: Launch targeted retention campaign for the 199 HIGH priority customers. Offer contract upgrade incentives.

- **Priority 2 – Contract Migration**: Implement Month-to-month to Annual contract migration programme with loyalty discounts.

- **Priority 3 – Fiber Churn**: Conduct root cause analysis on Fiber optic churn — deploy dedicated customer success managers for this segment.

- **Priority 4 – Auto-Pay Migration**: Incentivise electronic check users to switch to automatic payments — proven to reduce churn by 15–20% in similar programmes.

- **Priority 5 – Service Bundling**: Upsell OnlineSecurity and TechSupport to customers with <3 services — increases stickiness and ARPU simultaneously.

- **Priority 6 – New Customer Onboarding**: Invest in the first 12 months of customer experience — new customers churn at the highest rate.

---

## Future Opportunities

- **Phase 3 Machine Learning**: Build a predictive churn model using the engineered features to score every customer monthly.
- **Real-time Scoring**: Integrate churn risk scores into the CRM for live agent visibility during customer calls.
- **A/B Testing**: Run controlled retention experiments on HIGH priority segments to measure campaign ROI.
- **CLV Optimisation**: Develop a CLV-maximisation model that balances retention cost against predicted lifetime revenue.

