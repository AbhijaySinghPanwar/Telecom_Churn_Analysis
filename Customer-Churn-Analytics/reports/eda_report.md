# EDA Report – Customer Churn Analytics

*Generated: 2026-07-03 12:41:49*

## Dataset Information

| Parameter | Value |
|---|---|
| **Input File** | `data/processed/Customer_Analytics.csv` |
| **Total Rows** | 7,043 |
| **Total Columns** | 36 |
| **Original Features** | 21 |
| **Engineered Features** | 15 |
| **Pipeline Runtime** | 4.83 seconds |
| **Charts Generated** | 32 |

## Statistical Summary (Numerical Features)

|                  |   count |    mean |     std |   min |    25% |     50% |     75% |     max |
|:-----------------|--------:|--------:|--------:|------:|-------:|--------:|--------:|--------:|
| MonthlyCharges   |    7043 |   64.76 |   30.09 | 18.25 |  35.5  |   70.35 |   89.85 |  118.75 |
| TotalCharges     |    7043 | 2281.92 | 2265.27 | 18.8  | 402.22 | 1397.48 | 3786.6  | 8684.8  |
| tenure           |    7043 |   32.37 |   24.56 |  0    |   9    |   29    |   55    |   72    |
| Estimated_CLV    |    7043 | 2279.58 | 2264.73 |  0    | 394    | 1393.6  | 3786.1  | 8550    |
| Service_Count    |    7043 |    4.15 |    2.31 |  1    |   2    |    4    |    6    |    9    |
| Engagement_Score |    7043 |   46.07 |   25.7  | 11.11 |  22.22 |   44.44 |   66.67 |  100    |
| Loyalty_Score    |    7043 |   42.62 |   26.83 |  5.56 |  19.44 |   37.5  |   63.43 |  100    |
| Churn_Risk_Score |    7043 |   40.21 |   29.69 |  0    |  10    |   40    |   70    |  100    |

## Charts Generated

| # | Chart File | Section | Business Question |
|---|---|---|---|
| 1 | `demographics_gender.png` | Demographics | What is the gender distribution? |
| 2 | `demographics_seniorcitizen.png` | Demographics | What is the SeniorCitizen distribution? |
| 3 | `demographics_partner.png` | Demographics | What is the Partner distribution? |
| 4 | `demographics_dependents.png` | Demographics | What is the Dependents distribution? |
| 5 | `profile_contract_distribution.png` | Customer Profile | What is the contract type mix? |
| 6 | `profile_internet_service.png` | Customer Profile | What internet services do customers use? |
| 7 | `profile_payment_method.png` | Customer Profile | What payment methods do customers prefer? |
| 8 | `profile_paperless_billing.png` | Customer Profile | How many customers use paperless billing? |
| 9 | `profile_tenure_group.png` | Customer Profile | How are customers distributed across tenure groups? |
| 10 | `revenue_monthly_charges_dist.png` | Revenue Analysis | How are monthly charges distributed? |
| 11 | `revenue_total_charges_dist.png` | Revenue Analysis | What is the total charges distribution? |
| 12 | `revenue_segment_distribution.png` | Revenue Analysis | How are customers distributed across revenue segments? |
| 13 | `customer_value_distribution.png` | Revenue Analysis | What is the customer value distribution? |
| 14 | `estimated_clv_distribution.png` | Revenue Analysis | What is the CLV distribution? |
| 15 | `service_count_distribution.png` | Service Analysis | How many services do customers subscribe to? |
| 16 | `service_adoption_rates.png` | Service Analysis | What is the service adoption rate for each product? |
| 17 | `internet_service_breakdown.png` | Service Analysis | What is the internet service subscription split? |
| 18 | `churn_overall_distribution.png` | Churn Analysis | What is the overall churn rate? |
| 19 | `churn_by_gender.png` | Churn Analysis | Churn Rate by Gender |
| 20 | `churn_by_contract.png` | Churn Analysis | Churn Rate by Contract Type |
| 21 | `churn_by_internet_service.png` | Churn Analysis | Churn Rate by Internet Service |
| 22 | `churn_by_payment_method.png` | Churn Analysis | Churn Rate by Payment Method |
| 23 | `churn_by_tenure_group.png` | Churn Analysis | Churn Rate by Tenure Group |
| 24 | `churn_by_revenue_segment.png` | Churn Analysis | Churn Rate by Revenue Segment |
| 25 | `churn_by_customer_value.png` | Churn Analysis | Churn Rate by Customer Value |
| 26 | `churn_by_monthly_charge_category.png` | Churn Analysis | Churn Rate by Monthly Charge Category |
| 27 | `churn_by_service_count.png` | Churn Analysis | Does service count influence churn? |
| 28 | `risk_churn_risk_level.png` | Risk Analysis | How many customers are in each risk level? |
| 29 | `risk_churn_score_histogram.png` | Risk Analysis | How are churn risk scores distributed? |
| 30 | `risk_retention_priority.png` | Risk Analysis | How many customers are in each retention priority? |
| 31 | `risk_loyalty_score_distribution.png` | Risk Analysis | What is the loyalty score distribution? |
| 32 | `correlation_heatmap_features.png` | Correlation Analysis | Which features correlate with Churn? |

## Key Findings

- **Overall Churn Rate**: 26.54% (1,869 customers). Industry average for telecom is 15–25%; this dataset is at the high end.
- **Churn Rate by Gender**: 'Female' has the highest churn rate at 26.9%.
- **Churn Rate by Contract Type**: 'Month-to-month' has the highest churn rate at 42.7%.
- **Churn Rate by Internet Service**: 'Fiber optic' has the highest churn rate at 41.9%.
- **Churn Rate by Payment Method**: 'Electronic check' has the highest churn rate at 45.3%.
- **Churn Risk Level**: 1,856 customers (26.4%) are classified as High Risk — this is the immediate intervention priority.
- **Risk Score Distribution**: Mean score 40.2/100. The bimodal pattern suggests two clearly separable risk populations.
- **Churn Correlations**: Strongest positive predictor of churn: 'Churn_Risk_Score' (r=0.49). Strongest negative predictor: 'tenure' (r=-0.35). This confirms tenure and loyalty are protective factors against churn.
- **TotalCharges ↔ Tenure**: Very strong correlation (r=0.83), as expected — longer-tenured customers accumulate higher lifetime spend.
- **Q1 – Highest churn by contract**: 'Month-to-month' contracts churn at 42.7% — nearly 1.6x the overall average.
- **Q2 – Highest churn by payment method**: 'Electronic check' has the highest churn rate at 45.3%. Automatic payment methods correlate with lower churn.
- **Q3 – Highest churn by internet service**: 'Fiber optic' customers churn at 41.9% — likely due to competitive pressure and unmet expectations.

## Analysis Sections Completed

- 1. Customer Demographics
- 2. Customer Profile
- 3. Revenue Analysis
- 4. Service Analysis
- 5. Churn Analysis (10 charts)
- 6. Risk Analysis
- 7. Correlation Analysis
- 8. Top Business Questions (8 answered)
- 9. Executive Insights Report
- 10. EDA Report
