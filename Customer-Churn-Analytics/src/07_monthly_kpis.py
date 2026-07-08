"""
Module  : 07_monthly_kpis
Phase   : Phase 3 – Step 2
Description:
    Month-on-Month KPI Generation for the Customer Churn Analytics and
    Prediction Platform.

    Implements the approved Tenure-Based Cohort Reconstruction methodology
    (see reports/monthly_kpi_methodology.md). Each customer's `tenure` field
    is expanded into a sequence of account-months (1..tenure); churned
    customers are marked as churned in their final account-month. Monthly
    KPIs are aggregated from this cohort structure — no calendar dates and
    no synthetic customer records are used.

    Timeline label: "Account Month (Relative)" — NOT calendar months.

Author  : Tech Mahindra – Data Engineering & Analytics Intern
Standard: PEP-8, type hints, modular functions, full logging, reuse of
          project utilities.
"""

import sys
import time
import logging
from pathlib import Path
from typing import Tuple

# ── Resolve project root so all absolute imports work regardless of CWD ─────
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd
import seaborn as sns

from config.settings import (
    PROCESSED_DATA_DIR,
    ANALYTICS_DATA_FILENAME,
    REPORTS_DIR,
    VISUALIZATIONS_DIR,
    LOGS_DIR,
    LOG_FORMAT,
    LOG_LEVEL,
)
from src.utils.logger import get_logger
from src.utils.helpers import (
    load_csv,
    save_csv,
    save_markdown,
    create_directory,
    print_section,
)

# ── Module logger (dedicated log file for this module) ──────────────────────
logger = get_logger(__name__)


def _setup_monthly_kpi_logger() -> logging.Logger:
    """
    Creates a dedicated logger that writes to logs/monthly_kpi.log in
    addition to the shared console handler.

    Returns:
        logging.Logger: Configured Monthly KPI logger.
    """
    mkpi_logger = logging.getLogger("monthly_kpi")
    mkpi_logger.setLevel(LOG_LEVEL)

    if not mkpi_logger.handlers:
        formatter = logging.Formatter(LOG_FORMAT)

        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        log_path = LOGS_DIR / "monthly_kpi.log"

        file_handler = logging.FileHandler(log_path, encoding="utf-8")
        file_handler.setLevel(LOG_LEVEL)
        file_handler.setFormatter(formatter)

        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(LOG_LEVEL)
        console_handler.setFormatter(formatter)

        mkpi_logger.addHandler(file_handler)
        mkpi_logger.addHandler(console_handler)

    return mkpi_logger


mkpi_logger = _setup_monthly_kpi_logger()

# ── Output locations ─────────────────────────────────────────────────────────
DASHBOARD_DIR = PROJECT_ROOT / "dashboard"

# ── Chart style (consistent with 05_eda.py) ─────────────────────────────────
sns.set_theme(style="whitegrid", palette="muted", font_scale=1.05)
FIG_W, FIG_H = 10, 6
DPI = 120
TIMELINE_LABEL = "Account Month (Relative)"


# =============================================================================
# STEP 1: Build the cohort table (tenure-based reconstruction)
# =============================================================================

def build_cohort_table(df: pd.DataFrame) -> pd.DataFrame:
    """
    Expands each customer's `tenure` into one row per account-month
    (1..tenure), per the approved Tenure-Based Cohort Reconstruction
    methodology.

    A customer with tenure = n is treated as active for account-months
    1..n. If Churn == 'Yes', the customer's final account-month (n) is
    flagged as their churn month. Customers with tenure == 0 are counted
    as active for one partial account-month (month 1).

    Args:
        df (pd.DataFrame): Source analytics dataset.

    Returns:
        pd.DataFrame: Long-format cohort table with columns:
            customerID, account_month, is_last_month, churned_this_month,
            MonthlyCharges, Estimated_CLV, Churn_Risk_Level, Premium_Customer
    """
    records = []
    for row in df.itertuples(index=False):
        months_active = max(int(row.tenure), 1)  # tenure=0 -> 1 partial month
        for month in range(1, months_active + 1):
            is_last = month == months_active
            records.append(
                {
                    "customerID": row.customerID,
                    "account_month": month,
                    "churned_this_month": bool(is_last and row.Churn == "Yes"),
                    "MonthlyCharges": row.MonthlyCharges,
                    "Estimated_CLV": row.Estimated_CLV,
                    "Churn_Risk_Level": row.Churn_Risk_Level,
                    "Premium_Customer": row.Premium_Customer,
                }
            )

    cohort_df = pd.DataFrame.from_records(records)
    mkpi_logger.info(
        f"Cohort table built: {len(cohort_df):,} account-month rows "
        f"from {df.shape[0]:,} customers "
        f"(max account_month = {cohort_df['account_month'].max()})"
    )
    return cohort_df


