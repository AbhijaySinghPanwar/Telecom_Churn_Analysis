# Customer Churn Analytics and Prediction Platform

## Project Overview
This project aims to analyze customer churn using historical telecom customer data. By understanding the key drivers of churn, ABC Telecom can proactively retain customers and optimize its services.

## Business Problem
Customer churn is a significant challenge in the telecom industry. High churn rates lead to revenue loss and increased customer acquisition costs. Identifying at-risk customers early allows for targeted interventions to improve retention.

## Objectives
- Establish a robust enterprise data architecture for analytics.
- Ingest and validate historical customer data.
- (Future) Perform Exploratory Data Analysis (EDA) and feature engineering.
- (Future) Develop predictive machine learning models to identify churn risks.
- (Future) Build interactive dashboards for stakeholders.

## Folder Structure
```text
Customer-Churn-Analytics/
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── external/
│
├── src/
│   ├── __init__.py
│   └── 01_data_ingestion.py
│
├── reports/
├── visualizations/
├── notebooks/
├── logs/
├── config/
├── tests/
├── requirements.txt
├── README.md
└── .gitignore
```

## Technology Stack
- **Language:** Python 3.9+
- **Data Manipulation:** pandas, numpy
- **Logging:** Python built-in `logging`

## Installation Instructions
1. Clone the repository:
   ```bash
   git clone <repository_url>
   cd Customer-Churn-Analytics
   ```
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## How to Run the Project
1. Place the `Customer.csv` dataset inside the `data/raw/` directory.
2. Run the data ingestion script:
   ```bash
   python src/01_data_ingestion.py
   ```
3. Check the `logs/` directory for execution logs.

## Future Phases
- Phase 2 - Step 2: Data Cleaning & Preprocessing
- Phase 3: Exploratory Data Analysis (EDA) & Feature Engineering
- Phase 4: Machine Learning Modeling
- Phase 5: Dashboard Creation & Reporting
