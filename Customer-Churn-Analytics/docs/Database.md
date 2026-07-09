# 🗄️ Database Documentation

**Module:** `src/09_load_to_mysql.py`  
**Phase:** Phase 5 – Database Integration  
**Database:** `telco_churn` (MySQL 8.0)  
**Author:** Tech Mahindra – Data Engineering Team

---

## Overview

The database layer stores all processed analytics and KPI data in a production-ready MySQL database (`telco_churn`). The ETL loader (`09_load_to_mysql.py`) uses **SQLAlchemy + PyMySQL** to read six CSV datasets and load them into six MySQL tables with row-count verification after every load.

---

## Database Architecture

```mermaid
graph TB
    subgraph SOURCES["📁 Source Files"]
        S1["Customer_Analytics.csv\n7,043 rows"]
        S2["Customer_Predictions.csv\n7,043 rows"]
        S3["monthly_kpis.csv"]
        S4["customer_kpis.csv"]
        S5["revenue_kpis.csv"]
        S6["churn_kpis.csv"]
    end

    subgraph LOADER["⚙️ ETL Loader — 09_load_to_mysql.py"]
        L1["SQLAlchemy Engine\nmysql+pymysql://"]
        L2["Validate source files\nbefore any load begins"]
        L3["Sequential table loads\nif_exists='replace'"]
        L4["Row count verification\nSELECT COUNT(*) after each load"]
    end

    subgraph MYSQL["🗄️ MySQL: telco_churn"]
        T1[("customer_analytics")]
        T2[("customer_predictions")]
        T3[("monthly_kpis")]
        T4[("customer_kpis")]
        T5[("revenue_kpis")]
        T6[("churn_kpis")]
    end

    subgraph POWERBI["📊 Consumers"]
        P["Power BI Dashboard\nDirect MySQL connection"]
    end

    S1 --> L1
    S2 --> L1
    S3 --> L1
    S4 --> L1
    S5 --> L1
    S6 --> L1
    L1 --> L2 --> L3 --> L4
    L4 --> T1 & T2 & T3 & T4 & T5 & T6
    T1 & T2 & T3 & T4 & T5 & T6 --> P
```

---

## ER Diagram

```mermaid
erDiagram
    customer_analytics {
        VARCHAR customerID PK
        VARCHAR gender
        INT SeniorCitizen
        VARCHAR Partner
        VARCHAR Dependents
        INT tenure
        VARCHAR PhoneService
        VARCHAR MultipleLines
        VARCHAR InternetService
        VARCHAR OnlineSecurity
        VARCHAR OnlineBackup
        VARCHAR DeviceProtection
        VARCHAR TechSupport
        VARCHAR StreamingTV
        VARCHAR StreamingMovies
        VARCHAR Contract
        VARCHAR PaperlessBilling
        VARCHAR PaymentMethod
        FLOAT MonthlyCharges
        FLOAT TotalCharges
        INT Churn_Flag
        FLOAT Estimated_CLV
        INT Service_Count
        FLOAT Engagement_Score
        FLOAT Loyalty_Score
        FLOAT Churn_Risk_Score
        VARCHAR Churn_Risk_Level
        VARCHAR Retention_Priority
        VARCHAR Tenure_Group
        VARCHAR Revenue_Segment
        VARCHAR Customer_Value
        VARCHAR Monthly_Charge_Category
        INT Contract_Length
        BOOLEAN Has_PhoneService
        BOOLEAN Has_MultipleLines
    }

    customer_predictions {
        VARCHAR customerID PK
        FLOAT MonthlyCharges
        FLOAT TotalCharges
        INT tenure
        INT Churn_Flag
        FLOAT Estimated_CLV
        FLOAT Loyalty_Score
        FLOAT Churn_Risk_Score
        VARCHAR Contract
        VARCHAR InternetService
        VARCHAR PaymentMethod
        VARCHAR Tenure_Group
        VARCHAR Revenue_Segment
        VARCHAR Customer_Value
        VARCHAR Churn_Risk_Level
        INT Predicted_Churn
    }

    monthly_kpis {
        VARCHAR Month PK
        INT Active_Customers
        INT Churned_Customers
        FLOAT Churn_Rate_Pct
        FLOAT Retention_Rate_Pct
        FLOAT Monthly_Revenue
        FLOAT ARPU
    }

    customer_kpis {
        INT Total_Customers
        INT Active_Customers
        INT Churned_Customers
        FLOAT Churn_Rate
        FLOAT Retention_Rate
        INT Premium_Customers
        INT High_Risk_Customers
        FLOAT Average_Tenure
        FLOAT Average_Service_Count
        FLOAT Average_Loyalty_Score
        FLOAT Average_Engagement_Score
    }

    revenue_kpis {
        VARCHAR Segment
        VARCHAR Segment_Value
        INT Customers
        FLOAT Total_Revenue
        FLOAT Avg_Monthly
        FLOAT Revenue_Share_Pct
    }

    churn_kpis {
        VARCHAR Dimension
        VARCHAR Segment
        INT Total
        INT Churned
        INT Active
        FLOAT Churn_Rate_Pct
        FLOAT Retention_Rate_Pct
    }

    customer_analytics ||--|| customer_predictions : "customerID (logical)"
    customer_analytics }|--o{ churn_kpis : "aggregated into"
    customer_analytics }|--o{ revenue_kpis : "aggregated into"
    customer_analytics }|--o{ monthly_kpis : "aggregated into"
    customer_analytics }|--|| customer_kpis : "summarized into"
```

