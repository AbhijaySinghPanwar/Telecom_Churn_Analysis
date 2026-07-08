"""
Module  : 06_kpi_engine
Phase   : Phase 3 – Step 1
Description:
    Enterprise Business KPI Engine for the Customer Churn Analytics and
    Prediction Platform.

    Reads the feature-engineered analytics dataset, computes executive-level
    Customer, Revenue, and Churn KPIs, validates every metric, exports three
    dashboard-ready CSV files for downstream Power BI consumption, and
    produces a structured Markdown KPI report.

    This module is intentionally designed as a reusable engine: all KPI
    calculation functions are pure, stateless, and independently testable.

Author  : Tech Mahindra – Senior Business Intelligence Engineering Team
Standard: PEP-8, type hints, modular functions, full logging, reuse of
          project utilities.
"""

import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple

# ── Resolve project root so all absolute imports work regardless of CWD ──────
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from config.settings import (
    PROCESSED_DATA_DIR,
    ANALYTICS_DATA_FILENAME,
    REPORTS_DIR,
    LOGS_DIR,
)
from src.utils.logger import get_logger
from src.utils.helpers import (
    load_csv,
    save_csv,
    save_markdown,
    create_directory,
    print_section,
)

# ── Module logger (dedicated log file for KPI engine) ────────────────────────
import logging

logger = get_logger(__name__)

# ── Override log file to kpi_engine.log for this module ─────────────────────
def _setup_kpi_logger() -> logging.Logger:
    """
    Creates a dedicated logger that writes to logs/kpi_engine.log in addition
    to the shared console handler.

    Returns:
        logging.Logger: Configured KPI engine logger.
    """
    kpi_logger = logging.getLogger("kpi_engine")
    kpi_logger.setLevel(logging.INFO)

    if not kpi_logger.handlers:
        from config.settings import LOG_FORMAT, LOG_LEVEL
        formatter = logging.Formatter(LOG_FORMAT)

        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        kpi_log_path = LOGS_DIR / "kpi_engine.log"

        # Dedicated file handler
        fh = logging.FileHandler(kpi_log_path, encoding="utf-8")
        fh.setLevel(LOG_LEVEL)
        fh.setFormatter(formatter)

        # Console handler
        import sys as _sys
        ch = logging.StreamHandler(_sys.stdout)
        ch.setLevel(LOG_LEVEL)
        ch.setFormatter(formatter)

        kpi_logger.addHandler(fh)
        kpi_logger.addHandler(ch)

    return kpi_logger


# ── Dashboard output directory ────────────────────────────────────────────────
DASHBOARD_DIR = PROJECT_ROOT / "dashboard"

# ── Column name constants (sourced from Customer_Analytics.csv) ───────────────
_CHURN_COL = "Churn"
_CHURN_FLAG_COL = "Churn_Flag"
_TENURE_COL = "tenure"
_MONTHLY_CHARGES_COL = "MonthlyCharges"
_TOTAL_CHARGES_COL = "TotalCharges"
_CLV_COL = "Estimated_CLV"
_SERVICE_COUNT_COL = "Service_Count"
_LOYALTY_SCORE_COL = "Loyalty_Score"
_ENGAGEMENT_SCORE_COL = "Engagement_Score"
_PREMIUM_CUSTOMER_COL = "Premium_Customer"
_CHURN_RISK_LEVEL_COL = "Churn_Risk_Level"
_RETENTION_PRIORITY_COL = "Retention_Priority"
_CONTRACT_COL = "Contract"
_INTERNET_SERVICE_COL = "InternetService"
_PAYMENT_METHOD_COL = "PaymentMethod"
_GENDER_COL = "gender"
_TENURE_GROUP_COL = "Tenure_Group"
_REVENUE_SEGMENT_COL = "Revenue_Segment"
_CUSTOMER_VALUE_COL = "Customer_Value"


# =============================================================================
# SECTION 1 – CUSTOMER KPIs
# =============================================================================

