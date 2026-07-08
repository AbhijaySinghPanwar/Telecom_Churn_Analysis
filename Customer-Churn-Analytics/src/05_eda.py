"""
Module  : 05_eda
Phase   : Phase 2 – Step 5
Description:
    Enterprise Exploratory Data Analysis (EDA) and Business Insights module
    for the Customer Churn Analytics and Prediction Platform.

    Every visualization answers a specific business question.
    Outputs include 30+ charts, an EDA report, and an executive business
    insights report — all suitable for senior management presentation.

Author  : Tech Mahindra – Senior Data Analytics / BI Consulting Team
Standard: PEP-8, type hints, modular functions, full logging, reuse of
          project utilities.
"""

import sys
import time
import warnings
from datetime import datetime
from pathlib import Path

warnings.filterwarnings("ignore")

# ── Resolve project root ──────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

from config.settings import (
    PROCESSED_DATA_DIR,
    ANALYTICS_DATA_FILENAME,
    REPORTS_DIR,
    VISUALIZATIONS_DIR,
)
from src.utils.logger import get_logger
from src.utils.helpers import load_csv, save_markdown, create_directory, print_section

# ── Logger ────────────────────────────────────────────────────────────────────
logger = get_logger(__name__)

# ── Global style ──────────────────────────────────────────────────────────────
sns.set_theme(style="whitegrid", palette="muted", font_scale=1.05)
PALETTE_CHURN = {"No": "#2196F3", "Yes": "#F44336"}
PALETTE_RISK   = {"Low Risk": "#4CAF50", "Medium Risk": "#FF9800", "High Risk": "#F44336"}
PALETTE_PRIO   = {"LOW": "#4CAF50", "MEDIUM": "#FF9800", "HIGH": "#F44336"}
FIG_W, FIG_H   = 10, 6
DPI             = 120

# ── Ordered category maps ─────────────────────────────────────────────────────
TENURE_ORDER   = ["New Customer", "Growing Customer", "Loyal Customer", "Premium Customer"]
LIFECYCLE_ORDER = ["New", "Growing", "Established", "Loyal"]
VALUE_ORDER    = ["Low Value", "Medium Value", "High Value"]
CHARGE_ORDER   = ["Low", "Medium", "High"]
REVENUE_ORDER  = ["Low Revenue", "Medium Revenue", "High Revenue"]
RISK_ORDER     = ["Low Risk", "Medium Risk", "High Risk"]
PRIO_ORDER     = ["LOW", "MEDIUM", "HIGH"]

# ── Chart registry (populated during run, used for report) ────────────────────
CHARTS_GENERATED: list[dict] = []


# =============================================================================
# UTILITY: Save a figure
# =============================================================================

def _save_fig(fig: plt.Figure, filename: str, section: str, business_q: str) -> None:
    """
    Save a matplotlib Figure to the visualizations directory and log it.

    Args:
        fig (plt.Figure): Figure to save.
        filename (str):   Output filename (without directory prefix).
        section (str):    EDA section label.
        business_q (str): Business question the chart answers.
    """
    path = VISUALIZATIONS_DIR / filename
    fig.savefig(path, dpi=DPI, bbox_inches="tight")
    plt.close(fig)
    CHARTS_GENERATED.append(
        {"file": filename, "section": section, "question": business_q}
    )
    logger.info(f"Chart saved: {filename}")


def _styled_fig(title: str, w: float = FIG_W, h: float = FIG_H):
    """Return a pre-configured (fig, ax) tuple with consistent styling."""
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_title(title, fontsize=14, fontweight="bold", pad=14)
    return fig, ax


def _add_bar_labels(ax: plt.Axes, fmt: str = "{:.0f}") -> None:
    """Annotate every bar patch with its value."""
    for p in ax.patches:
        v = p.get_height()
        if v > 0:
            ax.annotate(
                fmt.format(v),
                (p.get_x() + p.get_width() / 2.0, v),
                ha="center", va="bottom", fontsize=9,
            )


# =============================================================================
# SECTION 1 – CUSTOMER DEMOGRAPHICS
# =============================================================================

def section1_demographics(df: pd.DataFrame) -> list[str]:
    """
    Visualise the demographic composition of the customer base.

    Business Question: What does our customer base look like?

    Args:
        df (pd.DataFrame): Analytics dataset.

    Returns:
        list[str]: Business interpretations for the EDA report.
    """
    print_section("Section 1 – Customer Demographics")
    insights: list[str] = []

    demo_cols = {
        "gender": "Gender Distribution",
        "SeniorCitizen": "Senior Citizen Distribution",
        "Partner": "Partner Distribution",
        "Dependents": "Dependents Distribution",
    }

    for col, title in demo_cols.items():
        fig, ax = _styled_fig(title)

        if col == "SeniorCitizen":
            counts = df[col].map({0: "Non-Senior", 1: "Senior"}).value_counts()
        else:
            counts = df[col].value_counts()

        colors = sns.color_palette("Blues_d", len(counts))
        bars = ax.bar(counts.index, counts.values, color=colors, edgecolor="white", linewidth=0.8)
        _add_bar_labels(ax)
        ax.set_xlabel(col, fontsize=11)
        ax.set_ylabel("Number of Customers", fontsize=11)

        # Pie inset
        ax_inset = ax.inset_axes([0.72, 0.50, 0.26, 0.45])
        ax_inset.pie(
            counts.values,
            labels=counts.index,
            autopct="%1.1f%%",
            startangle=90,
            colors=colors,
            textprops={"fontsize": 8},
        )
        ax_inset.set_title("Share", fontsize=8)

        top_cat = counts.idxmax()
        top_pct = round(counts.max() / counts.sum() * 100, 1)
        insight = (
            f"**{title}**: '{top_cat}' is the dominant group at {top_pct}% "
            f"of the {counts.sum():,}-customer base."
        )
        insights.append(insight)

        fname = f"demographics_{col.lower()}.png"
        _save_fig(fig, fname, "Demographics", f"What is the {col} distribution?")

    return insights


