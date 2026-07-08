# Data Profiling Report

## 1. Dataset Overview

- **Number of Rows**: 7043
- **Number of Columns**: 21
- **Dataset Shape**: (7043, 21)
- **Memory Usage**: 6.82 MB
- **Column Names**: customerID, gender, SeniorCitizen, Partner, Dependents, tenure, PhoneService, MultipleLines, InternetService, OnlineSecurity, OnlineBackup, DeviceProtection, TechSupport, StreamingTV, StreamingMovies, Contract, PaperlessBilling, PaymentMethod, MonthlyCharges, TotalCharges, Churn

### Data Types

|                  | Data Type   |
|:-----------------|:------------|
| customerID       | str         |
| gender           | str         |
| SeniorCitizen    | int64       |
| Partner          | str         |
| Dependents       | str         |
| tenure           | int64       |
| PhoneService     | str         |
| MultipleLines    | str         |
| InternetService  | str         |
| OnlineSecurity   | str         |
| OnlineBackup     | str         |
| DeviceProtection | str         |
| TechSupport      | str         |
| StreamingTV      | str         |
| StreamingMovies  | str         |
| Contract         | str         |
| PaperlessBilling | str         |
| PaymentMethod    | str         |
| MonthlyCharges   | float64     |
| TotalCharges     | str         |
| Churn            | str         |

## 6. Cardinality Analysis

| Column Name | Unique Count | Top Value | Least Frequent Value |
|---|---|---|---|
| customerID | 7043 | 0002-ORFBO | 7590-VHVEG |
| gender | 2 | Male | Female |
| Partner | 2 | No | Yes |
| Dependents | 2 | No | Yes |
| PhoneService | 2 | Yes | No |
| MultipleLines | 3 | No | No phone service |
| InternetService | 3 | Fiber optic | No |
| OnlineSecurity | 3 | No | No internet service |
| OnlineBackup | 3 | No | No internet service |
| DeviceProtection | 3 | No | No internet service |
| TechSupport | 3 | No | No internet service |
| StreamingTV | 3 | No | No internet service |
| StreamingMovies | 3 | No | No internet service |
| Contract | 3 | Month-to-month | One year |
| PaperlessBilling | 2 | Yes | No |
| PaymentMethod | 4 | Electronic check | Credit card (automatic) |
| TotalCharges | 6531 |   | 29.85 |
| Churn | 2 | No | Yes |

## 7. Numerical Analysis

|                |   min |    max |      mean |   median |   mode |       std |   variance |   25% |   50% |   75% |
|:---------------|------:|-------:|----------:|---------:|-------:|----------:|-----------:|------:|------:|------:|
| SeniorCitizen  |  0    |   1    |  0.162147 |     0    |   0    |  0.368612 |   0.135875 |   0   |  0    |  0    |
| tenure         |  0    |  72    | 32.3711   |    29    |   1    | 24.5595   | 603.168    |   9   | 29    | 55    |
| MonthlyCharges | 18.25 | 118.75 | 64.7617   |    70.35 |  20.05 | 30.09     | 905.411    |  35.5 | 70.35 | 89.85 |

## 8. Categorical Analysis

### gender Frequency

| gender   |   Count |   Percentage |
|:---------|--------:|-------------:|
| Male     |    3555 |        50.48 |
| Female   |    3488 |        49.52 |

### SeniorCitizen Frequency

|   SeniorCitizen |   Count |   Percentage |
|----------------:|--------:|-------------:|
|               0 |    5901 |        83.79 |
|               1 |    1142 |        16.21 |

### Partner Frequency

| Partner   |   Count |   Percentage |
|:----------|--------:|-------------:|
| No        |    3641 |         51.7 |
| Yes       |    3402 |         48.3 |

### Dependents Frequency

| Dependents   |   Count |   Percentage |
|:-------------|--------:|-------------:|
| No           |    4933 |        70.04 |
| Yes          |    2110 |        29.96 |

### InternetService Frequency

| InternetService   |   Count |   Percentage |
|:------------------|--------:|-------------:|
| Fiber optic       |    3096 |        43.96 |
| DSL               |    2421 |        34.37 |
| No                |    1526 |        21.67 |

### Contract Frequency

| Contract       |   Count |   Percentage |
|:---------------|--------:|-------------:|
| Month-to-month |    3875 |        55.02 |
| Two year       |    1695 |        24.07 |
| One year       |    1473 |        20.91 |

### PaperlessBilling Frequency

| PaperlessBilling   |   Count |   Percentage |
|:-------------------|--------:|-------------:|
| Yes                |    4171 |        59.22 |
| No                 |    2872 |        40.78 |

### PaymentMethod Frequency

| PaymentMethod             |   Count |   Percentage |
|:--------------------------|--------:|-------------:|
| Electronic check          |    2365 |        33.58 |
| Mailed check              |    1612 |        22.89 |
| Bank transfer (automatic) |    1544 |        21.92 |
| Credit card (automatic)   |    1522 |        21.61 |

### Churn Frequency

| Churn   |   Count |   Percentage |
|:--------|--------:|-------------:|
| No      |    5174 |        73.46 |
| Yes     |    1869 |        26.54 |

