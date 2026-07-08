"""
Module  : 04_feature_engineering
Phase   : Phase 2 – Step 4
Description:
    Enterprise Feature Engineering Pipeline for the Customer Churn Analytics
    and Prediction Platform.

    Reads the cleaned telecom dataset, creates 15 business-driven engineered
    features, validates each one, exports the analytics-ready dataset, and
    produces a structured Markdown report.

    Every feature has an explicit business purpose grounded in telecom analytics.

Author  : Tech Mahindra – Senior Data Engineering / Telecom Analytics Team
Standard: PEP-8, type hints, modular functions, full logging, reuse of
          project utilities.
"""

import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Tuple

# ── Resolve project root so all absolute imports work regardless of CWD ──────
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np
import pandas as pd

from config.settings import (
    PROCESSED_DATA_DIR,
    CLEAN_DATA_FILENAME,
    ANALYTICS_DATA_FILENAME,
    REPORTS_DIR,
)
from src.utils.logger import get_logger
from src.utils.helpers import (
    load_csv,
    save_csv,
    save_markdown,
    create_directory,
    print_section,
)

# ── Module logger ─────────────────────────────────────────────────────────────
logger = get_logger(__name__)

# ── Service columns used across multiple features ─────────────────────────────
_SERVICE_COLS: list[str] = [
    "PhoneService",
    "MultipleLines",
    "InternetService",
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
]

# ── Contract length map ───────────────────────────────────────────────────────
_CONTRACT_MAP: dict[str, int] = {
    "Month-to-month": 1,
    "One year": 12,
    "Two year": 24,
}


# =============================================================================
# FEATURE 1 – TENURE_GROUP
# =============================================================================

def create_tenure_group(df: pd.DataFrame) -> pd.DataFrame:
    """
    Segments customers into lifecycle buckets based on months of tenure.

    Business Purpose:
        Customer lifecycle segmentation allows the marketing and retention
        teams to target new, growing, loyal, and premium customers with
        tailored offers.

    Rules:
        0–12  months  -> New Customer
        13–24 months  -> Growing Customer
        25–48 months  -> Loyal Customer
        49+   months  -> Premium Customer

    Args:
        df (pd.DataFrame): Working DataFrame.

    Returns:
        pd.DataFrame: DataFrame with added 'Tenure_Group' column.
    """
    bins = [-1, 12, 24, 48, df["tenure"].max() + 1]
    labels = ["New Customer", "Growing Customer", "Loyal Customer", "Premium Customer"]
    df["Tenure_Group"] = pd.cut(
        df["tenure"], bins=bins, labels=labels, right=True
    ).astype(str)
    logger.info("Feature created: Tenure_Group")
    return df


# =============================================================================
# FEATURE 2 – MONTHLY_CHARGE_CATEGORY
# =============================================================================

def create_monthly_charge_category(df: pd.DataFrame) -> pd.DataFrame:
    """
    Classifies customers into pricing tiers based on MonthlyCharges quartiles.

    Business Purpose:
        Pricing segmentation enables the product team to understand which
        price bands experience the highest churn and to design targeted
        discount or upsell strategies.

    Rules (data-driven via quartiles – no hardcoded thresholds):
        <= Q1        -> Low
        Q1 < x <= Q3 -> Medium
        > Q3         -> High

    Args:
        df (pd.DataFrame): Working DataFrame.

    Returns:
        pd.DataFrame: DataFrame with added 'Monthly_Charge_Category' column.
    """
    q1 = df["MonthlyCharges"].quantile(0.25)
    q3 = df["MonthlyCharges"].quantile(0.75)
    logger.info(f"MonthlyCharges quartiles – Q1: {q1:.2f}, Q3: {q3:.2f}")

    conditions = [
        df["MonthlyCharges"] <= q1,
        (df["MonthlyCharges"] > q1) & (df["MonthlyCharges"] <= q3),
        df["MonthlyCharges"] > q3,
    ]
    choices = ["Low", "Medium", "High"]
    df["Monthly_Charge_Category"] = np.select(conditions, choices, default="Medium")
    logger.info("Feature created: Monthly_Charge_Category")
    return df


# =============================================================================
# FEATURE 3 – CUSTOMER_VALUE
# =============================================================================

