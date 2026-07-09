# 📈 Power BI Dashboard Documentation

**File:** `tech m.pbix`  
**Platform:** Microsoft Power BI Desktop  
**Author:** Tech Mahindra – Data Science & Engineering

---

## Overview

The Power BI dashboard provides an **executive-ready, interactive** visualization layer for the Customer Churn Analytics platform. It connects directly to the `telco_churn` MySQL database (populated by Phase 5) and presents the full analytics output — churn rates, revenue KPIs, customer segments, ML predictions, and monthly trends — through an interactive reporting interface.

---

## Dashboard Architecture

```mermaid
flowchart LR
    subgraph MYSQL["🗄️ MySQL: telco_churn"]
        T1["customer_analytics\n7,043 rows"]
        T2["customer_predictions\n7,043 rows + ML flag"]
        T3["monthly_kpis"]
        T4["customer_kpis"]
        T5["revenue_kpis"]
        T6["churn_kpis"]
    end

    subgraph POWERBI["📊 Power BI Dashboard"]
        PQ["Power Query\nData Transformation\n& Relationships"]
        DM["Data Model\nStar Schema\nRelationships defined"]

        subgraph PAGES["Dashboard Pages"]
            P1["📋 Executive Summary\nKPI Cards + Headline Metrics"]
            P2["👥 Customer Analysis\nSegmentation + Demographics"]
            P3["💰 Revenue Analysis\nRevenue by Segment + CLV"]
            P4["🔄 Churn Analysis\nChurn by All Dimensions"]
            P5["📅 Monthly Trends\nTime-series KPI Charts"]
            P6["🤖 ML Predictions\nPredicted vs Actual Churn"]
        end
    end

    T1 & T2 & T3 & T4 & T5 & T6 --> PQ
    PQ --> DM
    DM --> PAGES
```

---

## Data Source Configuration

### MySQL Connection Setup

To connect Power BI to your local MySQL instance:

1. Open `tech m.pbix` in Power BI Desktop
2. Go to **Home → Transform Data → Data Source Settings**
3. Update the connection:
   - **Server:** `localhost`
   - **Port:** `3306`
   - **Database:** `telco_churn`
   - **Authentication:** Database (username/password)
4. Click **Refresh** to load updated data

### Required MySQL Tables

| Table Name | Source | Rows | Primary Use |
|------------|--------|------|-------------|
| `customer_analytics` | `Customer_Analytics.csv` | 7,043 | Demographics, features, segmentation |
| `customer_predictions` | `Customer_Predictions.csv` | 7,043 | ML churn flag, risk scoring |
| `monthly_kpis` | `monthly_kpis.csv` | Dynamic | Monthly trend charts |
| `customer_kpis` | `customer_kpis.csv` | 1 row | Executive KPI cards |
| `revenue_kpis` | `revenue_kpis.csv` | Dynamic | Revenue analysis |
| `churn_kpis` | `churn_kpis.csv` | Dynamic | Churn analysis by segment |

---

## Dashboard Sections

### Page 1: Executive Summary

**Purpose:** Single-glance overview for C-Suite stakeholders

**KPI Cards:**
- Total Customers: **7,043**
- Churn Rate: **26.54%**
- Retention Rate: **73.46%**
- Total Revenue: **$16,071,540.92**
- ARPU: **$64.76/month**
- High Risk Customers: **1,856**

**Visuals:**
- Donut chart: Churn vs. Retained split
- Bar chart: Revenue by contract type
- Card row: Key business KPIs

---

### Page 2: Customer Analysis

**Purpose:** Deep-dive into customer demographics and segmentation

**Visuals:**
- Stacked bar: Customer distribution by tenure group
- Pie chart: Contract type mix
- Bar chart: Service count distribution
- Table: Customer value segment breakdown
- Scatter plot: CLV vs. Tenure (colored by churn flag)

---

### Page 3: Revenue Analysis

**Purpose:** Revenue breakdown and customer value insights

**Visuals:**
- Clustered bar: Revenue by contract type
- Treemap: Revenue by customer value segment
- Line chart: Monthly revenue trend
- Distribution chart: Monthly charges histogram
- KPI card: Average CLV by segment

---

### Page 4: Churn Analysis