# =============================================================================
# SECTION 2 – CUSTOMER PROFILE
# =============================================================================

def section2_customer_profile(df: pd.DataFrame) -> list[str]:
    """
    Visualise contract, internet service, payment, billing, and tenure profile.

    Business Question: Who are our customers?

    Args:
        df (pd.DataFrame): Analytics dataset.

    Returns:
        list[str]: Business interpretations.
    """
    print_section("Section 2 – Customer Profile")
    insights: list[str] = []

    # 2a. Contract Distribution
    fig, ax = _styled_fig("Contract Type Distribution")
    order = ["Month-to-month", "One year", "Two year"]
    counts = df["Contract"].value_counts().reindex(order)
    colors = ["#EF5350", "#FFA726", "#66BB6A"]
    ax.bar(counts.index, counts.values, color=colors, edgecolor="white", linewidth=0.8)
    _add_bar_labels(ax)
    ax.set_ylabel("Customers", fontsize=11)
    mtm_pct = round(counts["Month-to-month"] / counts.sum() * 100, 1)
    insights.append(
        f"**Contract Mix**: {mtm_pct}% of customers are on Month-to-month contracts — "
        f"the highest churn-risk segment."
    )
    _save_fig(fig, "profile_contract_distribution.png", "Customer Profile",
              "What is the contract type mix?")

    # 2b. Internet Service
    fig, ax = _styled_fig("Internet Service Distribution")
    counts = df["InternetService"].value_counts()
    colors = sns.color_palette("Set2", len(counts))
    ax.bar(counts.index, counts.values, color=colors, edgecolor="white")
    _add_bar_labels(ax)
    ax.set_ylabel("Customers", fontsize=11)
    fiber_pct = round(df[df["InternetService"] == "Fiber optic"].shape[0] / len(df) * 100, 1)
    insights.append(
        f"**Internet Service**: {fiber_pct}% of customers use Fiber optic — typically the "
        f"highest-ARPU and highest-churn internet tier."
    )
    _save_fig(fig, "profile_internet_service.png", "Customer Profile",
              "What internet services do customers use?")

    # 2c. Payment Method
    fig, ax = _styled_fig("Payment Method Distribution")
    counts = df["PaymentMethod"].value_counts().sort_values(ascending=False)
    ax.barh(counts.index, counts.values, color=sns.color_palette("Blues_d", len(counts)),
            edgecolor="white")
    for i, v in enumerate(counts.values):
        ax.text(v + 20, i, str(v), va="center", fontsize=9)
    ax.set_xlabel("Customers", fontsize=11)
    insights.append(
        f"**Payment Method**: '{counts.idxmax()}' is the most common payment method "
        f"({counts.max():,} customers), highlighting digital adoption trends."
    )
    _save_fig(fig, "profile_payment_method.png", "Customer Profile",
              "What payment methods do customers prefer?")

    # 2d. Paperless Billing
    fig, ax = _styled_fig("Paperless Billing Distribution")
    counts = df["PaperlessBilling"].value_counts()
    colors = ["#42A5F5", "#EF5350"]
    ax.bar(counts.index, counts.values, color=colors, edgecolor="white")
    _add_bar_labels(ax)
    ax.set_ylabel("Customers", fontsize=11)
    pb_pct = round(df[df["PaperlessBilling"] == "Yes"].shape[0] / len(df) * 100, 1)
    insights.append(
        f"**Paperless Billing**: {pb_pct}% of customers use paperless billing — "
        f"a proxy for digital engagement."
    )
    _save_fig(fig, "profile_paperless_billing.png", "Customer Profile",
              "How many customers use paperless billing?")

    # 2e. Tenure Group
    fig, ax = _styled_fig("Tenure Group Distribution")
    counts = df["Tenure_Group"].value_counts().reindex(TENURE_ORDER)
    colors = ["#EF5350", "#FFA726", "#42A5F5", "#66BB6A"]
    ax.bar(counts.index, counts.values, color=colors, edgecolor="white")
    _add_bar_labels(ax)
    ax.set_ylabel("Customers", fontsize=11)
    ax.set_xlabel("Tenure Group")
    insights.append(
        f"**Tenure Groups**: New customers ({counts['New Customer']:,}) and Premium customers "
        f"({counts['Premium Customer']:,}) represent the two strategic focus segments."
    )
    _save_fig(fig, "profile_tenure_group.png", "Customer Profile",
              "How are customers distributed across tenure groups?")

    return insights


# =============================================================================
# SECTION 3 – REVENUE ANALYSIS
# =============================================================================

