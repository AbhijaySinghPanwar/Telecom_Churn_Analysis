# 🏗️ System Architecture

**Platform:** TechM-Customer-Churn-Analytics  
**Version:** 1.0  
**Author:** Tech Mahindra – Data Science & Engineering

---

## Overview

The Customer Churn Analytics platform follows a **modular, phase-gated ETL → ML → Dashboard** architecture. Each phase is implemented as an independent Python script with its own logging, validation, and output, making the pipeline both auditable and maintainable.

---

## High-Level Architecture Diagram

```mermaid
graph TB
    subgraph RAW["📥 Raw Input Layer"]
        A[("Customer.csv\n7,043 records\n21 raw features")]
        B[("XML Billing Files\n.dat XSLT-parsed")]
    end

    subgraph INGEST["Phase 1 — Ingestion & Quality"]
        C["01_data_ingestion.py\nSchema validation\nLogging & audit"]
        D["02_data_quality.py\nNull checks\nData profiling\nDuplicate detection"]
    end

    subgraph TRANSFORM["Phase 2 — Transformation"]
        E["03_data_cleaning.py\nImputation\nType casting\nStandardization"]
        F["04_feature_engineering.py\n15 new features\nCLV · Loyalty · Risk\nCustomer segments"]
    end

    subgraph ANALYTICS["Phase 3 — Analytics"]
        G["05_eda.py\n32 Visualizations\nChurn, Revenue,\nDemographics analysis"]
        H["06_kpi_engine.py\nBusiness KPIs\nCustomer · Revenue\nChurn · Segment KPIs"]
        I["07_monthly_kpis.py\nTime-series KPIs\nMonthly trends"]
    end

    subgraph ML["Phase 4 — Machine Learning"]
        J["08_churn_prediction.py\nLogistic Regression\nRandom Forest\nGradient Boosting\nFeature Importance\nConfusion Matrix"]
    end

    subgraph LOAD["Phase 5 — Data Loading"]
        K["09_load_to_mysql.py\nSQLAlchemy ETL\n6 MySQL tables\nRow count verification"]
    end

    subgraph STORAGE["🗄️ Storage Layer"]
        L[("data/processed/\nCustomer_Clean.csv\nCustomer_Analytics.csv\nCustomer_Predictions.csv")]
        M[("MySQL: telco_churn\ncustomer_analytics\ncustomer_predictions\nmonthly_kpis\ncustomer_kpis\nrevenue_kpis\nchurn_kpis")]
        N[("models/\nlogistic_regression.pkl\nrandom_forest.pkl\ngradient_boosting.pkl")]
    end

    subgraph OUTPUT["📊 Output Layer"]
        O["Power BI Dashboard\ntech m.pbix\nExecutive Reports"]
        P["45 Visualizations\nPNG charts"]
        Q["12 Markdown Reports\nAuto-generated"]
        R["Application Logs\nlogs/*.log"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G & H & I & J
    G --> P
    H & I --> L
    J --> N
    J --> L
    L --> K --> M
    M --> O
    Q --> O
    C & D & E & F & G & H & I & J & K --> R
```

---

## Component Architecture

### Source Code Structure (`src/`)

```mermaid
graph LR
    subgraph UTILS["src/utils/ — Shared Infrastructure"]
        U1["logger.py\nLogging factory"]
        U2["helpers.py\nFile I/O · CSV · MD"]
        U3["constants.py\nProject constants"]
    end

    subgraph CONFIG["config/"]
        C1["settings.py\nPaths · DB creds\nLogging config"]
    end

    subgraph PIPELINE["src/ — Pipeline Modules"]
        P1["01_data_ingestion.py"]
        P2["02_data_quality.py"]
        P3["03_data_cleaning.py"]
        P4["04_feature_engineering.py"]
        P5["05_eda.py"]
        P6["06_kpi_engine.py"]
        P7["07_monthly_kpis.py"]
        P8["08_churn_prediction.py"]
        P9["09_load_to_mysql.py"]
    end

    C1 --> PIPELINE
    UTILS --> PIPELINE
```

---

## Data Flow Architecture

