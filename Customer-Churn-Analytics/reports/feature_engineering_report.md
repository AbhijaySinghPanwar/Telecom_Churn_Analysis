# Feature Engineering Report

## Executive Summary

| Metric | Value |
|---|---|
| **Run Date** | 2026-07-13 15:50:33 |
| **Elapsed Time** | 0.13 seconds |
| **Input File** | `data/processed/Customer_Clean.csv` |
| **Output File** | `data/processed/Customer_Analytics.csv` |
| **Dataset Rows** | 7,043 |
| **Original Columns** | 21 |
| **Engineered Features** | 15 |
| **Total Columns** | 36 |

## Feature Catalogue

| Feature | Business Purpose | Creation Logic | Data Type |
|---|---|---|---|
| **Tenure_Group** | Customer lifecycle segmentation | Bins: 0-12=New, 13-24=Growing, 25-48=Loyal, 49+=Premium | `str` |
| **Monthly_Charge_Category** | Pricing segmentation | Quartile split: Q1=Low, Q1-Q3=Medium, >Q3=High | `str` |
| **Customer_Value** | Revenue contribution tier | TotalCharges quartile split: Low / Medium / High Value | `str` |
| **Service_Count** | Customer engagement depth | Sum of active subscribed services (0-9) | `int64` |
| **Churn_Flag** | ML binary target variable | Churn Yes=1 / No=0 | `int64` |
| **Revenue_Segment** | Revenue band classification | MonthlyCharges p33/p66 quantile split | `str` |
| **Contract_Length** | Numeric contract commitment | Month-to-month=1, One year=12, Two year=24 | `int64` |
| **Customer_Lifecycle_Stage** | Intuitive lifecycle label | Tenure bins: 0-6=New, 7-18=Growing, 19-36=Established, 37+=Loyal | `str` |
| **Engagement_Score** | Normalised engagement metric | (Service_Count / max) * 100, range 0-100 | `float64` |
| **Loyalty_Score** | Composite retention indicator | Weighted average of tenure, contract, engagement, range 0-100 | `float64` |
| **Premium_Customer** | Executive high-value flag | Customer_Value=High AND Monthly_Charge_Category=High | `bool` |
| **Retention_Priority** | Operational retention urgency | HIGH: MTM + High Charges + Tenure<12; MEDIUM: Medium Value; else LOW | `str` |
| **Estimated_CLV** | Simplified lifetime value estimate | MonthlyCharges * tenure | `float64` |
| **Churn_Risk_Score** | Rule-based risk score | Weighted sum of contract/charge/tenure/service risk factors, 0-100 | `float64` |
| **Churn_Risk_Level** | Operational risk tier label | Score<40=Low Risk, 40-69=Medium Risk, 70+=High Risk | `str` |

## Validation Results

```
PASS  'Tenure_Group': dtype=str, nulls=0
PASS  'Monthly_Charge_Category': dtype=str, nulls=0
PASS  'Customer_Value': dtype=str, nulls=0
PASS  'Service_Count': dtype=int64, nulls=0
PASS  'Churn_Flag': dtype=int64, nulls=0
PASS  'Revenue_Segment': dtype=str, nulls=0
PASS  'Contract_Length': dtype=int64, nulls=0
PASS  'Customer_Lifecycle_Stage': dtype=str, nulls=0
PASS  'Engagement_Score': dtype=float64, nulls=0
PASS  'Loyalty_Score': dtype=float64, nulls=0
PASS  'Premium_Customer': dtype=bool, nulls=0
PASS  'Retention_Priority': dtype=str, nulls=0
PASS  'Estimated_CLV': dtype=float64, nulls=0
PASS  'Churn_Risk_Score': dtype=float64, nulls=0
PASS  'Churn_Risk_Level': dtype=str, nulls=0
RANGE PASS  'Service_Count': all values in [0, 9]
RANGE PASS  'Churn_Flag': all values in [0, 1]
RANGE PASS  'Contract_Length': all values in [1, 24]
RANGE PASS  'Engagement_Score': all values in [0.0, 100.0]
RANGE PASS  'Loyalty_Score': all values in [0.0, 100.0]
RANGE PASS  'Churn_Risk_Score': all values in [0.0, 100.0]
RANGE PASS  'Estimated_CLV': all values in [0.0, inf]

Overall: ALL VALIDATIONS PASSED
```

## Sample Output (First 5 Rows – Engineered Columns)