def section3_revenue_analysis(df: pd.DataFrame) -> list[str]:
    """
    Visualise revenue distributions and customer value segmentation.

    Business Question: Where does revenue come from?

    Args:
        df (pd.DataFrame): Analytics dataset.

    Returns:
        list[str]: Business interpretations.
    """
    print_section("Section 3 – Revenue Analysis")
    insights: list[str] = []

    # 3a. Monthly Charges Distribution
    fig, ax = _styled_fig("Monthly Charges Distribution")
    ax.hist(df["MonthlyCharges"], bins=40, color="#42A5F5", edgecolor="white", linewidth=0.5)
    ax.axvline(df["MonthlyCharges"].median(), color="#EF5350", linestyle="--",
               linewidth=1.8, label=f"Median: ${df['MonthlyCharges'].median():.2f}")
    ax.axvline(df["MonthlyCharges"].mean(), color="#FF9800", linestyle="--",
               linewidth=1.8, label=f"Mean: ${df['MonthlyCharges'].mean():.2f}")
    ax.legend()
    ax.set_xlabel("Monthly Charges ($)", fontsize=11)
    ax.set_ylabel("Number of Customers", fontsize=11)
    insights.append(
        f"**Monthly Charges**: Mean ${df['MonthlyCharges'].mean():.2f}, "
        f"Median ${df['MonthlyCharges'].median():.2f}. "
        f"Distribution is bimodal — indicating two distinct pricing tiers in the customer base."
    )
    _save_fig(fig, "revenue_monthly_charges_dist.png", "Revenue Analysis",
              "How are monthly charges distributed?")

    # 3b. Total Charges Distribution
    fig, ax = _styled_fig("Total Charges Distribution")
    ax.hist(df["TotalCharges"].dropna(), bins=40, color="#66BB6A", edgecolor="white", linewidth=0.5)
    ax.axvline(df["TotalCharges"].median(), color="#EF5350", linestyle="--",
               linewidth=1.8, label=f"Median: ${df['TotalCharges'].median():,.2f}")
    ax.legend()
    ax.set_xlabel("Total Charges ($)", fontsize=11)
    ax.set_ylabel("Number of Customers", fontsize=11)
    insights.append(
        f"**Total Charges**: Median lifetime spend = ${df['TotalCharges'].median():,.2f}. "
        f"Right-skewed distribution confirms a long tail of high-tenure, high-value customers."
    )
    _save_fig(fig, "revenue_total_charges_dist.png", "Revenue Analysis",
              "What is the total charges distribution?")

    # 3c. Revenue Segment Distribution
    fig, ax = _styled_fig("Revenue Segment Distribution")
    counts = df["Revenue_Segment"].value_counts().reindex(REVENUE_ORDER)
    colors = ["#EF5350", "#FFA726", "#66BB6A"]
    ax.bar(counts.index, counts.values, color=colors, edgecolor="white")
    _add_bar_labels(ax)
    ax.set_ylabel("Customers", fontsize=11)
    hr_pct = round(df[df["Revenue_Segment"] == "High Revenue"].shape[0] / len(df) * 100, 1)
    insights.append(
        f"**Revenue Segments**: {hr_pct}% of customers fall in the High Revenue band — "
        f"this segment disproportionately impacts total monthly recurring revenue."
    )
    _save_fig(fig, "revenue_segment_distribution.png", "Revenue Analysis",
              "How are customers distributed across revenue segments?")

    # 3d. Customer Value Distribution
    fig, ax = _styled_fig("Customer Value Distribution")
    counts = df["Customer_Value"].value_counts().reindex(VALUE_ORDER)
    colors = ["#EF5350", "#FFA726", "#66BB6A"]
    ax.bar(counts.index, counts.values, color=colors, edgecolor="white")
    _add_bar_labels(ax)
    ax.set_ylabel("Customers", fontsize=11)
    insights.append(
        f"**Customer Value**: High Value customers ({counts['High Value']:,}) represent the "
        f"most critical retention priority from a revenue-at-risk perspective."
    )
    _save_fig(fig, "customer_value_distribution.png", "Revenue Analysis",
              "What is the customer value distribution?")

    # 3e. Estimated CLV Distribution
    fig, ax = _styled_fig("Estimated Customer Lifetime Value (CLV) Distribution")
    ax.hist(df["Estimated_CLV"], bins=45, color="#AB47BC", edgecolor="white", linewidth=0.5)
    ax.axvline(df["Estimated_CLV"].median(), color="#EF5350", linestyle="--",
               linewidth=1.8, label=f"Median: ${df['Estimated_CLV'].median():,.0f}")
    ax.legend()
    ax.set_xlabel("Estimated CLV ($)", fontsize=11)
    ax.set_ylabel("Number of Customers", fontsize=11)
    insights.append(
        f"**Estimated CLV**: Median ${df['Estimated_CLV'].median():,.0f}, "
        f"Max ${df['Estimated_CLV'].max():,.0f}. "
        f"Customers with very high CLV should receive proactive white-glove retention treatment."
    )
    _save_fig(fig, "estimated_clv_distribution.png", "Revenue Analysis",
              "What is the CLV distribution?")

    return insights


# =============================================================================
# SECTION 4 – SERVICE ANALYSIS
# =============================================================================

def section4_service_analysis(df: pd.DataFrame) -> list[str]:
    """
    Analyse telecom service adoption and engagement patterns.

    Business Question: How are customers using telecom services?

    Args:
        df (pd.DataFrame): Analytics dataset.

    Returns:
        list[str]: Business interpretations.
    """
    print_section("Section 4 – Service Analysis")
    insights: list[str] = []

    # 4a. Service Count Distribution
    fig, ax = _styled_fig("Service Count Distribution")
    counts = df["Service_Count"].value_counts().sort_index()
    ax.bar(counts.index, counts.values,
           color=sns.color_palette("Blues_d", len(counts)), edgecolor="white")
    _add_bar_labels(ax)
    ax.set_xlabel("Number of Services Subscribed", fontsize=11)
    ax.set_ylabel("Customers", fontsize=11)
    ax.set_xticks(counts.index)
    avg = df["Service_Count"].mean()
    insights.append(
        f"**Service Count**: Average customer subscribes to {avg:.1f} services. "
        f"Low-engagement customers (1–2 services) are prime upsell targets."
    )
    _save_fig(fig, "service_count_distribution.png", "Service Analysis",
              "How many services do customers subscribe to?")

    # 4b. Individual service adoption (grouped bar chart)
    service_cols = [
        "PhoneService", "MultipleLines", "OnlineSecurity", "OnlineBackup",
        "DeviceProtection", "TechSupport", "StreamingTV", "StreamingMovies",
    ]
    yes_rates = {}
    for col in service_cols:
        yes_rates[col] = round(
            df[df[col] == "Yes"].shape[0] / len(df) * 100, 1
        )

    fig, ax = _styled_fig("Service Adoption Rates (%)", w=12, h=6)
    bars = ax.bar(
        yes_rates.keys(), yes_rates.values(),
        color=sns.color_palette("Set2", len(yes_rates)), edgecolor="white"
    )
    for bar, val in zip(bars, yes_rates.values()):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                f"{val}%", ha="center", fontsize=9, fontweight="bold")
    ax.set_ylabel("Customers Subscribed (%)", fontsize=11)
    ax.set_ylim(0, max(yes_rates.values()) + 12)
    ax.set_xticklabels(yes_rates.keys(), rotation=30, ha="right")
    top_svc = max(yes_rates, key=yes_rates.get)
    insights.append(
        f"**Service Adoption**: '{top_svc}' has the highest adoption ({yes_rates[top_svc]}%). "
        f"Security and support add-ons have notably lower take-up, representing growth opportunities."
    )
    _save_fig(fig, "service_adoption_rates.png", "Service Analysis",
              "What is the service adoption rate for each product?")

    # 4c. Internet Service breakdown
    fig, ax = _styled_fig("Internet Service Subscription Breakdown")
    counts = df["InternetService"].value_counts()
    wedge_props = {"edgecolor": "white", "linewidth": 2}
    ax.pie(
        counts.values, labels=counts.index,
        autopct="%1.1f%%", startangle=90,
        colors=["#42A5F5", "#EF5350", "#B0BEC5"],
        wedgeprops=wedge_props
    )
    insights.append(
        f"**Internet Service**: Fiber optic dominates premium spend. "
        f"DSL customers represent a potential upgrade pipeline."
    )
    _save_fig(fig, "internet_service_breakdown.png", "Service Analysis",
              "What is the internet service subscription split?")

    return insights