```mermaid
sequenceDiagram
    participant CSV as Customer.csv
    participant ING as 01_data_ingestion
    participant QC as 02_data_quality
    participant CLN as 03_data_cleaning
    participant FE as 04_feature_engineering
    participant EDA as 05_eda
    participant KPI as 06_kpi_engine
    participant ML as 08_churn_prediction
    participant DB as 09_load_to_mysql
    participant MySQL as MySQL DB
    participant PBI as Power BI

    CSV->>ING: Load raw CSV (7,043 rows × 21 cols)
    ING->>QC: Validated DataFrame
    QC->>CLN: Profiled DataFrame + quality report
    CLN->>FE: Clean DataFrame → Customer_Clean.csv
    FE->>EDA: Analytics DataFrame (36 cols) → Customer_Analytics.csv
    FE->>KPI: Analytics DataFrame
    EDA->>EDA: Generate 32 charts → visualizations/
    KPI->>KPI: Compute KPIs → dashboard/*.csv
    FE->>ML: Analytics DataFrame
    ML->>ML: Train LR + RF + GB
    ML->>ML: Evaluate → Select best (LR: ROC-AUC 0.8443)
    ML->>MySQL: Customer_Predictions.csv
    KPI->>MySQL: KPI CSVs (4 tables)
    DB->>MySQL: Load all 6 tables via SQLAlchemy
    MySQL->>PBI: Direct DB connection
    PBI->>PBI: Render executive dashboards
```

---

## ETL Pipeline Design

### Design Principles

| Principle | Implementation |
|-----------|---------------|
| **Idempotency** | Each script can be re-run without side effects |
| **Fail-fast validation** | Files checked before processing begins |
| **Full audit trail** | Every step writes to dedicated `.log` files |
| **Separation of concerns** | One script = one responsibility |
| **Reproducibility** | Fixed `random_state=42` throughout |
| **Cross-platform paths** | `pathlib.Path` used everywhere — no hardcoded separators |
| **Modular imports** | All scripts resolve PROJECT_ROOT dynamically via `__file__` |

---

## Configuration Architecture

`config/settings.py` is the **single source of truth** for all project configuration:

```python
# Paths
PROJECT_ROOT         # Auto-resolved via __file__
DATA_DIR             # data/
RAW_DATA_DIR         # data/raw/
PROCESSED_DATA_DIR   # data/processed/
REPORTS_DIR          # reports/
VISUALIZATIONS_DIR   # visualizations/
LOGS_DIR             # logs/

# File Names
RAW_DATA_FILENAME    = "Customer.csv"
CLEAN_DATA_FILENAME  = "Customer_Clean.csv"
ANALYTICS_DATA_FILENAME = "Customer_Analytics.csv"

# ML
RANDOM_SEED = 42

# MySQL
MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DATABASE
```

---

## Logging Architecture

Each pipeline module writes to a **dedicated log file** in `logs/`:

| Script | Log File | Content |
|--------|----------|---------|
| All modules | `app.log` | Unified application log |
| `01_data_ingestion.py` | `data_ingestion.log` | Ingestion steps |
| `06_kpi_engine.py` | `kpi_engine.log` | KPI computation |
| `07_monthly_kpis.py` | `monthly_kpi.log` | Monthly KPI steps |
| `08_churn_prediction.py` | `model.log` | ML training & evaluation |
| `09_load_to_mysql.py` | `mysql_loader.log` | DB load verification |

Log format: `%(asctime)s - %(name)s - %(levelname)s - %(message)s`

---

## Feature Engineering Architecture

The feature engineering module (`04_feature_engineering.py`) creates 15 new features from 21 raw features:

```mermaid
graph TD
    RAW["21 Raw Features"] --> DERIVED["Derived Features"]

    DERIVED --> F1["Churn_Flag\nBinary target: 0/1"]
    DERIVED --> F2["Service_Count\nTotal services subscribed"]
    DERIVED --> F3["Estimated_CLV\nMonthlyCharges × tenure"]
    DERIVED --> F4["Engagement_Score\nService adoption rate"]
    DERIVED --> F5["Loyalty_Score\nComposite: tenure + contract + payment"]
    DERIVED --> F6["Churn_Risk_Score\nInverse loyalty proxy"]
    DERIVED --> F7["Churn_Risk_Level\nHigh / Medium / Low"]
    DERIVED --> F8["Retention_Priority\nHIGH / MEDIUM / LOW"]
    DERIVED --> F9["Tenure_Group\nNew / Growing / Loyal / Premium"]
    DERIVED --> F10["Revenue_Segment\nHigh / Medium / Low revenue"]
    DERIVED --> F11["Customer_Value\nHigh / Medium / Low value"]
    DERIVED --> F12["Contract_Length\nNumeric contract duration"]
    DERIVED --> F13["Has_PhoneService\nBoolean flag"]
    DERIVED --> F14["Has_MultipleLines\nBoolean flag"]
    DERIVED --> F15["Monthly_Charge_Category\nLow / Medium / High / Premium"]
```

---

## Security Considerations

> ⚠️ **For production deployment**, the following items require attention:

1. **Database credentials** in `config/settings.py` are stored in plaintext — use environment variables or a secrets manager (e.g., AWS Secrets Manager, HashiCorp Vault)
2. **MySQL password** should be rotated and not committed to version control
3. The `.gitignore` excludes `config/settings.py` from Git tracking in production setups

---

*Document maintained by: Tech Mahindra – Data Science & Engineering*