| Tenure_Group   | Monthly_Charge_Category   | Customer_Value   |   Service_Count |   Churn_Flag | Revenue_Segment   |   Contract_Length | Customer_Lifecycle_Stage   |   Engagement_Score |   Loyalty_Score | Premium_Customer   | Retention_Priority   |   Estimated_CLV |   Churn_Risk_Score | Churn_Risk_Level   |
|:---------------|:--------------------------|:-----------------|----------------:|-------------:|:------------------|------------------:|:---------------------------|-------------------:|----------------:|:-------------------|:---------------------|----------------:|-------------------:|:-------------------|
| New Customer   | Low                       | Low Value        |               2 |            0 | Low Revenue       |                 1 | New                        |              22.22 |            9.26 | False              | LOW                  |           29.85 |                 80 | High Risk          |
| Loyal Customer | Medium                    | Medium Value     |               4 |            0 | Medium Revenue    |                12 | Established                |              44.44 |           47.22 | False              | MEDIUM               |         1936.3  |                 10 | Low Risk           |
| New Customer   | Medium                    | Low Value        |               4 |            1 | Medium Revenue    |                 1 | New                        |              44.44 |           17.13 | False              | LOW                  |          107.7  |                 70 | High Risk          |
| Loyal Customer | Medium                    | Medium Value     |               4 |            0 | Low Revenue       |                12 | Loyal                      |              44.44 |           52.31 | False              | MEDIUM               |         1903.5  |                  0 | Low Risk           |
| New Customer   | Medium                    | Low Value        |               2 |            1 | Medium Revenue    |                 1 | New                        |              22.22 |            9.72 | False              | LOW                  |          141.4  |                 80 | High Risk          |

## Feature Distribution Summary

### Tenure_Group

| Tenure_Group     |   Count |   Percentage |
|:-----------------|--------:|-------------:|
| Premium Customer |    2239 |        31.79 |
| New Customer     |    2186 |        31.04 |
| Loyal Customer   |    1594 |        22.63 |
| Growing Customer |    1024 |        14.54 |

### Monthly_Charge_Category

| Monthly_Charge_Category   |   Count |   Percentage |
|:--------------------------|--------:|-------------:|
| Medium                    |    3523 |        50.02 |
| Low                       |    1762 |        25.02 |
| High                      |    1758 |        24.96 |

### Customer_Value

| Customer_Value   |   Count |   Percentage |
|:-----------------|--------:|-------------:|
| Medium Value     |    3521 |        49.99 |
| Low Value        |    1761 |        25    |
| High Value       |    1761 |        25    |

### Revenue_Segment

| Revenue_Segment   |   Count |   Percentage |
|:------------------|--------:|-------------:|
| High Revenue      |    2392 |        33.96 |
| Low Revenue       |    2327 |        33.04 |
| Medium Revenue    |    2324 |        33    |

### Customer_Lifecycle_Stage

| Customer_Lifecycle_Stage   |   Count |   Percentage |
|:---------------------------|--------:|-------------:|
| Loyal                      |    3001 |        42.61 |
| New                        |    1481 |        21.03 |
| Established                |    1308 |        18.57 |
| Growing                    |    1253 |        17.79 |

### Retention_Priority

| Retention_Priority   |   Count |   Percentage |
|:---------------------|--------:|-------------:|
| LOW                  |    3435 |        48.77 |
| MEDIUM               |    3409 |        48.4  |
| HIGH                 |     199 |         2.83 |

### Churn_Risk_Level

| Churn_Risk_Level   |   Count |   Percentage |
|:-------------------|--------:|-------------:|
| Low Risk           |    3201 |        45.45 |
| Medium Risk        |    1986 |        28.2  |
| High Risk          |    1856 |        26.35 |

## Business Benefits

- **Retention Teams**: `Retention_Priority` and `Churn_Risk_Level` immediately identify accounts requiring urgent outreach.
- **Finance / Revenue**: `Revenue_Segment`, `Customer_Value`, and `Estimated_CLV` enable revenue-at-risk quantification.
- **Product Teams**: `Service_Count` and `Engagement_Score` highlight upsell opportunities among low-engagement customers.
- **Executive Dashboards**: `Premium_Customer`, `Tenure_Group`, and `Churn_Risk_Level` provide board-level KPI inputs.
- **Machine Learning**: `Churn_Flag`, `Churn_Risk_Score`, `Loyalty_Score`, and `Engagement_Score` serve as both targets and high-signal features for churn prediction models.

## Recommendations

- Refine `Churn_Risk_Score` thresholds using model-derived feature importances from Phase 3 ML models.
- Enrich `Estimated_CLV` with actual contract end dates and discount adjustments when CRM data becomes available.
- Revisit `Loyalty_Score` weights quarterly as business strategy evolves.
- Use `Retention_Priority = HIGH` as the seed list for the next proactive outreach campaign.