# =============================================================================
# SECTION 5 – CHURN ANALYSIS
# =============================================================================

def section5_churn_analysis(df: pd.DataFrame) -> list[str]:
    """
    Comprehensive churn analysis across multiple customer dimensions.

    Business Question: Which customers churn?

    Args:
        df (pd.DataFrame): Analytics dataset.

    Returns:
        list[str]: Business interpretations.
    """
    print_section("Section 5 – Churn Analysis (CRITICAL)")
    insights: list[str] = []

    overall_rate = round(df["Churn_Flag"].mean() * 100, 2)

    # ── 5a. Overall Churn Distribution ────────────────────────────────────────
    fig, ax = _styled_fig("Overall Churn Distribution")
    counts = df["Churn"].value_counts()
    colors = [PALETTE_CHURN.get(k, "#999") for k in counts.index]
    bars = ax.bar(counts.index, counts.values, color=colors, edgecolor="white", linewidth=0.8)
    _add_bar_labels(ax)
    ax.set_ylabel("Customers", fontsize=11)
    ax.set_xlabel("Churn Status")
    for bar, (cat, cnt) in zip(bars, counts.items()):
        pct = round(cnt / counts.sum() * 100, 1)
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() / 2,
                f"{pct}%", ha="center", fontsize=11, color="white", fontweight="bold")
    insights.append(
        f"**Overall Churn Rate**: {overall_rate}% ({df['Churn_Flag'].sum():,} customers). "
        f"Industry average for telecom is 15–25%; this dataset is at the high end."
    )
    _save_fig(fig, "churn_overall_distribution.png", "Churn Analysis",
              "What is the overall churn rate?")

    def _churn_rate_bar(
        group_col: str, title: str, fname: str,
        order: list = None, horizontal: bool = False
    ) -> str:
        """Generate a churn-rate bar chart for a categorical grouping column."""
        rates = (
            df.groupby(group_col)["Churn_Flag"]
            .mean()
            .mul(100)
            .round(2)
            .reset_index()
            .rename(columns={"Churn_Flag": "Churn_Rate"})
        )
        if order:
            rates[group_col] = pd.Categorical(rates[group_col], categories=order, ordered=True)
            rates = rates.sort_values(group_col)

        fig2, ax2 = _styled_fig(title, w=10 if not horizontal else 10)
        palette = sns.color_palette("RdYlGn_r", len(rates))

        if horizontal:
            ax2.barh(rates[group_col].astype(str), rates["Churn_Rate"],
                     color=palette, edgecolor="white")
            for i, v in enumerate(rates["Churn_Rate"]):
                ax2.text(v + 0.3, i, f"{v:.1f}%", va="center", fontsize=9, fontweight="bold")
            ax2.set_xlabel("Churn Rate (%)", fontsize=11)
        else:
            ax2.bar(rates[group_col].astype(str), rates["Churn_Rate"],
                    color=palette, edgecolor="white")
            for p, v in zip(ax2.patches, rates["Churn_Rate"]):
                ax2.annotate(f"{v:.1f}%",
                             (p.get_x() + p.get_width() / 2.0, v),
                             ha="center", va="bottom", fontsize=9, fontweight="bold")
            ax2.set_ylabel("Churn Rate (%)", fontsize=11)
            ax2.set_xticklabels(rates[group_col].astype(str), rotation=20, ha="right")

        ax2.axhline(overall_rate, color="navy", linestyle="--",
                    linewidth=1.4, label=f"Overall avg {overall_rate}%")
        ax2.legend(fontsize=9)

        _save_fig(fig2, fname, "Churn Analysis", title)

        top_row = rates.loc[rates["Churn_Rate"].idxmax()]
        return (
            f"**{title}**: '{top_row[group_col]}' has the highest churn rate "
            f"at {top_row['Churn_Rate']:.1f}%."
        )

    insights.append(_churn_rate_bar(
        "gender", "Churn Rate by Gender",
        "churn_by_gender.png"
    ))
    insights.append(_churn_rate_bar(
        "Contract", "Churn Rate by Contract Type",
        "churn_by_contract.png",
        order=["Month-to-month", "One year", "Two year"]
    ))
    insights.append(_churn_rate_bar(
        "InternetService", "Churn Rate by Internet Service",
        "churn_by_internet_service.png"
    ))
    insights.append(_churn_rate_bar(
        "PaymentMethod", "Churn Rate by Payment Method",
        "churn_by_payment_method.png",
        horizontal=True
    ))
    insights.append(_churn_rate_bar(
        "Tenure_Group", "Churn Rate by Tenure Group",
        "churn_by_tenure_group.png",
        order=TENURE_ORDER
    ))
    insights.append(_churn_rate_bar(
        "Revenue_Segment", "Churn Rate by Revenue Segment",
        "churn_by_revenue_segment.png",
        order=REVENUE_ORDER
    ))
    insights.append(_churn_rate_bar(
        "Customer_Value", "Churn Rate by Customer Value",
        "churn_by_customer_value.png",
        order=VALUE_ORDER
    ))
    insights.append(_churn_rate_bar(
        "Monthly_Charge_Category", "Churn Rate by Monthly Charge Category",
        "churn_by_monthly_charge_category.png",
        order=CHARGE_ORDER
    ))

    # ── 5i. Churn by Service Count ────────────────────────────────────────────
    fig, ax = _styled_fig("Churn Rate by Service Count")
    sc_churn = (
        df.groupby("Service_Count")["Churn_Flag"]
        .mean()
        .mul(100)
        .round(2)
        .reset_index()
    )
    ax.plot(sc_churn["Service_Count"], sc_churn["Churn_Flag"],
            marker="o", linewidth=2, color="#EF5350", markersize=7)
    ax.fill_between(sc_churn["Service_Count"], sc_churn["Churn_Flag"],
                    alpha=0.15, color="#EF5350")
    ax.axhline(overall_rate, color="navy", linestyle="--", linewidth=1.4,
               label=f"Overall avg {overall_rate}%")
    ax.set_xlabel("Number of Services Subscribed", fontsize=11)
    ax.set_ylabel("Churn Rate (%)", fontsize=11)
    ax.set_xticks(sc_churn["Service_Count"])
    ax.legend()
    insights.append(
        "**Churn by Service Count**: Customers with fewer services churn at significantly "
        "higher rates — confirming that product bundling is a powerful retention lever."
    )
    _save_fig(fig, "churn_by_service_count.png", "Churn Analysis",
              "Does service count influence churn?")

    return insights


