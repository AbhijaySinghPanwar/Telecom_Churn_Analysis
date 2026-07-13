<div align="center">

# 📡 Telecom Churn Analysis

<img src="https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/scikit--learn-ML%20Pipeline-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white"/>
<img src="https://img.shields.io/badge/MySQL-8.0-4479A1?style=for-the-badge&logo=mysql&logoColor=white"/>
<img src="https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?style=for-the-badge&logo=powerbi&logoColor=black"/>
<img src="https://img.shields.io/badge/XSLT-XML%20Parsing-ED1C24?style=for-the-badge&logo=w3c&logoColor=white"/>
<img src="https://img.shields.io/badge/License-MIT-22C55E?style=for-the-badge"/>

**An enterprise-grade, end-to-end Telecom Customer Churn Analytics platform — built during a Tech Mahindra internship.**

*Raw XML Billing Data → ETL Pipeline → EDA → ML Prediction → MySQL → Power BI Dashboard*

[📊 Analytics & ML](#-customer-churn-analytics) · [🧾 XML Billing Parser](#-xml-billing-data--xslt-parser) · [📈 Power BI](#-power-bi-dashboard) · [🚀 Quick Start](#-quick-start) · [📋 Results](#-key-results)

</div>

---

## 🗂️ Repository Structure

This repository contains **two integrated components** of a full telecom analytics solution:

```
Telecom_Churn_Analysis/
│
├── 📂 Customer-Churn-Analytics/     # ⭐ Core analytics & ML platform
│   ├── src/                         # 9-phase ETL + ML pipeline scripts
│   ├── data/                        # Raw, cleaned & feature-engineered datasets
│   ├── models/                      # Serialized ML models (.pkl)
│   ├── dashboard/                   # KPI CSVs for Power BI
│   ├── visualizations/              # 45 generated charts
│   ├── reports/                     # 11 auto-generated Markdown reports
│   ├── docs/                        # Technical documentation
│   └── README.md                    # Detailed project documentation
│
├── 📂 XML_FILES/                    # Raw XML billing data (.dat files)
├── 📂 data_source_files/            # Additional source data files
├── 📄 highbill_xml-parser.xslt      # XSLT stylesheet for XML billing transform
├── 📄 tech m.pbix                   # Power BI Dashboard file
└── 📄 README.md                     # This file
```

---

## 🔍 Customer Churn Analytics

> **Full documentation:** [`Customer-Churn-Analytics/README.md`](./Customer-Churn-Analytics/README.md)

A production-ready machine learning platform that ingests 7,043 telecom customer records, processes them through a 9-stage pipeline, and delivers predictive churn intelligence.

### Pipeline at a Glance

```
📥 Ingest  →  🔍 Quality  →  🧹 Clean  →  🔧 Engineer  →  📊 EDA
                                                              ↓
📈 Power BI  ←  🗄️ MySQL  ←  🤖 ML Models  ←  📉 KPIs  ←  📊 EDA
```

| Phase | Scripts | Key Output |
|-------|---------|------------|
| **1 — Ingestion & Quality** | `01`, `02` | Schema validation, quality report |
| **2 — Cleaning & Engineering** | `03`, `04` | 36-feature `Customer_Analytics.csv` |
| **3 — EDA & KPIs** | `05`, `06`, `07` | 45 charts, 4 KPI CSVs |
| **4 — ML Prediction** | `08` | 3 trained models, predictions for all 7,043 customers |
| **5 — Database Load** | `09` | 6-table MySQL `telco_churn` database |

### 🤖 Model Performance

| Model | Accuracy | ROC-AUC | Notes |
|-------|----------|---------|-------|
| **Logistic Regression** ⭐ | 74.52% | **0.8443** | Best model by AUC |
| Gradient Boosting | 80.62% | 0.8434 | Highest accuracy |
| Random Forest | 76.79% | 0.8231 | Ensemble baseline |

---

## 🧾 XML Billing Data & XSLT Parser

Raw high-bill customer XML data (`.dat` format) from the telecom operator is transformed using a custom **XSLT stylesheet** (`highbill_xml-parser.xslt`).

| File | Description |
|------|-------------|
| `XML_FILES/*.dat` | 4 raw XML billing data files (~3.7 MB total) |
| `highbill_xml-parser.xslt` | XSLT 1.0 transform for XML → structured output |

The XSLT parser extracts high-bill customer records, normalising billing fields for downstream integration into the analytics pipeline.

---

## 📈 Power BI Dashboard

The `tech m.pbix` Power BI dashboard connects directly to the **`telco_churn` MySQL database** and provides:

- 🟥 **Executive KPI Cards** — Churn rate, ARPU, total revenue, active customers
- 📊 **Churn Segmentation** — By contract type, tenure group, payment method, internet service
- 📉 **Monthly Trends** — Revenue, churn rate, ARPU, and customer count over time
- 🎯 **Customer Risk Map** — High / Medium / Low risk distribution (1,856 flagged high-risk)
- 🤖 **ML Predictions View** — Predicted vs. actual churn across all customer segments

---

## 📋 Key Results

<div align="center">

| 📌 KPI | 📊 Value |
|--------|---------|
| Total Customers Analysed | **7,043** |
| Churn Rate Detected | **26.54%** (1,869 customers) |
| Revenue at Risk | **$16,071,540** |
| High-Risk Customers | **1,856 (26.4%)** |
| Best ML Model | **Logistic Regression (ROC-AUC: 0.8443)** |
| Visualizations Generated | **45 charts** |
| Auto-Generated Reports | **11 Markdown reports** |
| MySQL Tables Loaded | **6 tables** |

</div>

### 🚨 Top Churn Risk Segments

| Segment | Churn Rate |
|---------|-----------|
| Month-to-month contract customers | **42.71%** |
| Electronic check payment users | **45.29%** |
| Fiber optic internet subscribers | **41.89%** |
| New customers (0–12 months tenure) | **47.44%** |

---

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- MySQL 8.0+
- Power BI Desktop *(optional)*

### Setup

```bash
# 1. Clone the repository
git clone https://github.com/AbhijaySinghPanwar/Telecom_Churn_Analysis.git
cd Telecom_Churn_Analysis

# 2. Navigate to the analytics module
cd Customer-Churn-Analytics

# 3. Create & activate virtual environment
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux

# 4. Install dependencies
pip install -r requirements.txt

# 5. Configure MySQL credentials in config/settings.py
# Then create the DB:
#   CREATE DATABASE telco_churn;

# 6. Run the full pipeline (sequentially)
python src/01_data_ingestion.py
python src/02_data_quality.py
python src/03_data_cleaning.py
python src/04_feature_engineering.py
python src/05_eda.py
python src/06_kpi_engine.py
python src/07_monthly_kpis.py
python src/08_churn_prediction.py
python src/09_load_to_mysql.py
```

> 💡 All logs are written to `Customer-Churn-Analytics/logs/`. See `logs/app.log` for a unified pipeline view.

---

## 🛠️ Tech Stack

| Category | Technology |
|----------|-----------|
| **Language** | Python 3.9+ |
| **Data Processing** | pandas ≥ 2.0, NumPy ≥ 1.24 |
| **Machine Learning** | scikit-learn (LR, RF, Gradient Boosting) |
| **Visualization** | Matplotlib |
| **Database** | MySQL 8.0 + SQLAlchemy + PyMySQL |
| **BI Dashboard** | Power BI Desktop |
| **XML Transform** | XSLT 1.0 |
| **Logging** | Python `logging` module |

---

## 📁 Data Files

| Path | Description | Size |
|------|-------------|------|
| `Customer-Churn-Analytics/data/raw/Customer.csv` | 7,043-row telecom dataset (21 features) | — |
| `XML_FILES/*.dat` | Raw XML billing records | ~3.7 MB |
| `Customer-Churn-Analytics/data/processed/` | Cleaned & feature-engineered CSVs | — |

---

## 🤝 Contributing

Contributions are welcome! Please read [`Customer-Churn-Analytics/CONTRIBUTING.md`](./Customer-Churn-Analytics/CONTRIBUTING.md) before opening a pull request.

---

## 📜 License

This project is licensed under the **MIT License** — see [`Customer-Churn-Analytics/LICENSE`](./Customer-Churn-Analytics/LICENSE) for details.

---

## 👨‍💻 Author

**Abhijay Singh Panwar**  
Data Science & Analytics Intern — Tech Mahindra

[![GitHub](https://img.shields.io/badge/GitHub-AbhijaySinghPanwar-181717?style=flat&logo=github)](https://github.com/AbhijaySinghPanwar)

---

<div align="center">

*Built with ❤️ during a Tech Mahindra internship · End-to-end Telecom Data Science · From XML & CSV to Power BI*

</div>