def create_customer_value(df: pd.DataFrame) -> pd.DataFrame:
    """
    Classifies customers by total revenue (TotalCharges) into value tiers.

    Business Purpose:
        Identifies which customers contribute the most revenue so that the
        Customer Success team can prioritise high-value retention efforts.

    Rules (data-driven via quartiles):
        <= Q1        -> Low Value
        Q1 < x <= Q3 -> Medium Value
        > Q3         -> High Value

    Args:
        df (pd.DataFrame): Working DataFrame.

    Returns:
        pd.DataFrame: DataFrame with added 'Customer_Value' column.
    """
    q1 = df["TotalCharges"].quantile(0.25)
    q3 = df["TotalCharges"].quantile(0.75)
    logger.info(f"TotalCharges quartiles – Q1: {q1:.2f}, Q3: {q3:.2f}")

    conditions = [
        df["TotalCharges"] <= q1,
        (df["TotalCharges"] > q1) & (df["TotalCharges"] <= q3),
        df["TotalCharges"] > q3,
    ]
    choices = ["Low Value", "Medium Value", "High Value"]
    df["Customer_Value"] = np.select(conditions, choices, default="Medium Value")
    logger.info("Feature created: Customer_Value")
    return df


# =============================================================================
# FEATURE 4 – SERVICE_COUNT
# =============================================================================

def create_service_count(df: pd.DataFrame) -> pd.DataFrame:
    """
    Counts the number of active telecom services per customer.

    Business Purpose:
        Customers subscribed to more services have higher engagement and are
        typically less likely to churn.  This metric is a key input for the
        engagement and loyalty scores.

    Logic:
        For binary columns (PhoneService, etc.)  : 'Yes' = 1, else 0.
        For InternetService                       : 'No' = 0, else 1.
        For addon columns (OnlineSecurity, etc.)  : 'Yes' = 1, else 0.

    Args:
        df (pd.DataFrame): Working DataFrame.

    Returns:
        pd.DataFrame: DataFrame with added 'Service_Count' column (int).
    """
    binary_cols = [
        "PhoneService",
        "OnlineSecurity",
        "OnlineBackup",
        "DeviceProtection",
        "TechSupport",
        "StreamingTV",
        "StreamingMovies",
    ]
    score = pd.Series(0, index=df.index)

    for col in binary_cols:
        if col in df.columns:
            score += (df[col] == "Yes").astype(int)

    # MultipleLines: 'Yes' counts as an extra line service
    if "MultipleLines" in df.columns:
        score += (df["MultipleLines"] == "Yes").astype(int)

    # InternetService: any non-'No' value counts as subscribed
    if "InternetService" in df.columns:
        score += (df["InternetService"] != "No").astype(int)

    df["Service_Count"] = score
    logger.info(
        f"Feature created: Service_Count "
        f"(range: {score.min()}–{score.max()}, mean: {score.mean():.2f})"
    )
    return df


# =============================================================================
# FEATURE 5 – CHURN_FLAG
# =============================================================================

def create_churn_flag(df: pd.DataFrame) -> pd.DataFrame:
    """
    Encodes the target variable 'Churn' as a binary integer flag.

    Business Purpose:
        Machine learning models require a numeric binary target.  This flag
        also enables arithmetic churn-rate calculations across segments.

    Rules:
        Yes -> 1
        No  -> 0

    Args:
        df (pd.DataFrame): Working DataFrame.

    Returns:
        pd.DataFrame: DataFrame with added 'Churn_Flag' column (int).
    """
    df["Churn_Flag"] = (df["Churn"] == "Yes").astype(int)
    churn_rate = df["Churn_Flag"].mean() * 100
    logger.info(
        f"Feature created: Churn_Flag (overall churn rate: {churn_rate:.2f}%)"
    )
    return df


# =============================================================================
# FEATURE 6 – REVENUE_SEGMENT
# =============================================================================

def create_revenue_segment(df: pd.DataFrame) -> pd.DataFrame:
    """
    Segments customers into revenue bands based on MonthlyCharges quantiles.

    Business Purpose:
        Revenue segmentation supports the Finance and Sales teams in
        identifying which revenue bands carry the highest churn exposure and
        profitability risk.

    Rules (data-driven via quantiles – 33rd and 66th percentile):
        <= p33         -> Low Revenue
        p33 < x <= p66 -> Medium Revenue
        > p66          -> High Revenue

    Args:
        df (pd.DataFrame): Working DataFrame.

    Returns:
        pd.DataFrame: DataFrame with added 'Revenue_Segment' column.
    """
    p33 = df["MonthlyCharges"].quantile(0.33)
    p66 = df["MonthlyCharges"].quantile(0.66)
    logger.info(f"MonthlyCharges quantiles – p33: {p33:.2f}, p66: {p66:.2f}")

    conditions = [
        df["MonthlyCharges"] <= p33,
        (df["MonthlyCharges"] > p33) & (df["MonthlyCharges"] <= p66),
        df["MonthlyCharges"] > p66,
    ]
    choices = ["Low Revenue", "Medium Revenue", "High Revenue"]
    df["Revenue_Segment"] = np.select(conditions, choices, default="Medium Revenue")
    logger.info("Feature created: Revenue_Segment")
    return df