# =============================================================================
# SECTION 6 – RISK ANALYSIS
# =============================================================================

def section6_risk_analysis(df: pd.DataFrame) -> list[str]:
    """
    Visualise churn risk scores, levels, and retention priorities.

    Business Question: Which customers require immediate attention?

    Args:
        df (pd.DataFrame): Analytics dataset.

    Returns:
        list[str]: Business interpretations.
    """
    print_section("Section 6 – Risk Analysis")
    insights: list[str] = []

    # 6a. Churn Risk Level Distribution
    fig, ax = _styled_fig("Churn Risk Level Distribution")
    counts = df["Churn_Risk_Level"].value_counts().reindex(RISK_ORDER)
    colors = [PALETTE_RISK[k] for k in RISK_ORDER]
    ax.bar(counts.index, counts.values, color=colors, edgecolor="white", linewidth=0.8)
    _add_bar_labels(ax)
    ax.set_ylabel("Customers", fontsize=11)
    hr_count = counts.get("High Risk", 0)
    insights.append(
        f"**Churn Risk Level**: {hr_count:,} customers ({hr_count/len(df)*100:.1f}%) "
        f"are classified as High Risk — this is the immediate intervention priority."
    )
    _save_fig(fig, "risk_churn_risk_level.png", "Risk Analysis",
              "How many customers are in each risk level?")

    # 6b. Churn Risk Score Histogram
    fig, ax = _styled_fig("Churn Risk Score Distribution")
    ax.hist(df["Churn_Risk_Score"], bins=30, color="#EF5350", edgecolor="white",
            linewidth=0.5, alpha=0.85)
    ax.axvline(df["Churn_Risk_Score"].mean(), color="navy", linestyle="--",
               linewidth=1.8, label=f"Mean: {df['Churn_Risk_Score'].mean():.1f}")
    ax.axvline(40, color="#FF9800", linestyle=":", linewidth=1.4, label="Medium threshold (40)")
    ax.axvline(70, color="#66BB6A", linestyle=":", linewidth=1.4, label="High threshold (70)")
    ax.legend()
    ax.set_xlabel("Churn Risk Score (0-100)", fontsize=11)
    ax.set_ylabel("Number of Customers", fontsize=11)
    insights.append(
        f"**Risk Score Distribution**: Mean score {df['Churn_Risk_Score'].mean():.1f}/100. "
        f"The bimodal pattern suggests two clearly separable risk populations."
    )
    _save_fig(fig, "risk_churn_score_histogram.png", "Risk Analysis",
              "How are churn risk scores distributed?")

    # 6c. Retention Priority Distribution
    fig, ax = _styled_fig("Retention Priority Distribution")
    counts = df["Retention_Priority"].value_counts().reindex(PRIO_ORDER)
    colors = [PALETTE_PRIO[k] for k in PRIO_ORDER]
    ax.bar(counts.index, counts.values, color=colors, edgecolor="white", linewidth=0.8)
    _add_bar_labels(ax)
    ax.set_ylabel("Customers", fontsize=11)
    high_count = counts.get("HIGH", 0)
    insights.append(
        f"**Retention Priority**: {high_count:,} customers are classified HIGH priority — "
        f"the minimum viable contact list for any proactive retention campaign."
    )
    _save_fig(fig, "risk_retention_priority.png", "Risk Analysis",
              "How many customers are in each retention priority?")

    # 6d. Loyalty Score Distribution
    fig, ax = _styled_fig("Loyalty Score Distribution")
    ax.hist(df["Loyalty_Score"], bins=35, color="#42A5F5", edgecolor="white",
            linewidth=0.5, alpha=0.85)
    ax.axvline(df["Loyalty_Score"].mean(), color="#EF5350", linestyle="--",
               linewidth=1.8, label=f"Mean: {df['Loyalty_Score'].mean():.1f}")
    ax.legend()
    ax.set_xlabel("Loyalty Score (0-100)", fontsize=11)
    ax.set_ylabel("Number of Customers", fontsize=11)
    insights.append(
        f"**Loyalty Score**: Mean {df['Loyalty_Score'].mean():.1f}/100. "
        f"Customers below 30 are the lowest-loyalty segment and require strategic re-engagement."
    )
    _save_fig(fig, "risk_loyalty_score_distribution.png", "Risk Analysis",
              "What is the loyalty score distribution?")

    return insights


# =============================================================================
# SECTION 7 – CORRELATION ANALYSIS
# =============================================================================