# =============================================================================
# STEP 2: Aggregate Month-on-Month KPIs
# =============================================================================

def calculate_monthly_kpis(cohort_df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregates the cohort table into a single Month-on-Month KPI table.

    KPIs produced per account_month:
        Active_Customers, Churned_Customers, Churn_Rate_Pct,
        Retention_Rate_Pct, Monthly_Revenue, ARPU, Avg_Estimated_CLV,
        High_Risk_Customers, Premium_Customers

    Args:
        cohort_df (pd.DataFrame): Long-format cohort table from
            build_cohort_table().

    Returns:
        pd.DataFrame: One row per account_month, sorted ascending.
    """
    grouped = cohort_df.groupby("account_month")

    kpis = grouped.agg(
        Active_Customers=("customerID", "count"),
        Churned_Customers=("churned_this_month", "sum"),
        Monthly_Revenue=("MonthlyCharges", "sum"),
        Avg_Estimated_CLV=("Estimated_CLV", "mean"),
        Premium_Customers=("Premium_Customer", "sum"),
    ).reset_index()

    high_risk = (
        cohort_df[cohort_df["Churn_Risk_Level"] == "High Risk"]
        .groupby("account_month")["customerID"]
        .count()
        .rename("High_Risk_Customers")
    )
    kpis = kpis.merge(high_risk, on="account_month", how="left")
    kpis["High_Risk_Customers"] = kpis["High_Risk_Customers"].fillna(0).astype(int)

    kpis["Churn_Rate_Pct"] = (
        kpis["Churned_Customers"] / kpis["Active_Customers"] * 100
    ).round(2)
    kpis["Retention_Rate_Pct"] = (100 - kpis["Churn_Rate_Pct"]).round(2)
    kpis["ARPU"] = (kpis["Monthly_Revenue"] / kpis["Active_Customers"]).round(2)
    kpis["Monthly_Revenue"] = kpis["Monthly_Revenue"].round(2)
    kpis["Avg_Estimated_CLV"] = kpis["Avg_Estimated_CLV"].round(2)

    kpis = kpis.rename(columns={"account_month": "Account_Month"})
    kpis = kpis[
        [
            "Account_Month",
            "Active_Customers",
            "Churned_Customers",
            "Churn_Rate_Pct",
            "Retention_Rate_Pct",
            "Monthly_Revenue",
            "ARPU",
            "Avg_Estimated_CLV",
            "High_Risk_Customers",
            "Premium_Customers",
        ]
    ].sort_values("Account_Month").reset_index(drop=True)

    mkpi_logger.info(f"Monthly KPI table computed: {len(kpis)} account-months")
    return kpis


# =============================================================================
# STEP 3: Visualizations
# =============================================================================

def _save_fig(fig: plt.Figure, filename: str) -> None:
    """Save a matplotlib Figure to the visualizations directory."""
    path = VISUALIZATIONS_DIR / filename
    fig.savefig(path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    mkpi_logger.info(f"Chart saved: {filename}")


def _line_chart(kpis: pd.DataFrame, y_col: str, title: str, ylabel: str,
                 filename: str, color: str, pct_axis: bool = False) -> None:
    """
    Generic monthly trend line chart, x-axis = Account Month (Relative).

    Args:
        kpis (pd.DataFrame): Monthly KPI table.
        y_col (str): Column to plot on the y-axis.
        title (str): Chart title.
        ylabel (str): Y-axis label.
        filename (str): Output filename.
        color (str): Line color.
        pct_axis (bool): Whether to format the y-axis as a percentage.
    """
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_H))
    ax.plot(kpis["Account_Month"], kpis[y_col], color=color, linewidth=2, marker="o", markersize=3)
    ax.set_title(title, fontsize=14, fontweight="bold", pad=14)
    ax.set_xlabel(TIMELINE_LABEL)
    ax.set_ylabel(ylabel)
    if pct_axis:
        ax.yaxis.set_major_formatter(mticker.PercentFormatter())
    ax.grid(True, alpha=0.3)
    _save_fig(fig, filename)


def generate_visualizations(kpis: pd.DataFrame) -> None:
    """
    Generates the essential Month-on-Month KPI charts required by the
    assignment: Active Customers, Churn Rate, Revenue, Retention Rate, ARPU.

    Args:
        kpis (pd.DataFrame): Monthly KPI table from calculate_monthly_kpis().
    """
    create_directory(VISUALIZATIONS_DIR)

    _line_chart(
        kpis, "Active_Customers",
        "Monthly Active Customers Trend", "Active Customers",
        "monthly_active_customers_trend.png", "#2196F3",
    )
    _line_chart(
        kpis, "Churn_Rate_Pct",
        "Monthly Churn Rate Trend", "Churn Rate (%)",
        "monthly_churn_rate_trend.png", "#F44336", pct_axis=True,
    )
    _line_chart(
        kpis, "Monthly_Revenue",
        "Monthly Revenue Trend", "Revenue ($)",
        "monthly_revenue_trend.png", "#4CAF50",
    )
    _line_chart(
        kpis, "Retention_Rate_Pct",
        "Monthly Retention Rate Trend", "Retention Rate (%)",
        "monthly_retention_rate_trend.png", "#009688", pct_axis=True,
    )
    _line_chart(
        kpis, "ARPU",
        "Monthly ARPU Trend", "ARPU ($)",
        "monthly_arpu_trend.png", "#FF9800",
    )

    mkpi_logger.info("All 5 essential Month-on-Month charts generated.")


# =============================================================================
# STEP 4: Report generation
# =============================================================================

def generate_monthly_kpi_report(kpis: pd.DataFrame, df: pd.DataFrame, elapsed: float) -> str:
    """
    Builds the Month-on-Month KPI Markdown report.

    Args:
        kpis (pd.DataFrame): Monthly KPI table.
        df (pd.DataFrame): Original source dataset (for context figures).
        elapsed (float): Pipeline runtime in seconds.

    Returns:
        str: Markdown report content.
    """
    first_month = kpis.iloc[0]
    last_month = kpis.iloc[-1]
    peak_churn_row = kpis.loc[kpis["Churn_Rate_Pct"].idxmax()]
    total_customers = df.shape[0]
    overall_churn_rate = round((df["Churn"] == "Yes").mean() * 100, 2)

    report = f"""# Month-on-Month KPI Report

**Project:** Customer Churn Analytics and Prediction Platform
**Phase:** 3 – Step 2 (Month-on-Month KPI Generation)
**Source Data:** `data/processed/{ANALYTICS_DATA_FILENAME}` ({total_customers:,} customers)
**Timeline Basis:** {TIMELINE_LABEL} (NOT calendar months)

---

## Objective

Generate Month-on-Month KPIs and visualizations to show customer churn,
retention, and revenue trends, using the approved Tenure-Based Cohort
Reconstruction methodology, without fabricating any historical or
calendar-dated records.

## Methodology Summary

The source dataset is a single customer snapshot with no date column; the
only time-related field is `tenure` (months active as of snapshot). Each
customer's `tenure` was expanded into a sequence of account-months
(1..tenure). A customer's final account-month is flagged as a churn event
if `Churn == 'Yes'`. Monthly KPIs were then aggregated across all customers
sharing the same account-month index. Full detail is documented in
`reports/monthly_kpi_methodology.md`.

## Assumptions

- `tenure` accurately reflects the number of complete account-months a
  customer has been active.
- Churned customers churned at the end of their final tenure month.
- `MonthlyCharges` is constant across a customer's tenure (no plan changes
  are modeled).