---

## Table Specifications

### `customer_analytics`

The primary analytics table — one row per customer with all 36 engineered features.

| Column | Type | Description |
|--------|------|-------------|
| `customerID` | VARCHAR | Unique customer identifier (primary key) |
| `gender` | VARCHAR | Male / Female |
| `SeniorCitizen` | INT | 1 = Senior, 0 = Non-senior |
| `Partner` | VARCHAR | Yes / No |
| `Dependents` | VARCHAR | Yes / No |
| `tenure` | INT | Months as a customer |
| `PhoneService` | VARCHAR | Yes / No |
| `MultipleLines` | VARCHAR | Yes / No / No phone service |
| `InternetService` | VARCHAR | DSL / Fiber optic / No |
| `OnlineSecurity` | VARCHAR | Yes / No / No internet service |
| `Contract` | VARCHAR | Month-to-month / One year / Two year |
| `PaperlessBilling` | VARCHAR | Yes / No |
| `PaymentMethod` | VARCHAR | Electronic check / Mailed check / Bank transfer / Credit card |
| `MonthlyCharges` | FLOAT | Monthly subscription charge ($) |
| `TotalCharges` | FLOAT | Total lifetime charges ($) |
| `Churn_Flag` | INT | **Target: 1 = Churned, 0 = Retained** |
| `Estimated_CLV` | FLOAT | Estimated Customer Lifetime Value |
| `Service_Count` | INT | Number of services subscribed (1–9) |
| `Engagement_Score` | FLOAT | Service adoption score (0–100) |
| `Loyalty_Score` | FLOAT | Composite loyalty score (0–100) |
| `Churn_Risk_Score` | FLOAT | Risk score (0 = low risk, 100 = high risk) |
| `Churn_Risk_Level` | VARCHAR | High / Medium / Low |
| `Retention_Priority` | VARCHAR | HIGH / MEDIUM / LOW |
| `Tenure_Group` | VARCHAR | New / Growing / Loyal / Premium Customer |
| `Revenue_Segment` | VARCHAR | High / Medium / Low Revenue |
| `Customer_Value` | VARCHAR | High / Medium / Low Value |
| `Monthly_Charge_Category` | VARCHAR | Low / Medium / High / Premium |
| `Contract_Length` | INT | Contract duration in months |

---

### `customer_predictions`

Same as `customer_analytics` plus the ML-generated churn prediction column.

| Column | Type | Description |
|--------|------|-------------|
| *(all customer_analytics columns)* | — | Full feature set |
| `Predicted_Churn` | INT | **0 = Predicted Retained, 1 = Predicted Churned** |

---

### `monthly_kpis`

Monthly time-series KPIs derived from estimated tenure-based months.

| Column | Type | Description |
|--------|------|-------------|
| `Month` | VARCHAR | Month label (e.g., Month_1, Month_2, ...) |
| `Active_Customers` | INT | Estimated active customers that month |
| `Churned_Customers` | INT | Estimated churned customers that month |
| `Churn_Rate_Pct` | FLOAT | Monthly churn rate (%) |
| `Retention_Rate_Pct` | FLOAT | Monthly retention rate (%) |
| `Monthly_Revenue` | FLOAT | Estimated monthly revenue ($) |
| `ARPU` | FLOAT | Average Revenue Per User ($) |

---

### `customer_kpis`

Single-row summary of executive customer metrics.

| Column | Type | Description |
|--------|------|-------------|
| `Total_Customers` | INT | 7,043 |
| `Active_Customers` | INT | 5,174 |
| `Churned_Customers` | INT | 1,869 |
| `Churn_Rate` | FLOAT | 26.54% |
| `Retention_Rate` | FLOAT | 73.46% |
| `Premium_Customers` | INT | 1,102 |
| `High_Risk_Customers` | INT | 1,856 |
| `Average_Tenure` | FLOAT | 32.37 months |