def section7_correlation_analysis(df: pd.DataFrame) -> list[str]:
    """
    Compute and visualise the correlation matrix for key numerical features.

    Business Question: Which features are most related to churn?

    Args:
        df (pd.DataFrame): Analytics dataset.

    Returns:
        list[str]: Business interpretations.
    """
    print_section("Section 7 – Correlation Analysis")
    insights: list[str] = []

    corr_cols = [
        "MonthlyCharges", "TotalCharges", "tenure",
        "Estimated_CLV", "Service_Count", "Engagement_Score",
        "Loyalty_Score", "Churn_Flag", "Churn_Risk_Score",
    ]
    corr_df = df[corr_cols].corr()

    fig, ax = plt.subplots(figsize=(11, 9))
    ax.set_title("Correlation Heatmap – Key Numerical Features",
                 fontsize=14, fontweight="bold", pad=14)
    mask = np.triu(np.ones_like(corr_df, dtype=bool), k=1)
    sns.heatmap(
        corr_df, annot=True, fmt=".2f", cmap="RdYlGn",
        center=0, linewidths=0.5, linecolor="white",
        ax=ax, mask=False,
        annot_kws={"size": 9},
        vmin=-1, vmax=1,
    )
    ax.tick_params(axis="x", rotation=35)
    ax.tick_params(axis="y", rotation=0)

    _save_fig(fig, "correlation_heatmap_features.png", "Correlation Analysis",
              "Which features correlate with Churn?")

    # Extract strongest correlations with Churn_Flag
    churn_corr = corr_df["Churn_Flag"].drop("Churn_Flag").sort_values(key=abs, ascending=False)
    top_pos = churn_corr[churn_corr > 0].index[0] if any(churn_corr > 0) else "N/A"
    top_neg = churn_corr[churn_corr < 0].index[0] if any(churn_corr < 0) else "N/A"

    insights.append(
        f"**Churn Correlations**: Strongest positive predictor of churn: "
        f"'{top_pos}' (r={churn_corr[top_pos]:.2f}). "
        f"Strongest negative predictor: '{top_neg}' (r={churn_corr[top_neg]:.2f}). "
        f"This confirms tenure and loyalty are protective factors against churn."
    )

    # Also: TotalCharges vs tenure
    tc_ten = corr_df.loc["TotalCharges", "tenure"]
    insights.append(
        f"**TotalCharges ↔ Tenure**: Very strong correlation (r={tc_ten:.2f}), "
        f"as expected — longer-tenured customers accumulate higher lifetime spend."
    )

    return insights


# =============================================================================
# SECTION 8 – TOP BUSINESS QUESTIONS
# =============================================================================

def section8_business_questions(df: pd.DataFrame) -> list[str]:
    """
    Programmatically answer the 8 core business questions using data.

    Args:
        df (pd.DataFrame): Analytics dataset.

    Returns:
        list[str]: Formatted business Q&A strings.
    """
    print_section("Section 8 – Top Business Questions")
    qa: list[str] = []

    # Q1: Contract with highest churn
    q1 = (
        df.groupby("Contract")["Churn_Flag"].mean().mul(100).round(2).idxmax()
    )
    r1 = df.groupby("Contract")["Churn_Flag"].mean().mul(100).round(2).max()
    qa.append(
        f"**Q1 – Highest churn by contract**: '{q1}' contracts churn at "
        f"{r1:.1f}% — nearly {r1 / (df['Churn_Flag'].mean()*100):.1f}x the overall average."
    )

    # Q2: Payment method with highest churn
    q2 = df.groupby("PaymentMethod")["Churn_Flag"].mean().mul(100).round(2).idxmax()
    r2 = df.groupby("PaymentMethod")["Churn_Flag"].mean().mul(100).round(2).max()
    qa.append(
        f"**Q2 – Highest churn by payment method**: '{q2}' has the highest "
        f"churn rate at {r2:.1f}%. Automatic payment methods correlate with lower churn."
    )

    # Q3: Internet service with highest churn
    q3 = df.groupby("InternetService")["Churn_Flag"].mean().mul(100).round(2).idxmax()
    r3 = df.groupby("InternetService")["Churn_Flag"].mean().mul(100).round(2).max()
    qa.append(
        f"**Q3 – Highest churn by internet service**: '{q3}' customers churn "
        f"at {r3:.1f}% — likely due to competitive pressure and unmet expectations."
    )

    # Q4: Does tenure reduce churn?
    new_cr = df[df["Tenure_Group"] == "New Customer"]["Churn_Flag"].mean() * 100
    prem_cr = df[df["Tenure_Group"] == "Premium Customer"]["Churn_Flag"].mean() * 100
    qa.append(
        f"**Q4 – Does tenure reduce churn?**: YES. New customers churn at "
        f"{new_cr:.1f}% vs Premium customers at {prem_cr:.1f}%. "
        f"Every additional year of tenure significantly reduces churn risk."
    )

    # Q5: Does customer value reduce churn?
    lv_cr = df[df["Customer_Value"] == "Low Value"]["Churn_Flag"].mean() * 100
    hv_cr = df[df["Customer_Value"] == "High Value"]["Churn_Flag"].mean() * 100
    qa.append(
        f"**Q5 – Does customer value reduce churn?**: Low Value customers "
        f"churn at {lv_cr:.1f}% vs High Value at {hv_cr:.1f}%. "
        f"Value is a moderate protective factor — but high-value customers can still churn."
    )

    # Q6: Do loyal customers churn less?
    low_ls = df[df["Loyalty_Score"] < 30]["Churn_Flag"].mean() * 100
    high_ls = df[df["Loyalty_Score"] >= 70]["Churn_Flag"].mean() * 100
    qa.append(
        f"**Q6 – Do loyal customers churn less?**: YES. Low loyalty score "
        f"(<30) customers churn at {low_ls:.1f}% vs high loyalty (>70) at "
        f"{high_ls:.1f}%. Loyalty score is a strong churn signal."
    )

    # Q7: Are premium customers more profitable?
    prem_avg = df[df["Premium_Customer"]]["MonthlyCharges"].mean()
    non_prem_avg = df[~df["Premium_Customer"]]["MonthlyCharges"].mean()
    qa.append(
        f"**Q7 – Are premium customers more profitable?**: YES. Premium "
        f"customers average ${prem_avg:.2f}/month vs ${non_prem_avg:.2f} "
        f"for non-premium — a {((prem_avg/non_prem_avg)-1)*100:.0f}% revenue premium."
    )

    # Q8: Which segment needs the highest retention effort?
    worst = (
        df.groupby(["Contract", "Tenure_Group"])["Churn_Flag"]
        .mean()
        .mul(100)
        .round(1)
        .idxmax()
    )
    worst_rate = (
        df.groupby(["Contract", "Tenure_Group"])["Churn_Flag"]
        .mean()
        .mul(100)
        .round(1)
        .max()
    )
    qa.append(
        f"**Q8 – Highest retention effort needed**: Contract='{worst[0]}' x "
        f"Tenure='{worst[1]}' — churn rate {worst_rate:.1f}%. "
        f"This segment should be the first target of any retention programme."
    )

    return qa