# =============================================================================
# FEATURE 7 – CONTRACT_LENGTH
# =============================================================================

def create_contract_length(df: pd.DataFrame) -> pd.DataFrame:
    """
    Converts the categorical Contract column to a numeric duration in months.

    Business Purpose:
        A numeric contract length is required for predictive modelling and
        enables calculation of expected customer commitment periods.

    Mapping:
        Month-to-month -> 1
        One year       -> 12
        Two year       -> 24

    Args:
        df (pd.DataFrame): Working DataFrame.

    Returns:
        pd.DataFrame: DataFrame with added 'Contract_Length' column (int).
    """
    df["Contract_Length"] = df["Contract"].map(_CONTRACT_MAP).fillna(1).astype(int)
    logger.info(
        f"Feature created: Contract_Length "
        f"(distribution: {df['Contract_Length'].value_counts().to_dict()})"
    )
    return df


# =============================================================================
# FEATURE 8 – CUSTOMER_LIFECYCLE_STAGE
# =============================================================================

def create_customer_lifecycle_stage(df: pd.DataFrame) -> pd.DataFrame:
    """
    Assigns a qualitative lifecycle stage label based on tenure for reporting.

    Business Purpose:
        Business reports and executive dashboards require intuitive stage
        labels that communicate the customer relationship maturity to
        non-technical stakeholders.

    Rules:
        tenure  0–6  months -> New
        tenure  7–18 months -> Growing
        tenure 19–36 months -> Established
        tenure  37+  months -> Loyal

    Args:
        df (pd.DataFrame): Working DataFrame.

    Returns:
        pd.DataFrame: DataFrame with added 'Customer_Lifecycle_Stage' column.
    """
    conditions = [
        df["tenure"] <= 6,
        (df["tenure"] > 6) & (df["tenure"] <= 18),
        (df["tenure"] > 18) & (df["tenure"] <= 36),
        df["tenure"] > 36,
    ]
    choices = ["New", "Growing", "Established", "Loyal"]
    df["Customer_Lifecycle_Stage"] = np.select(
        conditions, choices, default="Growing"
    )
    logger.info("Feature created: Customer_Lifecycle_Stage")
    return df


# =============================================================================
# FEATURE 9 – ENGAGEMENT_SCORE
# =============================================================================