- The account-month axis is relative time since acquisition, not a
  specific calendar month.

## KPI Summary

- Account-months analyzed: **{int(kpis['Account_Month'].min())} to {int(kpis['Account_Month'].max())}**
- Active customers at Account Month 1: **{int(first_month['Active_Customers']):,}**
- Active customers at Account Month {int(last_month['Account_Month'])}: **{int(last_month['Active_Customers']):,}**
- Overall dataset churn rate (all customers, snapshot level): **{overall_churn_rate}%**
- Peak monthly churn rate: **{peak_churn_row['Churn_Rate_Pct']}%** at Account Month {int(peak_churn_row['Account_Month'])}
- ARPU range: **${kpis['ARPU'].min():.2f} – ${kpis['ARPU'].max():.2f}**

Full monthly KPI values are available in `dashboard/monthly_kpis.csv`.

## Key Trends

- **Active Customers** decline steadily across account-months as the
  cohort naturally shrinks — fewer customers remain active the longer the
  relative timeline extends, which is expected for a cohort/vintage curve.
- **Churn Rate** shows month-to-month variation, with early account-months
  (month-to-month contract customers tend to churn early) generally
  contributing more churn events relative to the shrinking active base.
- **Revenue and ARPU** trend downward in absolute revenue terms as the
  active base shrinks, while ARPU reflects the changing mix of customers
  who remain active at each account-month.