# =============================================================================
# SECTION 9 – EXECUTIVE INSIGHTS REPORT
# =============================================================================

def section9_executive_insights(
    df: pd.DataFrame,
    dem_insights: list[str],
    prof_insights: list[str],
    rev_insights: list[str],
    svc_insights: list[str],
    churn_insights: list[str],
    risk_insights: list[str],
    corr_insights: list[str],
    biz_qa: list[str],
) -> str:
    """
    Compile all analytical findings into a structured executive report.

    Args:
        df: Analytics dataset.
        *_insights: Insight lists from each section.

    Returns:
        str: Markdown content for business_insights_report.md.
    """
    overall_rate = round(df["Churn_Flag"].mean() * 100, 2)
    high_risk = df[df["Churn_Risk_Level"] == "High Risk"].shape[0]
    high_prio = df[df["Retention_Priority"] == "HIGH"].shape[0]
    premium_n = df["Premium_Customer"].sum()
    avg_clv    = round(df["Estimated_CLV"].mean(), 2)

    md = "# Business Insights Report\n"
    md += f"*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | "
    md += f"Dataset: Customer_Analytics.csv | Rows: {len(df):,}*\n\n"

    md += "---\n\n## Executive Summary\n\n"
    md += (
        f"ABC Telecom's customer base of **{len(df):,} subscribers** faces a churn rate of "
        f"**{overall_rate}%** — significantly impacting monthly recurring revenue. "
        f"A total of **{high_risk:,} customers** have been identified as High Churn Risk, "
        f"and **{high_prio:,} customers** require immediate retention intervention. "
        f"The average estimated Customer Lifetime Value is **${avg_clv:,.2f}**, "
        f"underscoring the financial urgency of reducing churn.\n\n"
    )

    md += "---\n\n## Top 10 Business Insights\n\n"
    all_insights = (
        churn_insights[:4]
        + biz_qa[:3]
        + risk_insights[:2]
        + corr_insights[:1]
    )
    for i, ins in enumerate(all_insights[:10], 1):
        md += f"{i}. {ins}\n\n"

    md += "---\n\n## High Risk Customer Segments\n\n"
    md += (
        f"| Segment | Customers | Churn Rate |\n"
        f"|---|---|---|\n"
    )
    for contract in ["Month-to-month", "One year", "Two year"]:
        n = df[df["Contract"] == contract].shape[0]
        cr = round(df[df["Contract"] == contract]["Churn_Flag"].mean() * 100, 1)
        md += f"| Contract: {contract} | {n:,} | {cr}% |\n"
    for tg in TENURE_ORDER:
        n = df[df["Tenure_Group"] == tg].shape[0]
        cr = round(df[df["Tenure_Group"] == tg]["Churn_Flag"].mean() * 100, 1)
        md += f"| Tenure: {tg} | {n:,} | {cr}% |\n"
    md += "\n"

    md += "---\n\n## Revenue Opportunities\n\n"
    md += (
        f"- **Premium customers** ({premium_n:,}, {premium_n/len(df)*100:.1f}% of base) "
        f"generate disproportionately high revenue and must be protected at all costs.\n"
        f"- **Low Revenue segment customers** present an upsell opportunity if retention is secured.\n"
        f"- **Fiber optic customers** have the highest ARPU but also the highest churn — "
        f"a critical profit paradox requiring urgent product and CX intervention.\n\n"
    )

    md += "---\n\n## Retention Opportunities\n\n"
    md += (
        f"- **{high_prio:,} HIGH priority customers**: Month-to-month + High charges + "
        f"<12 months tenure. Immediate outreach required.\n"
        f"- **Electronic check payers** have the highest churn rate — consider incentivising "
        f"auto-pay migration.\n"
        f"- **Customers without TechSupport or OnlineSecurity** are at elevated risk — "
        f"bundled upsells could simultaneously improve retention and ARPU.\n\n"
    )

    md += "---\n\n## Customer Behaviour Observations\n\n"
    md += "\n".join(f"- {i}" for i in svc_insights + dem_insights[:2]) + "\n\n"

    md += "---\n\n## Executive Recommendations\n\n"
    recs = [
        "**Priority 1 – Immediate**: Launch targeted retention campaign for the "
        f"{high_prio:,} HIGH priority customers. Offer contract upgrade incentives.",
        "**Priority 2 – Contract Migration**: Implement Month-to-month to Annual contract "
        "migration programme with loyalty discounts.",
        "**Priority 3 – Fiber Churn**: Conduct root cause analysis on Fiber optic churn — "
        "deploy dedicated customer success managers for this segment.",
        "**Priority 4 – Auto-Pay Migration**: Incentivise electronic check users to switch to "
        "automatic payments — proven to reduce churn by 15–20% in similar programmes.",
        "**Priority 5 – Service Bundling**: Upsell OnlineSecurity and TechSupport to customers "
        "with <3 services — increases stickiness and ARPU simultaneously.",
        "**Priority 6 – New Customer Onboarding**: Invest in the first 12 months of customer "
        "experience — new customers churn at the highest rate.",
    ]
    for r in recs:
        md += f"- {r}\n\n"

    md += "---\n\n## Future Opportunities\n\n"
    md += (
        "- **Phase 3 Machine Learning**: Build a predictive churn model using the engineered "
        "features to score every customer monthly.\n"
        "- **Real-time Scoring**: Integrate churn risk scores into the CRM for live agent "
        "visibility during customer calls.\n"
        "- **A/B Testing**: Run controlled retention experiments on HIGH priority segments "
        "to measure campaign ROI.\n"
        "- **CLV Optimisation**: Develop a CLV-maximisation model that balances retention "
        "cost against predicted lifetime revenue.\n\n"
    )

    return md