def create_engagement_score(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalises Service_Count to a 0–100 engagement score.

    Business Purpose:
        A standardised 0–100 score makes it easy to compare customer
        engagement across reports, dashboards, and predictive models without
        needing to know the raw service count scale.

    Formula:
        Engagement_Score = (Service_Count / max(Service_Count)) * 100

    Args:
        df (pd.DataFrame): Working DataFrame (must contain 'Service_Count').

    Returns:
        pd.DataFrame: DataFrame with added 'Engagement_Score' column (float,
        0–100, 2 decimal places).
    """
    max_services = df["Service_Count"].max()
    if max_services == 0:
        df["Engagement_Score"] = 0.0
    else:
        df["Engagement_Score"] = (
            (df["Service_Count"] / max_services) * 100
        ).round(2)
    logger.info(
        f"Feature created: Engagement_Score "
        f"(mean: {df['Engagement_Score'].mean():.2f}, "
        f"max: {df['Engagement_Score'].max():.2f})"
    )
    return df


# =============================================================================
# FEATURE 10 – LOYALTY_SCORE
# =============================================================================

def create_loyalty_score(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes a composite 0–100 loyalty score from tenure, contract length,
    and service engagement.

    Business Purpose:
        Loyalty scores allow the Customer Retention team to rank customers
        by their propensity to stay and to direct proactive outreach at
        low-scoring accounts before they churn.

    Formula (equal weights, each component normalised to [0, 1]):
        tenure_norm        = tenure / max(tenure)
        contract_norm      = Contract_Length / 24   (max = Two year)
        engagement_norm    = Engagement_Score / 100
        Loyalty_Score      = ((tenure_norm + contract_norm + engagement_norm)
                              / 3) * 100

    Args:
        df (pd.DataFrame): Working DataFrame (must contain 'Contract_Length'
        and 'Engagement_Score').

    Returns:
        pd.DataFrame: DataFrame with added 'Loyalty_Score' column (float,
        0–100, 2 decimal places).
    """
    max_tenure = df["tenure"].max() if df["tenure"].max() > 0 else 1
    tenure_norm = df["tenure"] / max_tenure
    contract_norm = df["Contract_Length"] / 24
    engagement_norm = df["Engagement_Score"] / 100

    df["Loyalty_Score"] = (
        ((tenure_norm + contract_norm + engagement_norm) / 3) * 100
    ).round(2)
    logger.info(
        f"Feature created: Loyalty_Score "
        f"(mean: {df['Loyalty_Score'].mean():.2f}, "
        f"range: {df['Loyalty_Score'].min():.2f}–{df['Loyalty_Score'].max():.2f})"
    )
    return df


# =============================================================================
# FEATURE 11 – PREMIUM_CUSTOMER
# =============================================================================

def create_premium_customer(df: pd.DataFrame) -> pd.DataFrame:
    """
    Boolean flag identifying customers in both the high-value and high-charge
    tiers — the most strategically important accounts.

    Business Purpose:
        Premium customer flags feed directly into executive dashboards,
        enabling leadership to instantly quantify the proportion of the
        customer base that contributes disproportionately to revenue.

    Rule:
        TRUE  if Customer_Value == 'High Value'
              AND Monthly_Charge_Category == 'High'
        FALSE otherwise

    Args:
        df (pd.DataFrame): Working DataFrame (must contain 'Customer_Value'
        and 'Monthly_Charge_Category').

    Returns:
        pd.DataFrame: DataFrame with added 'Premium_Customer' column (bool).
    """
    df["Premium_Customer"] = (
        (df["Customer_Value"] == "High Value")
        & (df["Monthly_Charge_Category"] == "High")
    )
    premium_count = df["Premium_Customer"].sum()
    logger.info(
        f"Feature created: Premium_Customer "
        f"({premium_count:,} premium customers = "
        f"{premium_count / len(df) * 100:.2f}% of base)"
    )
    return df


# =============================================================================
# FEATURE 12 – RETENTION_PRIORITY
# =============================================================================

def create_retention_priority(df: pd.DataFrame) -> pd.DataFrame:
    """
    Assigns a retention urgency label to each customer for use by the
    Customer Success team.

    Business Purpose:
        Prioritising limited retention resources at the highest-risk, highest-
        value customers maximises the ROI of every outreach campaign.

    Rules (evaluated in priority order):
        HIGH   : Month-to-month contract
                 AND High Monthly Charges
                 AND tenure < 12 months
        MEDIUM : Medium Value customers (Customer_Value == 'Medium Value')
        LOW    : All others

    Args:
        df (pd.DataFrame): Working DataFrame (must contain 'Customer_Value',
        'Monthly_Charge_Category').

    Returns:
        pd.DataFrame: DataFrame with added 'Retention_Priority' column.
    """
    high_mask = (
        (df["Contract"] == "Month-to-month")
        & (df["Monthly_Charge_Category"] == "High")
        & (df["tenure"] < 12)
    )
    medium_mask = df["Customer_Value"] == "Medium Value"

    conditions = [high_mask, (~high_mask) & medium_mask]
    choices = ["HIGH", "MEDIUM"]
    df["Retention_Priority"] = np.select(conditions, choices, default="LOW")

    dist = df["Retention_Priority"].value_counts().to_dict()
    logger.info(f"Feature created: Retention_Priority (distribution: {dist})")
    return df


# =============================================================================
# FEATURE 13 – ESTIMATED_CLV
# =============================================================================

def create_estimated_clv(df: pd.DataFrame) -> pd.DataFrame:
    """
    Estimates Customer Lifetime Value as the product of monthly spend and
    tenure duration.

    Business Purpose:
        CLV is the single most important financial metric in subscription
        businesses.  Even a simplified approximation allows the business to
        rank customers by expected long-term revenue and to justify the cost
        of retention investments.

    Formula:
        Estimated_CLV = MonthlyCharges * tenure

    Args:
        df (pd.DataFrame): Working DataFrame.

    Returns:
        pd.DataFrame: DataFrame with added 'Estimated_CLV' column (float,
        2 decimal places).
    """
    df["Estimated_CLV"] = (df["MonthlyCharges"] * df["tenure"]).round(2)
    logger.info(
        f"Feature created: Estimated_CLV "
        f"(mean: {df['Estimated_CLV'].mean():.2f}, "
        f"max: {df['Estimated_CLV'].max():.2f})"
    )
    return df


# =============================================================================
# FEATURE 14 – CHURN_RISK_SCORE
# =============================================================================

def create_churn_risk_score(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes a rule-based churn risk score (0–100) from known churn drivers.

    Business Purpose:
        Provides a fast, interpretable risk indicator that does not require
        a trained ML model, making it immediately usable by business analysts
        and operations teams.

    Scoring logic (raw points summed, then normalised to 0–100):
        +3  Month-to-month contract
        +2  Monthly Charges in top quartile (High)
        +3  tenure < 12 months
        +1  No TechSupport (subscribed to internet but no support)
        +1  No OnlineSecurity (subscribed to internet but no security)

    Args:
        df (pd.DataFrame): Working DataFrame (must contain
        'Monthly_Charge_Category').

    Returns:
        pd.DataFrame: DataFrame with added 'Churn_Risk_Score' column (float,
        0–100, 2 decimal places).
    """
    raw = pd.Series(0.0, index=df.index)

    # Contract risk
    raw += (df["Contract"] == "Month-to-month").astype(int) * 3

    # Pricing pressure
    raw += (df["Monthly_Charge_Category"] == "High").astype(int) * 2

    # Low tenure (vulnerable early-stage customers)
    raw += (df["tenure"] < 12).astype(int) * 3

    # No tech support among internet subscribers
    internet_sub = df["InternetService"] != "No"
    raw += (internet_sub & (df["TechSupport"] == "No")).astype(int) * 1

    # No online security among internet subscribers
    raw += (internet_sub & (df["OnlineSecurity"] == "No")).astype(int) * 1

    max_raw = 10.0  # sum of all possible points
    df["Churn_Risk_Score"] = ((raw / max_raw) * 100).round(2)
    logger.info(
        f"Feature created: Churn_Risk_Score "
        f"(mean: {df['Churn_Risk_Score'].mean():.2f}, "
        f"max: {df['Churn_Risk_Score'].max():.2f})"
    )
    return df


# =============================================================================
# FEATURE 15 – CHURN_RISK_LEVEL
# =============================================================================

def create_churn_risk_level(df: pd.DataFrame) -> pd.DataFrame:
    """
    Converts the continuous Churn_Risk_Score into a three-tier ordinal label
    for management dashboards and operational workflows.

    Business Purpose:
        Raw scores are hard to act on.  A 'High Risk / Medium Risk / Low Risk'
        label allows contact-centre agents and managers to triage customer
        accounts instantly.

    Thresholds (percentile-agnostic, business-defined):
        0–39  -> Low Risk
        40–69 -> Medium Risk
        70–100 -> High Risk

    Args:
        df (pd.DataFrame): Working DataFrame (must contain
        'Churn_Risk_Score').

    Returns:
        pd.DataFrame: DataFrame with added 'Churn_Risk_Level' column.
    """
    conditions = [
        df["Churn_Risk_Score"] < 40,
        (df["Churn_Risk_Score"] >= 40) & (df["Churn_Risk_Score"] < 70),
        df["Churn_Risk_Score"] >= 70,
    ]
    choices = ["Low Risk", "Medium Risk", "High Risk"]
    df["Churn_Risk_Level"] = np.select(conditions, choices, default="Medium Risk")

    dist = df["Churn_Risk_Level"].value_counts().to_dict()
    logger.info(f"Feature created: Churn_Risk_Level (distribution: {dist})")
    return df


# =============================================================================
# VALIDATION
# =============================================================================

# Features that must have non-null values after engineering
_ENGINEERED_FEATURES: list[str] = [
    "Tenure_Group",
    "Monthly_Charge_Category",
    "Customer_Value",
    "Service_Count",
    "Churn_Flag",
    "Revenue_Segment",
    "Contract_Length",
    "Customer_Lifecycle_Stage",
    "Engagement_Score",
    "Loyalty_Score",
    "Premium_Customer",
    "Retention_Priority",
    "Estimated_CLV",
    "Churn_Risk_Score",
    "Churn_Risk_Level",
]


def validate_features(df: pd.DataFrame) -> Tuple[bool, list[str]]:
    """
    Validates every engineered feature for nulls, dtype correctness, and
    reasonable value ranges.

    Args:
        df (pd.DataFrame): DataFrame containing all engineered features.

    Returns:
        Tuple[bool, list[str]]: (all_passed, list of validation messages).
    """
    print_section("Feature Validation")
    messages: list[str] = []
    all_passed = True

    for feat in _ENGINEERED_FEATURES:
        if feat not in df.columns:
            msg = f"MISSING: '{feat}' column not found."
            logger.error(msg)
            messages.append(msg)
            all_passed = False
            continue

        null_count = int(df[feat].isnull().sum())
        dtype = str(df[feat].dtype)

        if null_count > 0:
            msg = f"FAIL  '{feat}': {null_count} null values detected."
            logger.warning(msg)
            messages.append(msg)
            all_passed = False
        else:
            msg = f"PASS  '{feat}': dtype={dtype}, nulls=0"
            logger.info(msg)
            messages.append(msg)

    # Range checks for numeric features
    numeric_ranges: dict[str, tuple] = {
        "Service_Count": (0, 9),
        "Churn_Flag": (0, 1),
        "Contract_Length": (1, 24),
        "Engagement_Score": (0.0, 100.0),
        "Loyalty_Score": (0.0, 100.0),
        "Churn_Risk_Score": (0.0, 100.0),
        "Estimated_CLV": (0.0, float("inf")),
    }

    for feat, (lo, hi) in numeric_ranges.items():
        if feat not in df.columns:
            continue
        out_of_range = ((df[feat] < lo) | (df[feat] > hi)).sum()
        if out_of_range > 0:
            msg = (
                f"RANGE FAIL  '{feat}': {out_of_range} values outside "
                f"[{lo}, {hi}]."
            )
            logger.warning(msg)
            messages.append(msg)
            all_passed = False
        else:
            msg = f"RANGE PASS  '{feat}': all values in [{lo}, {hi}]"
            logger.info(msg)
            messages.append(msg)

    overall = "ALL VALIDATIONS PASSED" if all_passed else "SOME VALIDATIONS FAILED – review log"
    logger.info(overall)
    messages.append(f"\nOverall: {overall}")
    return all_passed, messages


# =============================================================================
# REPORT GENERATION
# =============================================================================

def _feature_table_row(
    name: str, purpose: str, logic: str, dtype: str
) -> str:
    """Helper that renders one Markdown table row for the feature catalogue."""
    return f"| **{name}** | {purpose} | {logic} | `{dtype}` |"


def generate_report(
    df: pd.DataFrame,
    validation_messages: list[str],
    elapsed: float,
) -> str:
    """
    Builds the full Markdown feature engineering report string.

    Args:
        df (pd.DataFrame): The final analytics DataFrame.
        validation_messages (list[str]): Output from validate_features().
        elapsed (float): Pipeline wall-clock time in seconds.

    Returns:
        str: Complete Markdown report content.
    """
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    original_cols = 21
    engineered_cols = len(_ENGINEERED_FEATURES)
    total_cols = len(df.columns)

    # ── Executive Summary ────────────────────────────────────────────────────
    md = "# Feature Engineering Report\n\n"
    md += "## Executive Summary\n\n"
    md += (
        f"| Metric | Value |\n"
        f"|---|---|\n"
        f"| **Run Date** | {now} |\n"
        f"| **Elapsed Time** | {elapsed:.2f} seconds |\n"
        f"| **Input File** | `data/processed/Customer_Clean.csv` |\n"
        f"| **Output File** | `data/processed/Customer_Analytics.csv` |\n"
        f"| **Dataset Rows** | {df.shape[0]:,} |\n"
        f"| **Original Columns** | {original_cols} |\n"
        f"| **Engineered Features** | {engineered_cols} |\n"
        f"| **Total Columns** | {total_cols} |\n\n"
    )

    # ── Feature Catalogue ────────────────────────────────────────────────────
    md += "## Feature Catalogue\n\n"
    md += "| Feature | Business Purpose | Creation Logic | Data Type |\n"
    md += "|---|---|---|---|\n"

    catalogue = [
        ("Tenure_Group", "Customer lifecycle segmentation",
         "Bins: 0-12=New, 13-24=Growing, 25-48=Loyal, 49+=Premium",
         str(df["Tenure_Group"].dtype)),
        ("Monthly_Charge_Category", "Pricing segmentation",
         "Quartile split: Q1=Low, Q1-Q3=Medium, >Q3=High",
         str(df["Monthly_Charge_Category"].dtype)),
        ("Customer_Value", "Revenue contribution tier",
         "TotalCharges quartile split: Low / Medium / High Value",
         str(df["Customer_Value"].dtype)),
        ("Service_Count", "Customer engagement depth",
         "Sum of active subscribed services (0-9)",
         str(df["Service_Count"].dtype)),
        ("Churn_Flag", "ML binary target variable",
         "Churn Yes=1 / No=0",
         str(df["Churn_Flag"].dtype)),
        ("Revenue_Segment", "Revenue band classification",
         "MonthlyCharges p33/p66 quantile split",
         str(df["Revenue_Segment"].dtype)),
        ("Contract_Length", "Numeric contract commitment",
         "Month-to-month=1, One year=12, Two year=24",
         str(df["Contract_Length"].dtype)),
        ("Customer_Lifecycle_Stage", "Intuitive lifecycle label",
         "Tenure bins: 0-6=New, 7-18=Growing, 19-36=Established, 37+=Loyal",
         str(df["Customer_Lifecycle_Stage"].dtype)),
        ("Engagement_Score", "Normalised engagement metric",
         "(Service_Count / max) * 100, range 0-100",
         str(df["Engagement_Score"].dtype)),
        ("Loyalty_Score", "Composite retention indicator",
         "Weighted average of tenure, contract, engagement, range 0-100",
         str(df["Loyalty_Score"].dtype)),
        ("Premium_Customer", "Executive high-value flag",
         "Customer_Value=High AND Monthly_Charge_Category=High",
         str(df["Premium_Customer"].dtype)),
        ("Retention_Priority", "Operational retention urgency",
         "HIGH: MTM + High Charges + Tenure<12; MEDIUM: Medium Value; else LOW",
         str(df["Retention_Priority"].dtype)),
        ("Estimated_CLV", "Simplified lifetime value estimate",
         "MonthlyCharges * tenure",
         str(df["Estimated_CLV"].dtype)),
        ("Churn_Risk_Score", "Rule-based risk score",
         "Weighted sum of contract/charge/tenure/service risk factors, 0-100",
         str(df["Churn_Risk_Score"].dtype)),
        ("Churn_Risk_Level", "Operational risk tier label",
         "Score<40=Low Risk, 40-69=Medium Risk, 70+=High Risk",
         str(df["Churn_Risk_Level"].dtype)),
    ]

    for row in catalogue:
        md += _feature_table_row(*row) + "\n"

    # ── Validation Results ────────────────────────────────────────────────────
    md += "\n## Validation Results\n\n"
    md += "```\n"
    md += "\n".join(validation_messages)
    md += "\n```\n\n"

    # ── Sample Output ─────────────────────────────────────────────────────────
    md += "## Sample Output (First 5 Rows – Engineered Columns)\n\n"
    sample = df[_ENGINEERED_FEATURES].head(5)
    md += sample.to_markdown(index=False) + "\n\n"

    # ── Feature Distribution Summary ─────────────────────────────────────────
    md += "## Feature Distribution Summary\n\n"

    categorical_features = [
        "Tenure_Group", "Monthly_Charge_Category", "Customer_Value",
        "Revenue_Segment", "Customer_Lifecycle_Stage",
        "Retention_Priority", "Churn_Risk_Level",
    ]

    for feat in categorical_features:
        if feat in df.columns:
            dist = (
                df[feat]
                .value_counts()
                .reset_index()
                .rename(columns={"index": feat, "count": "Count"})
            )
            dist.columns = [feat, "Count"]
            dist["Percentage"] = (dist["Count"] / len(df) * 100).round(2)
            md += f"### {feat}\n\n"
            md += dist.to_markdown(index=False) + "\n\n"

    # ── Business Benefits ────────────────────────────────────────────────────
    md += "## Business Benefits\n\n"
    md += (
        "- **Retention Teams**: `Retention_Priority` and `Churn_Risk_Level` "
        "immediately identify accounts requiring urgent outreach.\n"
        "- **Finance / Revenue**: `Revenue_Segment`, `Customer_Value`, and "
        "`Estimated_CLV` enable revenue-at-risk quantification.\n"
        "- **Product Teams**: `Service_Count` and `Engagement_Score` highlight "
        "upsell opportunities among low-engagement customers.\n"
        "- **Executive Dashboards**: `Premium_Customer`, `Tenure_Group`, and "
        "`Churn_Risk_Level` provide board-level KPI inputs.\n"
        "- **Machine Learning**: `Churn_Flag`, `Churn_Risk_Score`, "
        "`Loyalty_Score`, and `Engagement_Score` serve as both targets "
        "and high-signal features for churn prediction models.\n\n"
    )

    # ── Recommendations ──────────────────────────────────────────────────────
    md += "## Recommendations\n\n"
    md += (
        "- Refine `Churn_Risk_Score` thresholds using model-derived feature "
        "importances from Phase 3 ML models.\n"
        "- Enrich `Estimated_CLV` with actual contract end dates and discount "
        "adjustments when CRM data becomes available.\n"
        "- Revisit `Loyalty_Score` weights quarterly as business strategy "
        "evolves.\n"
        "- Use `Retention_Priority = HIGH` as the seed list for the next "
        "proactive outreach campaign.\n"
    )

    return md


# =============================================================================
# MAIN PIPELINE
# =============================================================================

def main() -> None:
    """
    Orchestrates all 15 feature engineering steps, validates outputs, exports
    the analytics dataset, and generates the Markdown report.
    """
    t_start = time.time()

    logger.info("=" * 60)
    logger.info("  PHASE 2 – STEP 4 | Enterprise Feature Engineering")
    logger.info("=" * 60)

    # ── Load cleaned data ─────────────────────────────────────────────────────
    print_section("Loading Cleaned Dataset")
    clean_path = PROCESSED_DATA_DIR / CLEAN_DATA_FILENAME
    df = load_csv(clean_path)
    if df is None:
        logger.error("Pipeline aborted: cleaned dataset could not be loaded.")
        sys.exit(1)

    logger.info(
        f"Loaded: {df.shape[0]:,} rows x {df.shape[1]} columns from "
        f"'{CLEAN_DATA_FILENAME}'"
    )

    # ── Feature creation (in dependency order) ────────────────────────────────
    print_section("Creating Engineered Features")

    df = create_tenure_group(df)                  # Feature  1
    df = create_monthly_charge_category(df)       # Feature  2
    df = create_customer_value(df)                # Feature  3
    df = create_service_count(df)                 # Feature  4
    df = create_churn_flag(df)                    # Feature  5
    df = create_revenue_segment(df)               # Feature  6
    df = create_contract_length(df)               # Feature  7 (dep for 10)
    df = create_customer_lifecycle_stage(df)      # Feature  8
    df = create_engagement_score(df)              # Feature  9 (dep for 10)
    df = create_loyalty_score(df)                 # Feature 10 (dep on 7, 9)
    df = create_premium_customer(df)              # Feature 11 (dep on 3, 2)
    df = create_retention_priority(df)            # Feature 12 (dep on 3, 2)
    df = create_estimated_clv(df)                 # Feature 13
    df = create_churn_risk_score(df)              # Feature 14 (dep on 2)
    df = create_churn_risk_level(df)              # Feature 15 (dep on 14)

    logger.info(f"All 15 features created.  Total columns: {len(df.columns)}")

    # ── Validate ──────────────────────────────────────────────────────────────
    all_passed, val_messages = validate_features(df)

    # ── Export analytics dataset ──────────────────────────────────────────────
    print_section("Exporting Customer_Analytics.csv")
    create_directory(PROCESSED_DATA_DIR)
    analytics_path = PROCESSED_DATA_DIR / ANALYTICS_DATA_FILENAME
    export_ok = save_csv(df, analytics_path, index=False)

    if export_ok:
        size_kb = round(analytics_path.stat().st_size / 1024, 2)
        logger.info(
            f"Exported: {analytics_path.name} | "
            f"{df.shape[0]:,} rows x {df.shape[1]} columns | {size_kb} KB"
        )
    else:
        logger.error("Export failed. See log for details.")

    # ── Generate and save report ──────────────────────────────────────────────
    print_section("Generating Feature Engineering Report")
    elapsed = round(time.time() - t_start, 2)
    report_md = generate_report(df, val_messages, elapsed)

    create_directory(REPORTS_DIR)
    report_path = REPORTS_DIR / "feature_engineering_report.md"
    save_markdown(report_md, report_path)
    logger.info(f"Report saved: {report_path}")

    # ── Done ──────────────────────────────────────────────────────────────────
    logger.info("=" * 60)
    logger.info(
        f"  Feature Engineering Pipeline completed in {elapsed:.2f}s | "
        f"Validation: {'PASSED' if all_passed else 'WARNINGS – review log'}"
    )
    logger.info("=" * 60)
    print(
        f"\n[OK] Pipeline complete ({elapsed:.2f}s).  "
        f"{'All validations passed.' if all_passed else 'Check log for validation warnings.'}"
    )


if __name__ == "__main__":
    main()