**Purpose:** Identify churn drivers by customer dimension

**Visuals:**
- Bar chart: Churn rate by contract type
- Bar chart: Churn rate by internet service
- Bar chart: Churn rate by payment method
- Bar chart: Churn rate by tenure group
- Bar chart: Churn rate by revenue segment
- Risk matrix: Churn risk level distribution

---

### Page 5: Monthly Trends

**Purpose:** Time-series view of key operational KPIs

**Visuals:**
- Line chart: Monthly active customers trend
- Line chart: Monthly churn rate trend
- Line chart: Monthly revenue trend
- Line chart: Monthly ARPU trend
- Line chart: Monthly retention rate trend

---

### Page 6: ML Predictions

**Purpose:** Showcase ML model outputs to business stakeholders

**Visuals:**
- Card: Predicted churners count
- Card: Predicted churn rate %
- Bar chart: Predicted vs. Actual churn comparison
- Table: High-priority customer list (Predicted_Churn=1 + High_Risk)
- Gauge: Model accuracy visualization

---

## KPI Definitions

### Customer KPIs

| KPI | Formula | Source |
|-----|---------|--------|
| Total Customers | `COUNT(customerID)` | customer_analytics |
| Churn Rate | `SUM(Churn_Flag) / COUNT(*)` | customer_analytics |
| Retention Rate | `1 - Churn Rate` | customer_analytics |
| ARPU | `AVG(MonthlyCharges)` | customer_analytics |
| High Risk Count | `COUNT WHERE Churn_Risk_Level = 'High'` | customer_analytics |

### Revenue KPIs

| KPI | Formula | Source |
|-----|---------|--------|
| Total Revenue | `SUM(TotalCharges)` | revenue_kpis |
| Revenue by Contract | `GROUP BY Contract` | revenue_kpis |
| Revenue Share % | `SUM(Revenue) / TOTAL × 100` | revenue_kpis |

### Churn KPIs

| KPI | Formula | Source |
|-----|---------|--------|
| Churn by Gender | `GROUP BY Gender` | churn_kpis |
| Churn by Contract | `GROUP BY Contract` | churn_kpis |
| Churn by Internet | `GROUP BY InternetService` | churn_kpis |
| Churn by Payment | `GROUP BY PaymentMethod` | churn_kpis |

---

## Data Model (Relationships)

```mermaid
erDiagram
    customer_analytics ||--|| customer_predictions : "customerID"
    customer_analytics {
        string customerID PK
        string gender
        int SeniorCitizen
        string Partner
        string Dependents
        int tenure
        string PhoneService
        string Contract
        string PaymentMethod
        float MonthlyCharges
        float TotalCharges
        int Churn_Flag
        float Estimated_CLV
        float Loyalty_Score
        float Churn_Risk_Score
        string Churn_Risk_Level
        string Tenure_Group
        string Revenue_Segment
        string Customer_Value
    }
    customer_predictions {
        string customerID PK
        int Predicted_Churn
    }
```

---

## Dashboard Design Principles

| Principle | Implementation |
|-----------|---------------|
| **Single Source of Truth** | All visuals sourced from MySQL — no manual data |
| **Executive-first** | Summary page visible first; detail on drill-through |
| **Consistent color coding** | Churn = Red/Orange · Retained = Blue/Green |
| **Interactive filtering** | All pages respond to slicer selections |
| **Mobile-responsive** | Phone layout configured for mobile viewing |
| **Refresh-ready** | One-click refresh updates all visuals from MySQL |

---

## Refresh & Maintenance

To update the dashboard with new data:

1. Run the full pipeline (phases 1–5)
2. Open `tech m.pbix` in Power BI Desktop
3. Click **Home → Refresh**
4. All 6 MySQL tables are re-read and visuals update automatically

> 💡 **Scheduled Refresh:** For production use, publish to Power BI Service and configure a scheduled refresh via an on-premises data gateway connected to MySQL.

---

## Export Options

Power BI supports the following export formats:
- **PDF** – Full dashboard export for email reporting
- **PowerPoint** – Slide-per-page export for presentations  
- **Excel** – Data export for further analysis
- **PNG** – Individual visual export

---

*Dashboard designed by Tech Mahindra Data Science Engineering Team*