---

### `revenue_kpis`

Multi-dimensional revenue breakdown (by contract, value, segment, internet).

| Column | Type | Description |
|--------|------|-------------|
| `Segment` | VARCHAR | Dimension name (contract, value, etc.) |
| `Segment_Value` | VARCHAR | Specific segment (Month-to-month, High Value, etc.) |
| `Customers` | INT | Customer count in segment |
| `Total_Revenue` | FLOAT | Total revenue from segment ($) |
| `Avg_Monthly` | FLOAT | Average monthly charges ($) |
| `Revenue_Share_Pct` | FLOAT | % of total revenue |

---

### `churn_kpis`

Multi-dimensional churn breakdown by all available dimensions.

| Column | Type | Description |
|--------|------|-------------|
| `Dimension` | VARCHAR | Dimension name (gender, contract, internet, etc.) |
| `Segment` | VARCHAR | Specific segment value |
| `Total` | INT | Total customers in segment |
| `Churned` | INT | Churned customers |
| `Active` | INT | Active customers |
| `Churn_Rate_Pct` | FLOAT | Churn rate (%) |
| `Retention_Rate_Pct` | FLOAT | Retention rate (%) |

---

## ETL Loader — Technical Details

### Connection String

```python
# mysql+pymysql://<user>:<password>@<host>:<port>/<database>
connection_url = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"
engine = create_engine(connection_url)
```

### Load Strategy

```python
df.to_sql(
    name=table_name,
    con=engine,
    if_exists="replace",   # Drop and recreate table on each run
    index=False            # Do not write DataFrame index as a column
)
```

> **Note:** `if_exists="replace"` means **each run fully refreshes** all 6 tables. This is intentional — the pipeline is designed to be re-runnable after any upstream data change.

### Load Order (LOAD_MANIFEST)

The loader processes tables in this fixed order to maintain logical data dependency:

```
1. customer_analytics      ← data/processed/Customer_Analytics.csv
2. customer_predictions    ← data/processed/Customer_Predictions.csv
3. monthly_kpis            ← dashboard/monthly_kpis.csv
4. customer_kpis           ← dashboard/customer_kpis.csv
5. revenue_kpis            ← dashboard/revenue_kpis.csv
6. churn_kpis              ← dashboard/churn_kpis.csv
```

### Verification Step

After each table load, the row count is verified via direct SQL query:

```sql
SELECT COUNT(*) FROM `table_name`;
```

This ensures no silent failures in the write operation.

---

## Database Setup Commands

```sql
-- Create the database
CREATE DATABASE IF NOT EXISTS telco_churn
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

-- Verify tables after loading
USE telco_churn;
SHOW TABLES;

-- Quick row count verification
SELECT 
    'customer_analytics'   AS table_name, COUNT(*) AS rows FROM customer_analytics
UNION ALL
SELECT 'customer_predictions', COUNT(*) FROM customer_predictions
UNION ALL
SELECT 'monthly_kpis', COUNT(*) FROM monthly_kpis
UNION ALL
SELECT 'customer_kpis', COUNT(*) FROM customer_kpis
UNION ALL
SELECT 'revenue_kpis', COUNT(*) FROM revenue_kpis
UNION ALL
SELECT 'churn_kpis', COUNT(*) FROM churn_kpis;
```

---

## Sample Queries

### Top 10 High-Risk Customers for Immediate Outreach

```sql
SELECT 
    customerID,
    Contract,
    tenure,
    MonthlyCharges,
    Churn_Risk_Level,
    Retention_Priority,
    Estimated_CLV
FROM customer_predictions
WHERE Predicted_Churn = 1
  AND Churn_Risk_Level = 'High'
ORDER BY Estimated_CLV DESC
LIMIT 10;
```

### Revenue at Risk from Predicted Churners

```sql
SELECT 
    SUM(MonthlyCharges) AS Monthly_Revenue_At_Risk,
    SUM(TotalCharges)   AS Total_Revenue_At_Risk,
    COUNT(*)            AS Predicted_Churners
FROM customer_predictions
WHERE Predicted_Churn = 1;
```

### Churn Rate by Contract Type

```sql
SELECT 
    Contract,
    COUNT(*) AS Total_Customers,
    SUM(Churn_Flag) AS Churned,
    ROUND(SUM(Churn_Flag) * 100.0 / COUNT(*), 2) AS Churn_Rate_Pct
FROM customer_analytics
GROUP BY Contract
ORDER BY Churn_Rate_Pct DESC;
```

---

*Database documentation maintained by Tech Mahindra – Data Engineering Team*