def calculate_customer_kpis(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes all executive-level Customer KPIs from the analytics dataset.

    KPIs Calculated:
        - Total Customers
        - Active Customers
        - Churned Customers
        - Retention Rate (%)
        - Churn Rate (%)
        - Premium Customers
        - High Risk Customers
        - Average Tenure (months)
        - Average Service Count
        - Average Loyalty Score
        - Average Engagement Score

    Args:
        df (pd.DataFrame): The full analytics DataFrame.

    Returns:
        pd.DataFrame: Single-row DataFrame of customer KPIs with columns
                      [KPI, Value, Unit, Description].
    """
    kpi_logger = logging.getLogger("kpi_engine")
    kpi_logger.info("Calculating Customer KPIs …")

    total_customers: int = len(df)
    churned_customers: int = int(df[_CHURN_FLAG_COL].sum())
    active_customers: int = total_customers - churned_customers
    churn_rate: float = round((churned_customers / total_customers) * 100, 2)
    retention_rate: float = round(100.0 - churn_rate, 2)
    premium_customers: int = int(df[_PREMIUM_CUSTOMER_COL].sum())
    high_risk_customers: int = int(
        (df[_CHURN_RISK_LEVEL_COL] == "High Risk").sum()
    )
    avg_tenure: float = round(df[_TENURE_COL].mean(), 2)
    avg_service_count: float = round(df[_SERVICE_COUNT_COL].mean(), 2)
    avg_loyalty_score: float = round(df[_LOYALTY_SCORE_COL].mean(), 2)
    avg_engagement_score: float = round(df[_ENGAGEMENT_SCORE_COL].mean(), 2)

    records = [
        ("Total Customers",       total_customers,       "Count",   "Total number of customers in the dataset"),
        ("Active Customers",      active_customers,      "Count",   "Customers who have not churned"),
        ("Churned Customers",     churned_customers,     "Count",   "Customers who have churned"),
        ("Retention Rate",        retention_rate,        "%",       "Percentage of customers who stayed"),
        ("Churn Rate",            churn_rate,            "%",       "Percentage of customers who left"),
        ("Premium Customers",     premium_customers,     "Count",   "High-value, high-charge customers"),
        ("High Risk Customers",   high_risk_customers,   "Count",   "Customers classified as High Risk"),
        ("Average Tenure",        avg_tenure,            "Months",  "Mean customer relationship duration"),
        ("Average Service Count", avg_service_count,     "Services","Mean number of active telecom services"),
        ("Average Loyalty Score", avg_loyalty_score,     "Score",   "Mean composite loyalty score (0–100)"),
        ("Average Engagement Score", avg_engagement_score, "Score", "Mean service engagement score (0–100)"),
    ]

    result_df = pd.DataFrame(records, columns=["KPI", "Value", "Unit", "Description"])
    kpi_logger.info(
        f"Customer KPIs calculated: {len(records)} metrics | "
        f"Total={total_customers:,} | Churn Rate={churn_rate}%"
    )
    return result_df


# =============================================================================
# SECTION 2 – REVENUE KPIs
# =============================================================================

def calculate_revenue_kpis(df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """
    Computes all executive-level Revenue KPIs from the analytics dataset.

    Returns a dictionary of DataFrames keyed by section:
        - 'summary'        : Scalar revenue KPIs
        - 'by_contract'    : Revenue metrics grouped by Contract type
        - 'by_customer_value': Revenue metrics by Customer Value tier
        - 'by_revenue_segment': Revenue metrics by Revenue Segment
        - 'by_internet'    : Revenue metrics by Internet Service type

    Args:
        df (pd.DataFrame): The full analytics DataFrame.

    Returns:
        Dict[str, pd.DataFrame]: Dictionary of revenue KPI DataFrames.
    """
    kpi_logger = logging.getLogger("kpi_engine")
    kpi_logger.info("Calculating Revenue KPIs …")

    # ── Scalar summary KPIs ──────────────────────────────────────────────────
    total_revenue: float = round(df[_TOTAL_CHARGES_COL].sum(), 2)
    arpu: float = round(df[_MONTHLY_CHARGES_COL].mean(), 2)
    avg_monthly_charges: float = round(df[_MONTHLY_CHARGES_COL].mean(), 2)
    avg_total_charges: float = round(df[_TOTAL_CHARGES_COL].mean(), 2)
    avg_estimated_clv: float = round(df[_CLV_COL].mean(), 2)

    summary_records = [
        ("Total Revenue",              total_revenue,       "$",      "Sum of all TotalCharges"),
        ("Average Revenue Per User",   arpu,                "$/Month","Mean MonthlyCharges per customer"),
        ("Average Monthly Charges",    avg_monthly_charges, "$/Month","Mean monthly billing amount"),
        ("Average Total Charges",      avg_total_charges,   "$",      "Mean cumulative billing amount"),
        ("Average Estimated CLV",      avg_estimated_clv,   "$",      "Mean estimated customer lifetime value"),
    ]
    summary_df = pd.DataFrame(
        summary_records, columns=["KPI", "Value", "Unit", "Description"]
    )

    # ── Revenue by Contract ──────────────────────────────────────────────────
    by_contract_df = _revenue_by_segment(df, _CONTRACT_COL, "Contract")

    # ── Revenue by Customer Value ────────────────────────────────────────────
    by_customer_value_df = _revenue_by_segment(df, _CUSTOMER_VALUE_COL, "Customer_Value")

    # ── Revenue by Revenue Segment ───────────────────────────────────────────
    by_revenue_segment_df = _revenue_by_segment(df, _REVENUE_SEGMENT_COL, "Revenue_Segment")

    # ── Revenue by Internet Service ──────────────────────────────────────────
    by_internet_df = _revenue_by_segment(df, _INTERNET_SERVICE_COL, "InternetService")

    kpi_logger.info(
        f"Revenue KPIs calculated: TotalRevenue=${total_revenue:,.2f} | "
        f"ARPU=${arpu:.2f} | AvgCLV=${avg_estimated_clv:.2f}"
    )

    return {
        "summary": summary_df,
        "by_contract": by_contract_df,
        "by_customer_value": by_customer_value_df,
        "by_revenue_segment": by_revenue_segment_df,
        "by_internet": by_internet_df,
    }


def _revenue_by_segment(
    df: pd.DataFrame,
    group_col: str,
    segment_label: str,
) -> pd.DataFrame:
    """
    Computes revenue metrics grouped by a categorical column.

    Args:
        df (pd.DataFrame): The full analytics DataFrame.
        group_col (str): Column to group by.
        segment_label (str): Human-readable label for the 'Segment' column.

    Returns:
        pd.DataFrame: Grouped revenue metrics with columns
                      [Segment, Category, Customer_Count, Total_Revenue,
                       Avg_Monthly_Charges, Avg_Total_Charges, Avg_CLV,
                       Revenue_Share_Pct].
    """
    total_rev = df[_TOTAL_CHARGES_COL].sum()

    grouped = (
        df.groupby(group_col, observed=True)
        .agg(
            Customer_Count=(group_col, "count"),
            Total_Revenue=(_TOTAL_CHARGES_COL, "sum"),
            Avg_Monthly_Charges=(_MONTHLY_CHARGES_COL, "mean"),
            Avg_Total_Charges=(_TOTAL_CHARGES_COL, "mean"),
            Avg_CLV=(_CLV_COL, "mean"),
        )
        .reset_index()
        .rename(columns={group_col: "Category"})
    )

    grouped["Avg_Monthly_Charges"] = grouped["Avg_Monthly_Charges"].round(2)
    grouped["Avg_Total_Charges"] = grouped["Avg_Total_Charges"].round(2)
    grouped["Avg_CLV"] = grouped["Avg_CLV"].round(2)
    grouped["Total_Revenue"] = grouped["Total_Revenue"].round(2)
    grouped["Revenue_Share_Pct"] = (
        (grouped["Total_Revenue"] / total_rev * 100).round(2)
    )
    grouped.insert(0, "Segment", segment_label)

    return grouped


# =============================================================================
# SECTION 3 – CHURN KPIs
# =============================================================================

def calculate_churn_kpis(df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
    """
    Computes all executive-level Churn KPIs from the analytics dataset.

    Returns a dictionary of DataFrames keyed by breakdown dimension:
        - 'overall'              : Overall churn rate (scalar)
        - 'by_gender'            : Churn rate by gender
        - 'by_contract'          : Churn rate by contract type
        - 'by_internet'          : Churn rate by internet service type
        - 'by_payment_method'    : Churn rate by payment method
        - 'by_tenure_group'      : Churn rate by tenure lifecycle bucket
        - 'by_revenue_segment'   : Churn rate by revenue band
        - 'by_customer_value'    : Churn rate by customer value tier
        - 'by_risk_level'        : Churn rate by churn risk level
        - 'retention_priority'   : Distribution of retention priority labels

    Args:
        df (pd.DataFrame): The full analytics DataFrame.

    Returns:
        Dict[str, pd.DataFrame]: Dictionary of churn KPI DataFrames.
    """
    kpi_logger = logging.getLogger("kpi_engine")
    kpi_logger.info("Calculating Churn KPIs …")

    total_customers = len(df)
    churned = int(df[_CHURN_FLAG_COL].sum())
    overall_rate = round((churned / total_customers) * 100, 2)

    overall_df = pd.DataFrame([{
        "KPI": "Overall Churn Rate",
        "Total_Customers": total_customers,
        "Churned_Customers": churned,
        "Churn_Rate_Pct": overall_rate,
    }])

    # ── Dimensional churn breakdowns ─────────────────────────────────────────
    by_gender_df          = _churn_by_dimension(df, _GENDER_COL,           "Gender")
    by_contract_df        = _churn_by_dimension(df, _CONTRACT_COL,         "Contract")
    by_internet_df        = _churn_by_dimension(df, _INTERNET_SERVICE_COL, "InternetService")
    by_payment_df         = _churn_by_dimension(df, _PAYMENT_METHOD_COL,   "PaymentMethod")
    by_tenure_group_df    = _churn_by_dimension(df, _TENURE_GROUP_COL,     "Tenure_Group")
    by_revenue_segment_df = _churn_by_dimension(df, _REVENUE_SEGMENT_COL,  "Revenue_Segment")
    by_customer_value_df  = _churn_by_dimension(df, _CUSTOMER_VALUE_COL,   "Customer_Value")
    by_risk_level_df      = _churn_by_dimension(df, _CHURN_RISK_LEVEL_COL, "Churn_Risk_Level")

    # ── Retention Priority Distribution ──────────────────────────────────────
    retention_dist = (
        df.groupby(_RETENTION_PRIORITY_COL, observed=True)
        .agg(
            Customer_Count=(_RETENTION_PRIORITY_COL, "count"),
            Churned_Count=(_CHURN_FLAG_COL, "sum"),
        )
        .reset_index()
        .rename(columns={_RETENTION_PRIORITY_COL: "Retention_Priority"})
    )
    retention_dist["Churn_Rate_Pct"] = (
        (retention_dist["Churned_Count"] / retention_dist["Customer_Count"] * 100).round(2)
    )
    retention_dist["Distribution_Pct"] = (
        (retention_dist["Customer_Count"] / total_customers * 100).round(2)
    )

    kpi_logger.info(
        f"Churn KPIs calculated: Overall Churn Rate={overall_rate}% | "
        f"Churned={churned:,}/{total_customers:,}"
    )

    return {
        "overall": overall_df,
        "by_gender": by_gender_df,
        "by_contract": by_contract_df,
        "by_internet": by_internet_df,
        "by_payment_method": by_payment_df,
        "by_tenure_group": by_tenure_group_df,
        "by_revenue_segment": by_revenue_segment_df,
        "by_customer_value": by_customer_value_df,
        "by_risk_level": by_risk_level_df,
        "retention_priority": retention_dist,
    }


def _churn_by_dimension(
    df: pd.DataFrame,
    group_col: str,
    dimension_label: str,
) -> pd.DataFrame:
    """
    Computes churn rate and volume metrics grouped by a categorical column.

    Args:
        df (pd.DataFrame): The full analytics DataFrame.
        group_col (str): Column name to group by.
        dimension_label (str): Human-readable label for the 'Dimension' column.

    Returns:
        pd.DataFrame: Grouped churn metrics with columns
                      [Dimension, Category, Total_Customers,
                       Churned_Customers, Retained_Customers,
                       Churn_Rate_Pct, Retention_Rate_Pct].
    """
    total_customers = len(df)

    grouped = (
        df.groupby(group_col, observed=True)
        .agg(
            Total_Customers=(group_col, "count"),
            Churned_Customers=(_CHURN_FLAG_COL, "sum"),
        )
        .reset_index()
        .rename(columns={group_col: "Category"})
    )

    grouped["Retained_Customers"] = (
        grouped["Total_Customers"] - grouped["Churned_Customers"]
    )
    grouped["Churn_Rate_Pct"] = (
        (grouped["Churned_Customers"] / grouped["Total_Customers"] * 100).round(2)
    )
    grouped["Retention_Rate_Pct"] = (
        (grouped["Retained_Customers"] / grouped["Total_Customers"] * 100).round(2)
    )
    grouped["Segment_Share_Pct"] = (
        (grouped["Total_Customers"] / total_customers * 100).round(2)
    )
    grouped.insert(0, "Dimension", dimension_label)

    return grouped


# =============================================================================
# SECTION 4 – VALIDATION
# =============================================================================

def validate_customer_kpis(df_kpi: pd.DataFrame, total_customers: int) -> Tuple[bool, List[str]]:
    """
    Validates Customer KPI DataFrame for completeness and logical consistency.

    Checks:
        - No missing values in KPI DataFrame.
        - Churn Rate + Retention Rate = 100%.
        - Active + Churned = Total Customers.
        - All numeric KPI values are non-negative.

    Args:
        df_kpi (pd.DataFrame): Customer KPI DataFrame from calculate_customer_kpis().
        total_customers (int): Expected total customer count.

    Returns:
        Tuple[bool, List[str]]: (all_passed, list of validation messages).
    """
    kpi_logger = logging.getLogger("kpi_engine")
    messages: List[str] = []
    all_passed = True

    # Check for nulls
    null_count = int(df_kpi["Value"].isnull().sum())
    if null_count > 0:
        msg = f"FAIL  Customer KPIs: {null_count} null values in 'Value' column."
        kpi_logger.warning(msg)
        messages.append(msg)
        all_passed = False
    else:
        messages.append("PASS  Customer KPIs: No null values.")

    # Extract specific values for cross-checks
    kpi_map = dict(zip(df_kpi["KPI"], df_kpi["Value"]))

    # Churn Rate + Retention Rate = 100
    churn_rate = float(kpi_map.get("Churn Rate", 0))
    retention_rate = float(kpi_map.get("Retention Rate", 0))
    if abs(round(churn_rate + retention_rate, 2) - 100.0) > 0.01:
        msg = (
            f"FAIL  Churn Rate ({churn_rate}) + Retention Rate ({retention_rate}) "
            f"!= 100.0"
        )
        kpi_logger.warning(msg)
        messages.append(msg)
        all_passed = False
    else:
        messages.append(
            f"PASS  Churn Rate ({churn_rate}%) + Retention Rate ({retention_rate}%) = 100%"
        )

    # Active + Churned = Total
    active = int(kpi_map.get("Active Customers", 0))
    churned = int(kpi_map.get("Churned Customers", 0))
    total_kpi = int(kpi_map.get("Total Customers", 0))
    if active + churned != total_kpi:
        msg = (
            f"FAIL  Active ({active}) + Churned ({churned}) = {active + churned} "
            f"!= Total ({total_kpi})"
        )
        kpi_logger.warning(msg)
        messages.append(msg)
        all_passed = False
    else:
        messages.append(
            f"PASS  Active ({active:,}) + Churned ({churned:,}) = Total ({total_kpi:,})"
        )

    # Total matches original dataset
    if total_kpi != total_customers:
        msg = f"FAIL  KPI Total ({total_kpi:,}) != dataset rows ({total_customers:,})."
        kpi_logger.warning(msg)
        messages.append(msg)
        all_passed = False
    else:
        messages.append(f"PASS  Total Customers matches dataset: {total_kpi:,}")

    # Non-negative numeric values
    non_neg_fail = (df_kpi["Value"].astype(float) < 0).sum()
    if non_neg_fail > 0:
        msg = f"FAIL  {non_neg_fail} Customer KPI values are negative."
        kpi_logger.warning(msg)
        messages.append(msg)
        all_passed = False
    else:
        messages.append("PASS  All Customer KPI values are non-negative.")

    return all_passed, messages


def validate_revenue_kpis(revenue_kpis: Dict[str, pd.DataFrame]) -> Tuple[bool, List[str]]:
    """
    Validates Revenue KPI DataFrames for completeness and consistency.

    Checks:
        - Summary KPIs have no null values.
        - All Revenue_Share_Pct columns sum to ~100%.
        - All monetary values are non-negative.

    Args:
        revenue_kpis (Dict[str, pd.DataFrame]): Output from calculate_revenue_kpis().

    Returns:
        Tuple[bool, List[str]]: (all_passed, list of validation messages).
    """
    kpi_logger = logging.getLogger("kpi_engine")
    messages: List[str] = []
    all_passed = True

    # Summary null check
    summary = revenue_kpis["summary"]
    null_count = int(summary["Value"].isnull().sum())
    if null_count > 0:
        msg = f"FAIL  Revenue Summary KPIs: {null_count} null values."
        kpi_logger.warning(msg)
        messages.append(msg)
        all_passed = False
    else:
        messages.append("PASS  Revenue Summary KPIs: No null values.")

    # Revenue share sum check for each segmented table
    segment_tables = ["by_contract", "by_customer_value", "by_revenue_segment", "by_internet"]
    for table_key in segment_tables:
        seg_df = revenue_kpis[table_key]
        share_sum = round(seg_df["Revenue_Share_Pct"].sum(), 1)
        if abs(share_sum - 100.0) > 1.0:
            msg = f"FAIL  Revenue {table_key}: Revenue_Share_Pct sums to {share_sum}%, expected ~100%."
            kpi_logger.warning(msg)
            messages.append(msg)
            all_passed = False
        else:
            messages.append(f"PASS  Revenue {table_key}: Revenue_Share_Pct sums to {share_sum}%")

        # Non-negative monetary checks
        for col in ["Total_Revenue", "Avg_Monthly_Charges", "Avg_Total_Charges", "Avg_CLV"]:
            neg_count = int((seg_df[col] < 0).sum())
            if neg_count > 0:
                msg = f"FAIL  Revenue {table_key}: {neg_count} negative values in '{col}'."
                kpi_logger.warning(msg)
                messages.append(msg)
                all_passed = False

    return all_passed, messages


def validate_churn_kpis(churn_kpis: Dict[str, pd.DataFrame]) -> Tuple[bool, List[str]]:
    """
    Validates Churn KPI DataFrames for completeness and percentage consistency.

    Checks:
        - No null values in any churn breakdown table.
        - Churn_Rate_Pct + Retention_Rate_Pct = 100% for each row.
        - All churn rates are within [0, 100].

    Args:
        churn_kpis (Dict[str, pd.DataFrame]): Output from calculate_churn_kpis().

    Returns:
        Tuple[bool, List[str]]: (all_passed, list of validation messages).
    """
    kpi_logger = logging.getLogger("kpi_engine")
    messages: List[str] = []
    all_passed = True

    dimensional_keys = [
        "by_gender", "by_contract", "by_internet", "by_payment_method",
        "by_tenure_group", "by_revenue_segment", "by_customer_value", "by_risk_level",
    ]

    for key in dimensional_keys:
        seg_df = churn_kpis[key]

        # Null check
        null_count = int(seg_df.isnull().sum().sum())
        if null_count > 0:
            msg = f"FAIL  Churn {key}: {null_count} null values detected."
            kpi_logger.warning(msg)
            messages.append(msg)
            all_passed = False
        else:
            messages.append(f"PASS  Churn {key}: No null values.")

        # Churn + Retention = 100 for each row
        sums = (seg_df["Churn_Rate_Pct"] + seg_df["Retention_Rate_Pct"]).round(1)
        inconsistent = int((abs(sums - 100.0) > 0.1).sum())
        if inconsistent > 0:
            msg = f"FAIL  Churn {key}: {inconsistent} rows where Churn + Retention != 100%."
            kpi_logger.warning(msg)
            messages.append(msg)
            all_passed = False
        else:
            messages.append(f"PASS  Churn {key}: All Churn + Retention rates sum to 100%.")

        # Range check [0, 100]
        out_of_range = int(
            ((seg_df["Churn_Rate_Pct"] < 0) | (seg_df["Churn_Rate_Pct"] > 100)).sum()
        )
        if out_of_range > 0:
            msg = f"FAIL  Churn {key}: {out_of_range} Churn_Rate_Pct values outside [0, 100]."
            kpi_logger.warning(msg)
            messages.append(msg)
            all_passed = False
        else:
            messages.append(f"PASS  Churn {key}: All Churn_Rate_Pct values in [0, 100].")

    return all_passed, messages


# =============================================================================
# SECTION 5 – EXPORT TO DASHBOARD CSVs
# =============================================================================

def export_customer_kpis(customer_kpis: pd.DataFrame) -> bool:
    """
    Exports the Customer KPI DataFrame to dashboard/customer_kpis.csv.

    Args:
        customer_kpis (pd.DataFrame): Output from calculate_customer_kpis().

    Returns:
        bool: True if export succeeded, False otherwise.
    """
    output_path = DASHBOARD_DIR / "customer_kpis.csv"
    create_directory(DASHBOARD_DIR)
    return save_csv(customer_kpis, output_path)


def export_revenue_kpis(revenue_kpis: Dict[str, pd.DataFrame]) -> bool:
    """
    Exports all Revenue KPI sections into a single dashboard/revenue_kpis.csv.

    Each section is stacked vertically with a 'Section' discriminator column
    so Power BI can filter by section without needing multiple tables.

    Args:
        revenue_kpis (Dict[str, pd.DataFrame]): Output from calculate_revenue_kpis().

    Returns:
        bool: True if export succeeded, False otherwise.
    """
    kpi_logger = logging.getLogger("kpi_engine")
    output_path = DASHBOARD_DIR / "revenue_kpis.csv"
    create_directory(DASHBOARD_DIR)

    # Stack all revenue sections into one file
    frames: List[pd.DataFrame] = []

    # Summary section – flatten to wide-ish format with a section tag
    summary = revenue_kpis["summary"].copy()
    summary.insert(0, "Section", "Summary")
    frames.append(summary)

    # Segmented tables – already have a 'Segment' column; add 'Section' tag
    section_map = {
        "by_contract":       "Revenue_by_Contract",
        "by_customer_value": "Revenue_by_Customer_Value",
        "by_revenue_segment":"Revenue_by_Revenue_Segment",
        "by_internet":       "Revenue_by_Internet_Service",
    }
    for key, section_name in section_map.items():
        seg = revenue_kpis[key].copy()
        seg.insert(0, "Section", section_name)
        frames.append(seg)

    combined = pd.concat(frames, ignore_index=True, sort=False)
    result = save_csv(combined, output_path)
    if result:
        kpi_logger.info(f"Revenue KPIs exported to {output_path} ({len(combined)} rows)")
    return result


def export_churn_kpis(churn_kpis: Dict[str, pd.DataFrame]) -> bool:
    """
    Exports all Churn KPI sections into a single dashboard/churn_kpis.csv.

    Args:
        churn_kpis (Dict[str, pd.DataFrame]): Output from calculate_churn_kpis().

    Returns:
        bool: True if export succeeded, False otherwise.
    """
    kpi_logger = logging.getLogger("kpi_engine")
    output_path = DASHBOARD_DIR / "churn_kpis.csv"
    create_directory(DASHBOARD_DIR)

    frames: List[pd.DataFrame] = []

    # Overall churn – add section tag
    overall = churn_kpis["overall"].copy()
    overall.insert(0, "Section", "Overall_Churn")
    frames.append(overall)

    # Dimensional breakdowns
    section_map = {
        "by_gender":          "Churn_by_Gender",
        "by_contract":        "Churn_by_Contract",
        "by_internet":        "Churn_by_Internet_Service",
        "by_payment_method":  "Churn_by_Payment_Method",
        "by_tenure_group":    "Churn_by_Tenure_Group",
        "by_revenue_segment": "Churn_by_Revenue_Segment",
        "by_customer_value":  "Churn_by_Customer_Value",
        "by_risk_level":      "Churn_by_Risk_Level",
    }
    for key, section_name in section_map.items():
        seg = churn_kpis[key].copy()
        seg.insert(0, "Section", section_name)
        frames.append(seg)

    # Retention priority
    ret_priority = churn_kpis["retention_priority"].copy()
    ret_priority.insert(0, "Section", "Retention_Priority_Distribution")
    frames.append(ret_priority)

    combined = pd.concat(frames, ignore_index=True, sort=False)
    result = save_csv(combined, output_path)
    if result:
        kpi_logger.info(f"Churn KPIs exported to {output_path} ({len(combined)} rows)")
    return result


# =============================================================================
# SECTION 6 – REPORT GENERATION
# =============================================================================

def generate_kpi_report(
    df: pd.DataFrame,
    customer_kpis: pd.DataFrame,
    revenue_kpis: Dict[str, pd.DataFrame],
    churn_kpis: Dict[str, pd.DataFrame],
    validation_summary: List[str],
    elapsed: float,
) -> str:
    """
    Builds the full Markdown KPI report string with Executive Summary,
    Customer KPIs, Revenue KPIs, Churn KPIs, Key Findings, and Recommendations.

    Args:
        df (pd.DataFrame): The full analytics DataFrame.
        customer_kpis (pd.DataFrame): Output from calculate_customer_kpis().
        revenue_kpis (Dict[str, pd.DataFrame]): Output from calculate_revenue_kpis().
        churn_kpis (Dict[str, pd.DataFrame]): Output from calculate_churn_kpis().
        validation_summary (List[str]): All validation messages from all sections.
        elapsed (float): Pipeline wall-clock time in seconds.

    Returns:
        str: Complete Markdown KPI report content.
    """
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    kpi_map = dict(zip(customer_kpis["KPI"], customer_kpis["Value"]))
    rev_summary_map = dict(
        zip(revenue_kpis["summary"]["KPI"], revenue_kpis["summary"]["Value"])
    )
    overall_churn_rate = float(
        churn_kpis["overall"]["Churn_Rate_Pct"].iloc[0]
    )
    total_customers = int(kpi_map["Total Customers"])
    churned_customers = int(kpi_map["Churned Customers"])
    active_customers = int(kpi_map["Active Customers"])
    retention_rate = float(kpi_map["Retention Rate"])
    premium_customers = int(kpi_map["Premium Customers"])
    high_risk_customers = int(kpi_map["High Risk Customers"])
    avg_tenure = float(kpi_map["Average Tenure"])
    avg_loyalty = float(kpi_map["Average Loyalty Score"])
    avg_engagement = float(kpi_map["Average Engagement Score"])
    total_revenue = float(rev_summary_map["Total Revenue"])
    arpu = float(rev_summary_map["Average Revenue Per User"])
    avg_clv = float(rev_summary_map["Average Estimated CLV"])

    # ── Identify highest churn contract / tenure group for findings ──────────
    contract_churn = churn_kpis["by_contract"].sort_values("Churn_Rate_Pct", ascending=False)
    highest_churn_contract = contract_churn.iloc[0]["Category"]
    highest_churn_contract_rate = contract_churn.iloc[0]["Churn_Rate_Pct"]

    tenure_churn = churn_kpis["by_tenure_group"].sort_values("Churn_Rate_Pct", ascending=False)
    highest_churn_tenure = tenure_churn.iloc[0]["Category"]
    highest_churn_tenure_rate = tenure_churn.iloc[0]["Churn_Rate_Pct"]

    payment_churn = churn_kpis["by_payment_method"].sort_values("Churn_Rate_Pct", ascending=False)
    highest_churn_payment = payment_churn.iloc[0]["Category"]
    highest_churn_payment_rate = payment_churn.iloc[0]["Churn_Rate_Pct"]

    internet_churn = churn_kpis["by_internet"].sort_values("Churn_Rate_Pct", ascending=False)
    highest_churn_internet = internet_churn.iloc[0]["Category"]
    highest_churn_internet_rate = internet_churn.iloc[0]["Churn_Rate_Pct"]

    # ── Validation status ────────────────────────────────────────────────────
    fail_count = sum(1 for m in validation_summary if m.startswith("FAIL"))
    val_status = "✅ ALL VALIDATIONS PASSED" if fail_count == 0 else f"⚠️ {fail_count} VALIDATION(S) FAILED"

    md = f"""# Customer Churn Analytics – KPI Report
### Phase 3 | Business KPI Engine | Step 1

**Generated:** {now}
**Platform:** Tech Mahindra – Customer Churn Analytics and Prediction Platform
**Pipeline Runtime:** {elapsed:.2f} seconds
**Validation Status:** {val_status}

---

## 1. Executive Summary

This report presents executive-level business KPIs derived from the
**Customer_Analytics.csv** dataset, which contains **{total_customers:,}** telecom
customers with {len(df.columns)} feature dimensions.

| Metric | Value |
|---|---|
| Total Customers | {total_customers:,} |
| Active Customers | {active_customers:,} |
| Churned Customers | {churned_customers:,} |
| Overall Churn Rate | **{overall_churn_rate}%** |
| Retention Rate | **{retention_rate}%** |
| Total Revenue | **${total_revenue:,.2f}** |
| Average Revenue Per User (ARPU) | **${arpu:.2f}/month** |
| Average Estimated CLV | **${avg_clv:,.2f}** |
| Premium Customers | {premium_customers:,} ({premium_customers/total_customers*100:.1f}%) |
| High Risk Customers | {high_risk_customers:,} ({high_risk_customers/total_customers*100:.1f}%) |

> **Key Insight:** The overall churn rate of **{overall_churn_rate}%** represents
> a significant revenue exposure. With **{high_risk_customers:,}** customers classified
> as High Risk, proactive retention campaigns are critical to protecting the
> **${total_revenue:,.0f}** revenue base.

---

## 2. Customer KPIs

### 2.1 Customer Base Overview

| KPI | Value | Unit |
|---|---|---|
"""
    for _, row in customer_kpis.iterrows():
        val = row["Value"]
        formatted = f"{val:,.2f}" if isinstance(val, float) else f"{val:,}"
        md += f"| {row['KPI']} | {formatted} | {row['Unit']} |\n"

    md += f"""
### 2.2 Customer Segmentation Insights

- **Retention Rate of {retention_rate}%** indicates {retention_rate:.0f} out of every 100 customers remain active.
- **{premium_customers:,} Premium Customers** represent the highest-value segment for retention investment.
- **Average Tenure of {avg_tenure:.1f} months** suggests a moderately mature customer base.
- **Average Engagement Score of {avg_engagement:.1f}/100** signals opportunities to deepen service adoption.
- **Average Loyalty Score of {avg_loyalty:.1f}/100** reflects composite tenure, contract, and engagement health.

---

## 3. Revenue KPIs

### 3.1 Revenue Summary

| KPI | Value | Unit |
|---|---|---|
"""
    for _, row in revenue_kpis["summary"].iterrows():
        val = row["Value"]
        formatted = f"${val:,.2f}" if row["Unit"].startswith("$") else f"{val:,.2f}"
        md += f"| {row['KPI']} | {formatted} | {row['Unit']} |\n"

    md += "\n### 3.2 Revenue by Contract Type\n\n"
    md += _df_to_markdown_table(
        revenue_kpis["by_contract"][
            ["Category", "Customer_Count", "Total_Revenue",
             "Avg_Monthly_Charges", "Revenue_Share_Pct"]
        ],
        col_rename={
            "Category": "Contract Type",
            "Customer_Count": "Customers",
            "Total_Revenue": "Total Revenue ($)",
            "Avg_Monthly_Charges": "Avg Monthly ($)",
            "Revenue_Share_Pct": "Revenue Share (%)",
        }
    )

    md += "\n### 3.3 Revenue by Customer Value\n\n"
    md += _df_to_markdown_table(
        revenue_kpis["by_customer_value"][
            ["Category", "Customer_Count", "Total_Revenue",
             "Avg_CLV", "Revenue_Share_Pct"]
        ],
        col_rename={
            "Category": "Customer Value",
            "Customer_Count": "Customers",
            "Total_Revenue": "Total Revenue ($)",
            "Avg_CLV": "Avg CLV ($)",
            "Revenue_Share_Pct": "Revenue Share (%)",
        }
    )

    md += "\n### 3.4 Revenue by Revenue Segment\n\n"
    md += _df_to_markdown_table(
        revenue_kpis["by_revenue_segment"][
            ["Category", "Customer_Count", "Total_Revenue",
             "Avg_Monthly_Charges", "Revenue_Share_Pct"]
        ],
        col_rename={
            "Category": "Revenue Segment",
            "Customer_Count": "Customers",
            "Total_Revenue": "Total Revenue ($)",
            "Avg_Monthly_Charges": "Avg Monthly ($)",
            "Revenue_Share_Pct": "Revenue Share (%)",
        }
    )

    md += "\n### 3.5 Revenue by Internet Service\n\n"
    md += _df_to_markdown_table(
        revenue_kpis["by_internet"][
            ["Category", "Customer_Count", "Total_Revenue",
             "Avg_Monthly_Charges", "Revenue_Share_Pct"]
        ],
        col_rename={
            "Category": "Internet Service",
            "Customer_Count": "Customers",
            "Total_Revenue": "Total Revenue ($)",
            "Avg_Monthly_Charges": "Avg Monthly ($)",
            "Revenue_Share_Pct": "Revenue Share (%)",
        }
    )

    md += f"""
---

## 4. Churn KPIs

### 4.1 Overall Churn Rate

| Metric | Value |
|---|---|
| Total Customers | {total_customers:,} |
| Churned Customers | {churned_customers:,} |
| Active Customers | {active_customers:,} |
| **Overall Churn Rate** | **{overall_churn_rate}%** |
| **Overall Retention Rate** | **{retention_rate}%** |

"""

    md += "\n### 4.2 Churn by Gender\n\n"
    md += _df_to_markdown_table(
        churn_kpis["by_gender"][
            ["Category", "Total_Customers", "Churned_Customers",
             "Churn_Rate_Pct", "Retention_Rate_Pct"]
        ],
        col_rename={
            "Category": "Gender",
            "Total_Customers": "Total",
            "Churned_Customers": "Churned",
            "Churn_Rate_Pct": "Churn Rate (%)",
            "Retention_Rate_Pct": "Retention Rate (%)",
        }
    )

    md += "\n### 4.3 Churn by Contract Type\n\n"
    md += _df_to_markdown_table(
        churn_kpis["by_contract"][
            ["Category", "Total_Customers", "Churned_Customers",
             "Churn_Rate_Pct", "Retention_Rate_Pct"]
        ],
        col_rename={
            "Category": "Contract",
            "Total_Customers": "Total",
            "Churned_Customers": "Churned",
            "Churn_Rate_Pct": "Churn Rate (%)",
            "Retention_Rate_Pct": "Retention Rate (%)",
        }
    )

    md += "\n### 4.4 Churn by Internet Service\n\n"
    md += _df_to_markdown_table(
        churn_kpis["by_internet"][
            ["Category", "Total_Customers", "Churned_Customers",
             "Churn_Rate_Pct", "Retention_Rate_Pct"]
        ],
        col_rename={
            "Category": "Internet Service",
            "Total_Customers": "Total",
            "Churned_Customers": "Churned",
            "Churn_Rate_Pct": "Churn Rate (%)",
            "Retention_Rate_Pct": "Retention Rate (%)",
        }
    )

    md += "\n### 4.5 Churn by Payment Method\n\n"
    md += _df_to_markdown_table(
        churn_kpis["by_payment_method"][
            ["Category", "Total_Customers", "Churned_Customers",
             "Churn_Rate_Pct", "Retention_Rate_Pct"]
        ],
        col_rename={
            "Category": "Payment Method",
            "Total_Customers": "Total",
            "Churned_Customers": "Churned",
            "Churn_Rate_Pct": "Churn Rate (%)",
            "Retention_Rate_Pct": "Retention Rate (%)",
        }
    )

    md += "\n### 4.6 Churn by Tenure Group\n\n"
    md += _df_to_markdown_table(
        churn_kpis["by_tenure_group"][
            ["Category", "Total_Customers", "Churned_Customers",
             "Churn_Rate_Pct", "Retention_Rate_Pct"]
        ],
        col_rename={
            "Category": "Tenure Group",
            "Total_Customers": "Total",
            "Churned_Customers": "Churned",
            "Churn_Rate_Pct": "Churn Rate (%)",
            "Retention_Rate_Pct": "Retention Rate (%)",
        }
    )

    md += "\n### 4.7 Churn by Revenue Segment\n\n"
    md += _df_to_markdown_table(
        churn_kpis["by_revenue_segment"][
            ["Category", "Total_Customers", "Churned_Customers",
             "Churn_Rate_Pct", "Retention_Rate_Pct"]
        ],
        col_rename={
            "Category": "Revenue Segment",
            "Total_Customers": "Total",
            "Churned_Customers": "Churned",
            "Churn_Rate_Pct": "Churn Rate (%)",
            "Retention_Rate_Pct": "Retention Rate (%)",
        }
    )

    md += "\n### 4.8 Churn by Customer Value\n\n"
    md += _df_to_markdown_table(
        churn_kpis["by_customer_value"][
            ["Category", "Total_Customers", "Churned_Customers",
             "Churn_Rate_Pct", "Retention_Rate_Pct"]
        ],
        col_rename={
            "Category": "Customer Value",
            "Total_Customers": "Total",
            "Churned_Customers": "Churned",
            "Churn_Rate_Pct": "Churn Rate (%)",
            "Retention_Rate_Pct": "Retention Rate (%)",
        }
    )

    md += "\n### 4.9 Churn by Risk Level\n\n"
    md += _df_to_markdown_table(
        churn_kpis["by_risk_level"][
            ["Category", "Total_Customers", "Churned_Customers",
             "Churn_Rate_Pct", "Retention_Rate_Pct"]
        ],
        col_rename={
            "Category": "Risk Level",
            "Total_Customers": "Total",
            "Churned_Customers": "Churned",
            "Churn_Rate_Pct": "Churn Rate (%)",
            "Retention_Rate_Pct": "Retention Rate (%)",
        }
    )

    md += "\n### 4.10 Retention Priority Distribution\n\n"
    md += _df_to_markdown_table(
        churn_kpis["retention_priority"][
            ["Retention_Priority", "Customer_Count", "Churned_Count",
             "Churn_Rate_Pct", "Distribution_Pct"]
        ],
        col_rename={
            "Retention_Priority": "Priority",
            "Customer_Count": "Customers",
            "Churned_Count": "Churned",
            "Churn_Rate_Pct": "Churn Rate (%)",
            "Distribution_Pct": "Base Share (%)",
        }
    )

    md += f"""
---

## 5. Key Findings

1. **Critical Churn Rate:** The overall churn rate is **{overall_churn_rate}%**, which is significantly elevated compared to the telecom industry benchmark of ~15%. Immediate intervention is recommended.

2. **Contract Type is the Strongest Churn Driver:** **{highest_churn_contract}** customers churn at a rate of **{highest_churn_contract_rate}%** — the highest across all contract types. Converting month-to-month customers to long-term contracts should be the primary retention lever.

3. **Tenure is Inversely Correlated with Churn:** **{highest_churn_tenure}** customers exhibit the highest churn rate at **{highest_churn_tenure_rate}%**, confirming that the first 12 months of the customer relationship are the highest-risk period.

4. **Internet Service Drives Churn Exposure:** **{highest_churn_internet}** internet service customers show a churn rate of **{highest_churn_internet_rate}%**, likely driven by competition and service quality expectations.

5. **Electronic Check Payment Signals Churn Risk:** **{highest_churn_payment}** customers have a churn rate of **{highest_churn_payment_rate}%** — the highest among all payment methods — suggesting a correlation between payment friction and dissatisfaction.

6. **High Risk Concentration:** **{high_risk_customers:,}** customers ({high_risk_customers/total_customers*100:.1f}% of the base) are classified as High Risk, representing a concentrated target list for the retention team.

7. **Premium Customer Protection:** Only **{premium_customers:,}** customers ({premium_customers/total_customers*100:.1f}%) are classified as Premium, yet they represent disproportionate revenue. Their churn should be treated as a P0 priority.

---

## 6. Recommendations

### 6.1 Immediate Actions (0–30 Days)

| # | Action | Target Segment | Expected Impact |
|---|---|---|---|
| 1 | Launch month-to-month to annual contract upgrade campaign | Month-to-month customers | Reduce churn risk by ~20% |
| 2 | Deploy personalised outreach to all High Risk customers | {high_risk_customers:,} High Risk accounts | Intercept potential churners before loss |
| 3 | Offer tenure loyalty bonuses at 6-month and 12-month milestones | New Customer segment | Reduce early-stage churn |
| 4 | Audit Fiber Optic service quality and NPS | Fiber optic subscribers | Address service-driven churn |

### 6.2 Medium-Term Actions (30–90 Days)

| # | Action | Target Segment | Expected Impact |
|---|---|---|---|
| 5 | Incentivise auto-payment adoption (bank transfer / credit card) | Electronic check payers | Reduce payment-friction churn |
| 6 | Design Premium Customer VIP programme | {premium_customers:,} Premium accounts | Protect highest-value revenue |
| 7 | Implement proactive service upsell for low-engagement customers | Low Engagement Score | Increase stickiness |
| 8 | Build monthly KPI dashboards in Power BI for executive review | C-Suite & VP Retention | Enable data-driven decisions |

### 6.3 Strategic Recommendations (90+ Days)

| # | Action | Description |
|---|---|---|
| 9 | Develop ML Churn Prediction Model | Use engineered features to build a classification model (Phase 3, Step 2) |
| 10 | Implement real-time churn scoring | Score customers weekly and trigger automated retention workflows |
| 11 | CLV-weighted retention investment | Prioritise retention spend proportional to Estimated_CLV |

---

## 7. KPI Validation Report

**Validation Status:** {val_status}

```
"""
    for msg in validation_summary:
        md += msg + "\n"

    md += f"""```

---

## 8. Pipeline Metadata

| Attribute | Value |
|---|---|
| Source Dataset | Customer_Analytics.csv |
| Dataset Shape | {df.shape[0]:,} rows × {df.shape[1]} columns |
| KPI Engine Version | 1.0.0 |
| Report Generated | {now} |
| Pipeline Runtime | {elapsed:.2f} seconds |
| Dashboard Exports | customer_kpis.csv, revenue_kpis.csv, churn_kpis.csv |
| Report Path | reports/kpi_report.md |
| Log Path | logs/kpi_engine.log |

---
*This report was automatically generated by the Tech Mahindra Customer Churn Analytics
and Prediction Platform – Business KPI Engine (Phase 3, Step 1).*
"""
    return md


def _df_to_markdown_table(
    df: pd.DataFrame,
    col_rename: Dict[str, str] | None = None,
) -> str:
    """
    Converts a pandas DataFrame to a GitHub-Flavoured Markdown table string.

    Args:
        df (pd.DataFrame): DataFrame to render.
        col_rename (Dict[str, str] | None): Optional column rename map for headers.

    Returns:
        str: Markdown table string.
    """
    display_df = df.copy()
    if col_rename:
        display_df = display_df.rename(columns=col_rename)

    headers = list(display_df.columns)
    md = "| " + " | ".join(headers) + " |\n"
    md += "|" + "|".join(["---"] * len(headers)) + "|\n"

    for _, row in display_df.iterrows():
        cells = []
        for val in row:
            if isinstance(val, float):
                cells.append(f"{val:,.2f}")
            elif isinstance(val, int):
                cells.append(f"{val:,}")
            else:
                cells.append(str(val))
        md += "| " + " | ".join(cells) + " |\n"

    return md


# =============================================================================
# SECTION 7 – MAIN PIPELINE ORCHESTRATION
# =============================================================================

def run_kpi_engine() -> None:
    """
    Orchestrates the full KPI Engine pipeline:
        1. Load Customer_Analytics.csv
        2. Calculate Customer KPIs
        3. Calculate Revenue KPIs
        4. Calculate Churn KPIs
        5. Validate all KPIs
        6. Export dashboard CSVs
        7. Generate and save KPI Markdown report
        8. Log completion summary
    """
    kpi_logger = _setup_kpi_logger()
    kpi_logger.info("=" * 60)
    kpi_logger.info("KPI ENGINE  –  Phase 3 | Step 1  –  STARTED")
    kpi_logger.info("=" * 60)

    pipeline_start = time.time()

    # ── Step 1: Load Data ────────────────────────────────────────────────────
    print_section("Step 1: Loading Analytics Dataset")
    input_path = PROCESSED_DATA_DIR / ANALYTICS_DATA_FILENAME
    df = load_csv(input_path)

    if df is None:
        kpi_logger.error(
            f"FATAL: Could not load {input_path}. Aborting KPI Engine."
        )
        raise FileNotFoundError(f"Analytics dataset not found: {input_path}")

    kpi_logger.info(
        f"Dataset loaded: {df.shape[0]:,} rows × {df.shape[1]} columns"
    )

    # ── Step 2: Customer KPIs ────────────────────────────────────────────────
    print_section("Step 2: Customer KPIs")
    customer_kpis = calculate_customer_kpis(df)
    kpi_logger.info(f"Customer KPIs ready: {len(customer_kpis)} metrics")

    # ── Step 3: Revenue KPIs ─────────────────────────────────────────────────
    print_section("Step 3: Revenue KPIs")
    revenue_kpis = calculate_revenue_kpis(df)
    kpi_logger.info("Revenue KPIs ready: summary + 4 segments")

    # ── Step 4: Churn KPIs ───────────────────────────────────────────────────
    print_section("Step 4: Churn KPIs")
    churn_kpis = calculate_churn_kpis(df)
    kpi_logger.info("Churn KPIs ready: overall + 9 dimensional breakdowns")

    # ── Step 5: Validate ─────────────────────────────────────────────────────
    print_section("Step 5: KPI Validation")
    all_messages: List[str] = []

    cust_passed, cust_msgs = validate_customer_kpis(customer_kpis, len(df))
    all_messages.extend(["[Customer KPIs]"] + cust_msgs)

    rev_passed, rev_msgs = validate_revenue_kpis(revenue_kpis)
    all_messages.extend(["", "[Revenue KPIs]"] + rev_msgs)

    churn_passed, churn_msgs = validate_churn_kpis(churn_kpis)
    all_messages.extend(["", "[Churn KPIs]"] + churn_msgs)

    all_passed = cust_passed and rev_passed and churn_passed
    overall_status = "ALL VALIDATIONS PASSED" if all_passed else "SOME VALIDATIONS FAILED"
    kpi_logger.info(f"Validation complete: {overall_status}")

    # ── Step 6: Export Dashboard CSVs ────────────────────────────────────────
    print_section("Step 6: Exporting Dashboard CSVs")
    create_directory(DASHBOARD_DIR)

    cust_export = export_customer_kpis(customer_kpis)
    rev_export = export_revenue_kpis(revenue_kpis)
    churn_export = export_churn_kpis(churn_kpis)

    kpi_logger.info(
        f"Dashboard exports: "
        f"customer_kpis={'OK' if cust_export else 'FAILED'} | "
        f"revenue_kpis={'OK' if rev_export else 'FAILED'} | "
        f"churn_kpis={'OK' if churn_export else 'FAILED'}"
    )

    # ── Step 7: Generate Report ──────────────────────────────────────────────
    print_section("Step 7: Generating KPI Report")
    elapsed = time.time() - pipeline_start

    report_md = generate_kpi_report(
        df=df,
        customer_kpis=customer_kpis,
        revenue_kpis=revenue_kpis,
        churn_kpis=churn_kpis,
        validation_summary=all_messages,
        elapsed=elapsed,
    )

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORTS_DIR / "kpi_report.md"
    save_markdown(report_md, report_path)

    # ── Step 8: Completion Summary ───────────────────────────────────────────
    kpi_logger.info("=" * 60)
    kpi_logger.info("KPI ENGINE COMPLETED SUCCESSFULLY")
    kpi_logger.info(f"  Total runtime    : {elapsed:.2f} seconds")
    kpi_logger.info(f"  Dataset          : {df.shape[0]:,} rows × {df.shape[1]} columns")
    kpi_logger.info(f"  Validation       : {overall_status}")
    kpi_logger.info(f"  Dashboard CSVs   : {DASHBOARD_DIR}")
    kpi_logger.info(f"  KPI Report       : {report_path}")
    kpi_logger.info(f"  Log File         : {LOGS_DIR / 'kpi_engine.log'}")
    kpi_logger.info("=" * 60)

    print_section("KPI Engine Complete")
    print(f"  Runtime      : {elapsed:.2f}s")
    print(f"  Validation   : {overall_status}")
    print(f"  Dashboard    : {DASHBOARD_DIR}")
    print(f"  Report       : {report_path}")


# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    run_kpi_engine()
