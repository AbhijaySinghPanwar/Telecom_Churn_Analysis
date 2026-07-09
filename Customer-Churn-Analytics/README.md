# 🔄 TechM-Customer-Churn-Analytics

<div align="center">

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.x-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8.0-4479A1?style=for-the-badge&logo=mysql&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![pandas](https://img.shields.io/badge/pandas-2.0%2B-150458?style=for-the-badge&logo=pandas&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-22C55E?style=for-the-badge)

**An end-to-end, enterprise-grade Customer Churn Analytics platform built during a Tech Mahindra internship.**  
*From raw telecom data → ETL → EDA → ML Prediction → MySQL → Power BI Dashboard*

[📊 View Reports](#-reports--outputs) · [🤖 ML Models](#-model-comparison) · [🗄️ Database](#-database-integration) · [📈 Power BI](#-power-bi-dashboard) · [🚀 Quick Start](#-installation--setup)

</div>

---

## 📋 Table of Contents

- [Project Overview](#-project-overview)
- [Business Problem](#-business-problem)
- [Objectives](#-objectives)
- [System Architecture](#-system-architecture)
- [Tech Stack](#-tech-stack)
- [Folder Structure](#-folder-structure)
- [Pipeline Phases](#-pipeline-phases)
- [Installation & Setup](#-installation--setup)
- [Execution Guide](#-execution-guide)
- [Model Comparison](#-model-comparison)
- [Power BI Dashboard](#-power-bi-dashboard)
- [Key Results & KPIs](#-key-results--kpis)
- [Business Recommendations](#-business-recommendations)
- [Future Scope](#-future-scope)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🎯 Project Overview

**TechM-Customer-Churn-Analytics** is a production-ready, end-to-end data analytics and machine learning platform developed for a telecom operator (ABC Telecom). The system ingests raw customer subscription data, applies a multi-phase ETL and feature engineering pipeline, trains and evaluates three machine learning classifiers for churn prediction, computes business KPIs, stores results in MySQL, and visualizes insights via an interactive Power BI dashboard.

> **Platform:** Tech Mahindra – Data Science & Engineering  
> **Dataset:** 7,043 telecom customers × 21 raw features → 36 engineered features  
> **Best Model:** Logistic Regression (ROC-AUC: 0.8443)  
> **Churn Rate Detected:** 26.54% (1,869 customers at risk)

---

## 💼 Business Problem

Customer churn is one of the most critical challenges in the telecom industry. Acquiring a new customer costs **5–7× more** than retaining an existing one. ABC Telecom faces:

| Challenge | Impact |
|-----------|--------|
| **26.54% churn rate** | Well above the 15–20% industry benchmark |
| **1,869 churned customers** | Direct revenue loss from the active base |
| **$16.07M total revenue at risk** | Including high-value customer exposure |
| **1,856 High-Risk customers** | Require immediate proactive intervention |
| **No predictive intelligence** | Reactive rather than proactive retention |

Without a data-driven churn detection system, the business relies on reactive customer service, leading to preventable revenue loss and inflated customer acquisition costs.

---

## 🎯 Objectives

1. **Establish enterprise data architecture** – scalable ETL pipeline with logging and validation at each phase
2. **Ingest and validate** raw telecom customer data with automated quality checks
3. **Clean and preprocess** data with documented transformations and audit trail
4. **Engineer business-relevant features** – CLV, loyalty score, churn risk score, engagement score
5. **Perform comprehensive EDA** – 32 visualizations across demographics, revenue, services, and churn segments
6. **Compute business KPIs** – customer, revenue, churn, and monthly KPI dashboards
7. **Build predictive ML models** – compare Logistic Regression, Random Forest, and Gradient Boosting
8. **Load results to MySQL** – 6-table production database for dashboard consumption
9. **Build Power BI Dashboard** – executive-ready interactive reporting

---

## 🏗️ System Architecture

```mermaid
graph TB
    subgraph INPUT["📥 Data Sources"]
        A[("Customer.csv<br/>7,043 records<br/>21 features")]
        B[("XML Billing Files<br/>XSLT Parsed")]
    end

    subgraph ETL["⚙️ ETL Pipeline — src/"]
        C["01 Data Ingestion<br/>Schema validation + logging"]
        D["02 Data Quality<br/>Null checks + profiling"]
        E["03 Data Cleaning<br/>Imputation + standardization"]
        F["04 Feature Engineering<br/>CLV · Loyalty · Risk Scores"]
        G["05 EDA<br/>32 visualizations"]
        H["06 KPI Engine<br/>Business metrics"]
        I["07 Monthly KPIs<br/>Trend analysis"]
        J["08 Churn Prediction<br/>LR · RF · GB models"]
        K["09 MySQL Loader<br/>6 tables"]
    end

    subgraph STORAGE["🗄️ Storage"]
        L[("data/processed/<br/>Customer_Analytics.csv<br/>Customer_Predictions.csv")]
        M[("MySQL: telco_churn<br/>6 production tables")]
        N[("models/<br/>3 pkl files")]
    end

    subgraph OUTPUT["📊 Outputs"]
        O["Power BI Dashboard<br/>tech m.pbix"]
        P["45 Visualizations<br/>visualizations/"]
        Q["12 Markdown Reports<br/>reports/"]
    end

    A --> C
    B --> C
    C --> D --> E --> F --> G
    F --> H --> I
    F --> J
    J --> N
    G --> P
    H --> |"dashboard CSVs"| L
    J --> |"predictions"| L
    L --> K --> M
    M --> O
    Q --> O
```

---

## 🛠️ Tech Stack

| Category | Technology | Version | Purpose |
|----------|-----------|---------|---------|
| **Language** | Python | 3.9+ | Core pipeline |
| **Data Manipulation** | pandas | ≥ 2.0.0 | ETL, feature engineering |
| **Numerical Computing** | NumPy | ≥ 1.24.0 | Array operations, statistics |
| **Machine Learning** | scikit-learn | Latest | LR, RF, GB classifiers |
| **Visualization** | Matplotlib | Latest | 45 publication-quality charts |
| **Database ORM** | SQLAlchemy | Latest | MySQL integration |
| **DB Driver** | PyMySQL | Latest | Python → MySQL connector |
| **Database** | MySQL | 8.0 | Production data store |
| **BI Dashboard** | Power BI Desktop | Latest | Executive dashboards |
| **Model Storage** | Pickle | Built-in | ML model serialization |
| **Logging** | Python logging | Built-in | Full audit trail |
| **Path Handling** | pathlib | Built-in | Cross-platform paths |
| **XSLT Parsing** | Custom XSLT | — | XML billing data transform |

---

## 📁 Folder Structure

```
TechM-Customer-Churn-Analytics/
│
├── 📂 src/                          # Core pipeline scripts
│   ├── 01_data_ingestion.py         # Phase 1: Raw data ingestion & validation
│   ├── 02_data_quality.py           # Phase 1: Data profiling & quality checks
│   ├── 03_data_cleaning.py          # Phase 2: Cleaning & preprocessing
│   ├── 04_feature_engineering.py    # Phase 2: Feature creation & enrichment
│   ├── 05_eda.py                    # Phase 3: Exploratory Data Analysis (32 charts)
│   ├── 06_kpi_engine.py             # Phase 3: Business KPI computation
│   ├── 07_monthly_kpis.py           # Phase 3: Monthly trend KPIs
│   ├── 08_churn_prediction.py       # Phase 4: ML training, evaluation & prediction
│   ├── 09_load_to_mysql.py          # Phase 5: ETL to MySQL (6 tables)
│   └── utils/
│       ├── helpers.py               # Shared I/O, path, and print utilities
│       ├── logger.py                # Centralized logging factory
│       └── constants.py             # Project-wide constants
│
├── 📂 data/
│   ├── raw/
│   │   └── Customer.csv             # Source: 7,043 telecom customer records
│   ├── processed/
│   │   ├── Customer_Clean.csv       # Post-cleaning dataset
│   │   ├── Customer_Analytics.csv   # Feature-engineered dataset (36 cols)
│   │   └── Customer_Predictions.csv # With Predicted_Churn column
│   └── external/                    # Placeholder for external data sources
│
├── 📂 models/                       # Serialized ML models
│   ├── logistic_regression.pkl      # Best model (ROC-AUC: 0.8443)
│   ├── random_forest.pkl            # Ensemble model (ROC-AUC: 0.8231)
│   └── gradient_boosting.pkl        # Boosting model (ROC-AUC: 0.8434)
│
├── 📂 dashboard/                    # KPI CSV exports for Power BI
│   ├── customer_kpis.csv
│   ├── revenue_kpis.csv
│   ├── churn_kpis.csv
│   └── monthly_kpis.csv
│
├── 📂 reports/                      # Auto-generated Markdown reports
│   ├── data_dictionary.md
│   ├── data_quality_report.md
│   ├── data_profile_report.md
│   ├── data_cleaning_report.md
│   ├── feature_engineering_report.md
│   ├── eda_report.md
│   ├── kpi_report.md
│   ├── monthly_kpi_report.md
│   ├── monthly_kpi_methodology.md
│   ├── model_report.md
│   └── business_insights_report.md
│
├── 📂 visualizations/               # 45 PNG charts
│   ├── churn_by_contract.png
│   ├── churn_by_tenure_group.png
│   ├── feature_importance.png
│   ├── confusion_matrix.png
│   ├── monthly_churn_rate_trend.png
│   └── ... (40 more charts)
│
├── 📂 docs/                         # Technical documentation
│   ├── Architecture.md
│   ├── ML_Model.md
│   ├── PowerBI.md
│   ├── Database.md
│   └── Business_Insights.md
│
├── 📂 config/
│   └── settings.py                  # Centralized configuration & DB credentials
│
├── 📂 logs/                         # Pipeline execution logs
│   ├── app.log
│   ├── data_ingestion.log
│   ├── kpi_engine.log
│   ├── model.log
│   ├── monthly_kpi.log
│   └── mysql_loader.log
│
├── 📂 XML_FILES/                    # Raw XML billing data (.dat)
├── 📄 highbill_xml-parser.xslt      # XSLT transformation stylesheet
├── 📄 tech m.pbix                   # Power BI dashboard file
├── 📄 requirements.txt              # Python dependencies
├── 📄 .gitignore
├── 📄 LICENSE
├── 📄 CONTRIBUTING.md
└── 📄 README.md
```

---

## 🔄 Pipeline Phases

The project follows a structured **5-phase pipeline**:

```mermaid
flowchart LR
    P1["Phase 1\n📥 Data Ingestion\n& Quality"] --> P2["Phase 2\n🔧 Cleaning &\nFeature Engineering"]
    P2 --> P3["Phase 3\n📊 EDA &\nKPI Engine"]
    P3 --> P4["Phase 4\n🤖 ML Churn\nPrediction"]
    P4 --> P5["Phase 5\n🗄️ MySQL\nLoading"]

    style P1 fill:#1e3a5f,color:#fff
    style P2 fill:#1e5f3a,color:#fff
    style P3 fill:#5f3a1e,color:#fff
    style P4 fill:#5f1e3a,color:#fff
    style P5 fill:#3a1e5f,color:#fff
```

| Phase | Scripts | Output | Description |
|-------|---------|--------|-------------|
| **Phase 1 – Ingestion & Quality** | `01`, `02` | Logs, quality report | Load CSV, validate schema, profile data |
| **Phase 2 – Cleaning & Engineering** | `03`, `04` | `Customer_Analytics.csv` | Impute nulls, encode, engineer 15 new features |
| **Phase 3 – EDA & KPIs** | `05`, `06`, `07` | 32 charts, 4 KPI CSVs | Visualizations, business KPIs, monthly trends |
| **Phase 4 – ML Prediction** | `08` | 3 `.pkl` models, predictions | Train LR/RF/GB, evaluate, predict all customers |
| **Phase 5 – Database** | `09` | 6 MySQL tables | Load all processed data into `telco_churn` DB |

---

## 🚀 Installation & Setup

### Prerequisites

- Python 3.9+
- MySQL 8.0+ (running locally or remote)
- Power BI Desktop (optional, for dashboard)
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/AbhijaySinghPanwar/Telecom_Churn_Analysis.git
cd Telecom_Churn_Analysis/Customer-Churn-Analytics
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

> **Full dependency list** (install manually if needed):
> ```
> pandas>=2.0.0
> numpy>=1.24.0
> scikit-learn
> matplotlib
> sqlalchemy
> pymysql
> ```

### 4. Configure MySQL

Edit `config/settings.py` with your MySQL credentials:

```python
MYSQL_HOST     = "localhost"
MYSQL_PORT     = 3306
MYSQL_USER     = "root"
MYSQL_PASSWORD = "your_password"
MYSQL_DATABASE = "telco_churn"
```

Create the database in MySQL:

```sql
CREATE DATABASE telco_churn;
```

### 5. Place Raw Data

Ensure `data/raw/Customer.csv` exists (7,043-row telecom dataset).

---

## ▶️ Execution Guide

Run each phase **sequentially** from the project root:

```bash
# Phase 1 – Data Ingestion & Quality
python src/01_data_ingestion.py
python src/02_data_quality.py

# Phase 2 – Cleaning & Feature Engineering
python src/03_data_cleaning.py
python src/04_feature_engineering.py

# Phase 3 – EDA & KPI Engine
python src/05_eda.py
python src/06_kpi_engine.py
python src/07_monthly_kpis.py

# Phase 4 – ML Churn Prediction
python src/08_churn_prediction.py

# Phase 5 – MySQL Loader
python src/09_load_to_mysql.py
```

> 💡 **Logs** for every step are written to `logs/`. Check `logs/app.log` for a unified view.

---

## 🤖 Model Comparison

Three classifiers were trained on an **80/20 stratified split** (random_state=42) and evaluated on the held-out test set:

| Model | Accuracy | Precision | Recall | F1 Score | ROC-AUC | Role |
|-------|----------|-----------|--------|----------|---------|------|
| **Logistic Regression** ⭐ | 0.7452 | 0.8091 | 0.7452 | 0.7591 | **0.8443** | Baseline |
| **Random Forest** | 0.7679 | 0.7785 | 0.7679 | 0.7722 | 0.8231 | Ensemble |
| **Gradient Boosting** | 0.8062 | 0.7961 | 0.8062 | 0.7974 | 0.8434 | Boosting |

> **Winner: Logistic Regression** (ROC-AUC = 0.8443)  
> ROC-AUC is the primary selection metric for imbalanced churn datasets — it evaluates discrimination across all classification thresholds, not just at a fixed cut-off.

### Top 10 Predictive Features (Random Forest)

| Rank | Feature | Importance |
|------|---------|-----------|
| 1 | MonthlyCharges | 0.1142 |
| 2 | Loyalty_Score | 0.1018 |
| 3 | TotalCharges | 0.1004 |
| 4 | Estimated_CLV | 0.0963 |
| 5 | tenure | 0.0747 |
| 6 | Contract | 0.0690 |
| 7 | Contract_Length | 0.0546 |
| 8 | OnlineSecurity | 0.0412 |
| 9 | PaymentMethod | 0.0361 |
| 10 | InternetService | 0.0286 |

---

## 📈 Power BI Dashboard

The Power BI dashboard (`tech m.pbix`) connects directly to the **`telco_churn` MySQL database** and visualizes:

- **Executive KPI Cards** – Churn rate, total customers, revenue, ARPU
- **Churn by Segment** – Contract type, internet service, payment method, tenure group
- **Monthly Trends** – Active customers, churn rate, revenue, ARPU trends over time
- **Customer Risk Map** – High/Medium/Low risk distribution
- **Revenue Analysis** – Revenue by segment, CLV distribution
- **ML Prediction Results** – Predicted vs. actual churn comparison

**Data Sources (MySQL tables):**

| Table | Rows | Description |
|-------|------|-------------|
| `customer_analytics` | 7,043 | Full feature-engineered dataset |
| `customer_predictions` | 7,043 | Analytics + ML churn predictions |
| `monthly_kpis` | — | Monthly trend KPIs |
| `customer_kpis` | — | Aggregated customer metrics |
| `revenue_kpis` | — | Revenue breakdown KPIs |
| `churn_kpis` | — | Churn analysis KPIs |

---

## 📊 Key Results & KPIs

### Customer KPIs

| KPI | Value |
|-----|-------|
| Total Customers | **7,043** |
| Active Customers | **5,174** |
| Churned Customers | **1,869** |
| Churn Rate | **26.54%** |
| Retention Rate | **73.46%** |
| High Risk Customers | **1,856 (26.4%)** |
| Premium Customers | **1,102 (15.6%)** |
| Average Tenure | **32.37 months** |

### Revenue KPIs

| KPI | Value |
|-----|-------|
| Total Revenue | **$16,071,540.92** |
| ARPU | **$64.76/month** |
| Avg Estimated CLV | **$2,279.58** |
| Fiber Optic Revenue Share | **61.75%** |

### Churn Highlights

| Segment | Churn Rate |
|---------|-----------|
| Month-to-month contracts | **42.71%** |
| Electronic check payers | **45.29%** |
| Fiber optic customers | **41.89%** |
| New customers (0–12 months) | **47.44%** |
| Two-year contract customers | **2.83%** |

---

## 💡 Business Recommendations

### 🚨 Immediate Actions (0–30 Days)

1. **Contract Upgrade Campaign** – Target 3,875 month-to-month customers with annual contract incentives (expected ~20% churn reduction)
2. **High Risk Outreach** – Deploy personalized retention to 1,856 High Risk customers before loss
3. **New Customer Onboarding** – Implement 6 and 12-month loyalty milestones to reduce 47.44% early churn
4. **Fiber Optic Audit** – Conduct NPS and service quality review for fiber subscribers

### 📅 Medium-Term (30–90 Days)

5. **Auto-Pay Migration** – Incentivise electronic check payers to switch (proven 15–20% churn reduction)
6. **Premium VIP Programme** – Protect 1,102 premium accounts with dedicated account management
7. **Service Bundling** – Upsell OnlineSecurity + TechSupport to customers with <3 services
8. **Power BI Executive Dashboards** – Monthly KPI reviews for C-Suite and VP Retention

### 🔭 Strategic (90+ Days)

9. **Real-time Churn Scoring** – Score every customer weekly; trigger automated CRM workflows
10. **CLV-weighted Retention** – Prioritize retention spend proportional to predicted lifetime value
11. **A/B Testing Framework** – Measure ROI of retention campaigns on HIGH priority segments

---

## 🔭 Future Scope

| Enhancement | Description |
|-------------|-------------|
| **XGBoost / LightGBM** | Advanced boosting algorithms with hyperparameter tuning |
| **SHAP Explainability** | Model-agnostic feature attribution for each customer |
| **Hyperparameter Tuning** | GridSearchCV / Optuna for optimal model configuration |
| **Real-time API** | FastAPI endpoint to score new customers on demand |
| **Automated Retraining** | Airflow/Prefect pipeline for monthly model refresh |
| **NLP on Churn Reasons** | Sentiment analysis on support tickets for churn signals |
| **Network Graph Analysis** | Community detection for peer-influence churn propagation |
| **Docker Containerization** | Containerized pipeline for cloud-agnostic deployment |
| **Cloud Deployment** | AWS/GCP/Azure deployment with CI/CD integration |

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!  
Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## 📜 License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

---

## 👨‍💻 Author

**Abhijay Singh Panwar**  
Data Science & Analytics Intern — Tech Mahindra  
[![GitHub](https://img.shields.io/badge/GitHub-AbhijaySinghPanwar-181717?style=flat&logo=github)](https://github.com/AbhijaySinghPanwar/Telecom_Churn_Analysis)

---

<div align="center">

*Built with ❤️ during a Tech Mahindra internship · End-to-end Data Science · From raw CSV to Power BI*

</div>