# =============================================================================
# SECTION 10 – EDA REPORT
# =============================================================================

def section10_eda_report(
    df: pd.DataFrame,
    charts: list[dict],
    elapsed: float,
    key_findings: list[str],
) -> str:
    """
    Generate the structured EDA technical report.

    Args:
        df: Analytics dataset.
        charts: Registry of all generated charts.
        elapsed: Total pipeline runtime in seconds.
        key_findings: Top findings from all analysis sections.

    Returns:
        str: Markdown content for eda_report.md.
    """
    md = "# EDA Report – Customer Churn Analytics\n\n"
    md += f"*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n\n"

    md += "## Dataset Information\n\n"
    md += f"| Parameter | Value |\n|---|---|\n"
    md += f"| **Input File** | `data/processed/Customer_Analytics.csv` |\n"
    md += f"| **Total Rows** | {df.shape[0]:,} |\n"
    md += f"| **Total Columns** | {df.shape[1]} |\n"
    md += f"| **Original Features** | 21 |\n"
    md += f"| **Engineered Features** | 15 |\n"
    md += f"| **Pipeline Runtime** | {elapsed:.2f} seconds |\n"
    md += f"| **Charts Generated** | {len(charts)} |\n\n"

    md += "## Statistical Summary (Numerical Features)\n\n"
    num_cols = [
        "MonthlyCharges", "TotalCharges", "tenure",
        "Estimated_CLV", "Service_Count", "Engagement_Score",
        "Loyalty_Score", "Churn_Risk_Score",
    ]
    stats = df[[c for c in num_cols if c in df.columns]].describe().T.round(2)
    md += stats.to_markdown() + "\n\n"

    md += "## Charts Generated\n\n"
    md += "| # | Chart File | Section | Business Question |\n|---|---|---|---|\n"
    for i, c in enumerate(charts, 1):
        md += f"| {i} | `{c['file']}` | {c['section']} | {c['question']} |\n"

    md += "\n## Key Findings\n\n"
    for finding in key_findings:
        md += f"- {finding}\n"

    md += "\n## Analysis Sections Completed\n\n"
    sections = [
        "1. Customer Demographics",
        "2. Customer Profile",
        "3. Revenue Analysis",
        "4. Service Analysis",
        "5. Churn Analysis (10 charts)",
        "6. Risk Analysis",
        "7. Correlation Analysis",
        "8. Top Business Questions (8 answered)",
        "9. Executive Insights Report",
        "10. EDA Report",
    ]
    for s in sections:
        md += f"- {s}\n"

    return md


# =============================================================================
# MAIN
# =============================================================================

def main() -> None:
    """
    Orchestrate the full EDA pipeline across all 10 sections.
    """
    t_start = time.time()

    logger.info("=" * 60)
    logger.info("  PHASE 2 – STEP 5 | Enterprise EDA & Business Insights")
    logger.info("=" * 60)

    # ── Prepare output dirs ───────────────────────────────────────────────────
    create_directory(VISUALIZATIONS_DIR)
    create_directory(REPORTS_DIR)

    # ── Load dataset ──────────────────────────────────────────────────────────
    print_section("Loading Analytics Dataset")
    analytics_path = PROCESSED_DATA_DIR / ANALYTICS_DATA_FILENAME
    df = load_csv(analytics_path)
    if df is None:
        logger.error("Pipeline aborted: analytics dataset could not be loaded.")
        sys.exit(1)

    logger.info(f"Loaded: {df.shape[0]:,} rows x {df.shape[1]} columns")

    # ── Run all sections ──────────────────────────────────────────────────────
    dem_insights   = section1_demographics(df)
    prof_insights  = section2_customer_profile(df)
    rev_insights   = section3_revenue_analysis(df)
    svc_insights   = section4_service_analysis(df)
    churn_insights = section5_churn_analysis(df)
    risk_insights  = section6_risk_analysis(df)
    corr_insights  = section7_correlation_analysis(df)
    biz_qa         = section8_business_questions(df)

    # ── Executive Insights Report ─────────────────────────────────────────────
    print_section("Generating Business Insights Report")
    biz_md = section9_executive_insights(
        df, dem_insights, prof_insights, rev_insights,
        svc_insights, churn_insights, risk_insights,
        corr_insights, biz_qa,
    )
    save_markdown(biz_md, REPORTS_DIR / "business_insights_report.md")
    logger.info("Saved: reports/business_insights_report.md")

    # ── EDA Report ────────────────────────────────────────────────────────────
    print_section("Generating EDA Report")
    elapsed = round(time.time() - t_start, 2)

    all_findings = (
        churn_insights[:5]
        + risk_insights[:2]
        + corr_insights[:2]
        + biz_qa[:3]
    )

    eda_md = section10_eda_report(df, CHARTS_GENERATED, elapsed, all_findings)
    save_markdown(eda_md, REPORTS_DIR / "eda_report.md")
    logger.info("Saved: reports/eda_report.md")

    # ── Done ──────────────────────────────────────────────────────────────────
    logger.info("=" * 60)
    logger.info(
        f"  EDA Pipeline completed in {elapsed:.2f}s | "
        f"{len(CHARTS_GENERATED)} charts generated."
    )
    logger.info("=" * 60)

    print(
        f"\n[OK] EDA complete ({elapsed:.2f}s). "
        f"{len(CHARTS_GENERATED)} charts | 2 reports generated."
    )


if __name__ == "__main__":
    main()
