# Data Cleaning Report

## Executive Summary

| Metric | Value |
|---|---|
| **Run Date** | 2026-07-13 15:50:17 |
| **Elapsed Time** | 0.27 seconds |
| **Initial Shape** | 7,043 rows × 21 columns |
| **Final Shape** | 7,043 rows × 21 columns |
| **Rows Removed** | 0 |
| **Output File** | `data/processed/Customer_Clean.csv` |

## Cleaning Steps

| Step | Detail |
|---|---|
| Raw Dataset Loaded | 7,043 rows × 21 columns from `Customer.csv` |
| Duplicate Rows | None found – no action required |
| Duplicate Customer IDs | All unique – no action required |
| Blank Strings Converted | 11 blank/whitespace cells converted to NaN before imputation |
| Missing Values Imputed | Total missing cells treated: 11; Columns: TotalCharges (median=1397.47) |
| Text Columns Cleaned | No changes required |
| Numeric Type Validation | No dtype changes required |
| Business Rules - PASS | MonthlyCharges >= 0, TotalCharges >= 0, tenure >= 0, customerID unique, Churn in [Yes, No] |
| Business Rules - VIOLATIONS | None |
| Final – Duplicate Rows | PASS |
| Final – Duplicate IDs | PASS |
| Final – MonthlyCharges dtype | PASS |
| Final – TotalCharges dtype | PASS |
| Final – tenure dtype | PASS |
| Final – Remaining NaN | PASS |
| Final – Dataset Status | READY |
| Export | Saved to `C:\Users\abhij\OneDrive\Desktop\TechM PROJECT\Customer-Churn-Analytics\data\processed\Customer_Clean.csv` | 7,043 rows × 21 columns | 956.06 KB |

## Recommendations

- Validate TotalCharges imputation against CRM source data.
- SeniorCitizen is stored as 0/1 integer; consider converting to categorical ('Yes'/'No') during feature engineering.
- Periodically re-run this pipeline when new raw data is received to maintain data freshness.