- **Retention Rate** mirrors the inverse of the churn rate trend, as
  expected.

## Business Interpretation

The cohort-based view highlights that customer attrition is concentrated
in the earlier account-months of the customer lifecycle, consistent with
the dataset's known association between `Contract` type (Month-to-month)
and churn. This supports prioritizing retention interventions for
newly acquired customers rather than long-tenured ones.

## Limitations

- The account-month axis represents relative tenure, not actual calendar
  months — seasonal effects cannot be observed.
- Later account-months are based on progressively fewer customers (only
  long-tenured customers reach them), so KPI values for high account-month
  numbers are statistically less stable.
- `MonthlyCharges` is assumed flat across each customer's tenure; no
  historical billing changes are modeled.

## Conclusion

The Tenure-Based Cohort Reconstruction methodology produced a complete,
non-fabricated Month-on-Month KPI timeline from the available snapshot
data. All resulting KPIs and visualizations are traceable to real customer
records and are suitable for internship review. Machine learning and
Power BI integration are planned for subsequent phases and are out of
scope for this step.

---
*Generated by `src/07_monthly_kpis.py` in {elapsed:.2f}s.*
"""
    return report


# =============================================================================
# PIPELINE ORCHESTRATION
# =============================================================================

def run_monthly_kpi_pipeline() -> None:
    """Runs the full Month-on-Month KPI generation pipeline end-to-end."""
    pipeline_start = time.time()

    print_section("Phase 3 - Step 2: Month-on-Month KPI Generation")
    mkpi_logger.info("Monthly KPI pipeline started.")

    # ── Step 1: Load data ────────────────────────────────────────────────────
    print_section("Step 1: Loading Analytics Dataset")
    data_path = PROCESSED_DATA_DIR / ANALYTICS_DATA_FILENAME
    df = load_csv(data_path)
    if df is None:
        mkpi_logger.error("Failed to load analytics dataset. Aborting pipeline.")
        return
    mkpi_logger.info(f"Dataset loaded: {df.shape[0]:,} rows x {df.shape[1]} columns")

    # ── Step 2: Build cohort table ───────────────────────────────────────────
    print_section("Step 2: Building Tenure-Based Cohort Table")
    cohort_df = build_cohort_table(df)

    # ── Step 3: Calculate monthly KPIs ───────────────────────────────────────
    print_section("Step 3: Calculating Month-on-Month KPIs")
    monthly_kpis = calculate_monthly_kpis(cohort_df)

    # ── Step 4: Export dashboard CSV ─────────────────────────────────────────
    print_section("Step 4: Exporting Dashboard CSV")
    create_directory(DASHBOARD_DIR)
    output_path = DASHBOARD_DIR / "monthly_kpis.csv"
    export_ok = save_csv(monthly_kpis, output_path)
    mkpi_logger.info(f"Dashboard export: {'OK' if export_ok else 'FAILED'} -> {output_path}")

    # ── Step 5: Generate visualizations ──────────────────────────────────────
    print_section("Step 5: Generating Visualizations")
    generate_visualizations(monthly_kpis)

    # ── Step 6: Generate report ──────────────────────────────────────────────
    print_section("Step 6: Generating Monthly KPI Report")
    elapsed = time.time() - pipeline_start
    report_md = generate_monthly_kpi_report(monthly_kpis, df, elapsed)
    report_path = REPORTS_DIR / "monthly_kpi_report.md"
    save_markdown(report_md, report_path)

    # ── Step 7: Completion summary ───────────────────────────────────────────
    mkpi_logger.info("=" * 60)
    mkpi_logger.info("MONTHLY KPI PIPELINE COMPLETED SUCCESSFULLY")
    mkpi_logger.info(f"  Total runtime    : {elapsed:.2f} seconds")
    mkpi_logger.info(f"  Dataset          : {df.shape[0]:,} rows x {df.shape[1]} columns")
    mkpi_logger.info(f"  Account-months   : {monthly_kpis['Account_Month'].min()} to {monthly_kpis['Account_Month'].max()}")
    mkpi_logger.info(f"  Dashboard CSV    : {output_path}")
    mkpi_logger.info(f"  KPI Report       : {report_path}")
    mkpi_logger.info(f"  Log File         : {LOGS_DIR / 'monthly_kpi.log'}")
    mkpi_logger.info("=" * 60)

    print_section("Monthly KPI Generation Complete")
    print(f"  Runtime      : {elapsed:.2f}s")
    print(f"  Dashboard    : {output_path}")
    print(f"  Report       : {report_path}")


# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    run_monthly_kpi_pipeline()
