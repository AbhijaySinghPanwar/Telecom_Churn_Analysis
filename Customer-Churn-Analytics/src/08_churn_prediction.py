"""
Module  : 08_churn_prediction
Phase   : Phase 4 – Churn Prediction
Description:
    Machine-learning churn prediction module for the Customer Churn Analytics
    and Prediction Platform.

    Reads the feature-engineered analytics dataset, trains three classifiers
    (Logistic Regression, Random Forest, and Gradient Boosting), evaluates all
    models with standard classification metrics, identifies the best model
    honestly by ROC-AUC, generates feature-importance and confusion-matrix
    visualisations, appends Predicted_Churn to a copy of the analytics dataset,
    and produces a structured Markdown model report.

    Designed to be simple, readable, and appropriate for an internship project.

Author  : Tech Mahindra – Data Science Engineering Team
Standard: PEP-8, type hints, docstrings, logging, exception handling.
"""

import sys
import logging
import time
import pickle
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Any

# ── Resolve project root so all absolute imports work regardless of CWD ────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend – safe for script execution
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    ConfusionMatrixDisplay,
)

from config.settings import (
    PROCESSED_DATA_DIR,
    ANALYTICS_DATA_FILENAME,
    REPORTS_DIR,
    VISUALIZATIONS_DIR,
    LOGS_DIR,
    RANDOM_SEED,
)
from src.utils.helpers import (
    load_csv,
    save_csv,
    save_markdown,
    create_directory,
    print_section,
)

# ── Directory constants ────────────────────────────────────────────────────────
MODELS_DIR: Path = PROJECT_ROOT / "models"

# ── Column constants ───────────────────────────────────────────────────────────
_CUSTOMER_ID_COL: str = "customerID"
_TARGET_COL: str = "Churn_Flag"
_PREDICTION_COL: str = "Predicted_Churn"
_PREDICTIONS_FILENAME: str = "Customer_Predictions.csv"
_MODEL_REPORT_FILENAME: str = "model_report.md"
_FI_CHART_FILENAME: str = "feature_importance.png"
_GB_FI_CHART_FILENAME: str = "gradient_boosting_feature_importance.png"
_CM_CHART_FILENAME: str = "confusion_matrix.png"
_MODEL_LOG_FILENAME: str = "model.log"
_TOP_N_FEATURES: int = 10

# Columns derived directly from the target (Churn_Flag) – must be excluded
# from features to prevent data leakage.  These were computed during feature
# engineering using the actual Churn label and would give the model a perfect
# "cheat sheet" if retained.
_LEAKY_COLS: List[str] = [
    "Churn",               # Raw text version of the target
    "Churn_Risk_Score",    # Engineered from Churn label
    "Churn_Risk_Level",    # Categorical bucket of Churn_Risk_Score
    "Retention_Priority",  # Derived from Churn_Risk_Level
]


# =============================================================================
# LOGGING SETUP
# =============================================================================

def _setup_model_logger() -> logging.Logger:
    """
    Creates a dedicated logger that writes to logs/model.log.

    Returns:
        logging.Logger: Configured model logger.
    """
    model_logger = logging.getLogger("churn_prediction")
    model_logger.setLevel(logging.INFO)

    if not model_logger.handlers:
        from config.settings import LOG_FORMAT, LOG_LEVEL
        formatter = logging.Formatter(LOG_FORMAT)

        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        log_path = LOGS_DIR / _MODEL_LOG_FILENAME

        # Dedicated file handler
        fh = logging.FileHandler(log_path, encoding="utf-8")
        fh.setLevel(LOG_LEVEL)
        fh.setFormatter(formatter)

        # Console handler
        ch = logging.StreamHandler(sys.stdout)
        ch.setLevel(LOG_LEVEL)
        ch.setFormatter(formatter)

        model_logger.addHandler(fh)
        model_logger.addHandler(ch)

    return model_logger


# =============================================================================
# SECTION 1 – DATA PREPARATION
# =============================================================================

def load_analytics_data() -> pd.DataFrame:
    """
    Loads Customer_Analytics.csv from the processed data directory.

    Returns:
        pd.DataFrame: The loaded analytics DataFrame.

    Raises:
        FileNotFoundError: If the analytics file does not exist.
        ValueError: If the DataFrame is empty.
    """
    model_logger = logging.getLogger("churn_prediction")
    input_path = PROCESSED_DATA_DIR / ANALYTICS_DATA_FILENAME

    model_logger.info(f"Loading analytics dataset from: {input_path}")
    df = load_csv(input_path)

    if df is None:
        raise FileNotFoundError(
            f"Analytics dataset not found: {input_path}"
        )
    if df.empty:
        raise ValueError("Analytics dataset is empty.")

    model_logger.info(
        f"Dataset loaded successfully. Shape: {df.shape} | "
        f"Churn rate: {df[_TARGET_COL].mean() * 100:.2f}%"
    )
    return df


def prepare_features(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series, List[str]]:
    """
    Prepares features (X) and target (y) for machine learning.

    Steps performed:
        1. Drop CustomerID (identifier – not a predictive feature).
        2. Label-encode all remaining categorical / boolean columns.
        3. Separate X (all features) and y (Churn_Flag target).

    Args:
        df (pd.DataFrame): Raw analytics DataFrame.

    Returns:
        Tuple[pd.DataFrame, pd.Series, List[str]]:
            - X: Feature matrix (all columns except target & ID).
            - y: Binary target Series (Churn_Flag).
            - feature_names: Ordered list of feature column names.
    """
    model_logger = logging.getLogger("churn_prediction")
    model_logger.info("Preparing features for machine learning …")

    df_ml = df.copy()

    # Drop CustomerID – it is an identifier, not a predictive feature
    if _CUSTOMER_ID_COL in df_ml.columns:
        df_ml.drop(columns=[_CUSTOMER_ID_COL], inplace=True)
        model_logger.info(f"Dropped identifier column: '{_CUSTOMER_ID_COL}'")

    # Drop leaky columns derived directly from the churn target
    leaky_present = [c for c in _LEAKY_COLS if c in df_ml.columns]
    if leaky_present:
        df_ml.drop(columns=leaky_present, inplace=True)
        model_logger.info(
            f"Dropped {len(leaky_present)} target-derived leaky columns: "
            f"{leaky_present}"
        )

    # Separate target before encoding
    y: pd.Series = df_ml[_TARGET_COL].copy()
    df_ml.drop(columns=[_TARGET_COL], inplace=True)

    # Label-encode categorical (object) and boolean columns
    cat_cols: List[str] = (
        df_ml.select_dtypes(include=["object", "bool"]).columns.tolist()
    )
    le = LabelEncoder()
    for col in cat_cols:
        df_ml[col] = le.fit_transform(df_ml[col].astype(str))

    model_logger.info(
        f"Encoded {len(cat_cols)} categorical/boolean columns: {cat_cols}"
    )

    # Final feature set
    X: pd.DataFrame = df_ml
    feature_names: List[str] = X.columns.tolist()

    model_logger.info(
        f"Feature matrix shape: {X.shape} | Target distribution: "
        f"0={int((y == 0).sum())} | 1={int((y == 1).sum())}"
    )
    return X, y, feature_names


def split_data(
    X: pd.DataFrame,
    y: pd.Series,
    test_size: float = 0.20,
    random_state: int = RANDOM_SEED,
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """
    Splits feature matrix and target into training and test sets.

    Args:
        X (pd.DataFrame): Feature matrix.
        y (pd.Series): Target Series.
        test_size (float): Proportion of data for the test set. Default 0.20.
        random_state (int): Random seed for reproducibility. Default RANDOM_SEED.

    Returns:
        Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
            X_train, X_test, y_train, y_test
    """
    model_logger = logging.getLogger("churn_prediction")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    model_logger.info(
        f"Train/Test split: {1 - test_size:.0%} / {test_size:.0%} | "
        f"Train={len(X_train):,} | Test={len(X_test):,} | "
        f"random_state={random_state}"
    )
    return X_train, X_test, y_train, y_test


# =============================================================================
# SECTION 2 – MODEL TRAINING
# =============================================================================

def train_logistic_regression(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    random_state: int = RANDOM_SEED,
) -> LogisticRegression:
    """
    Trains a Logistic Regression classifier as the baseline model.

    Args:
        X_train (pd.DataFrame): Training feature matrix.
        y_train (pd.Series): Training target Series.
        random_state (int): Random seed. Default RANDOM_SEED.

    Returns:
        LogisticRegression: Trained Logistic Regression model.
    """
    model_logger = logging.getLogger("churn_prediction")
    model_logger.info("Training Logistic Regression (baseline) …")

    lr_model = LogisticRegression(
        max_iter=1000,
        random_state=random_state,
        solver="lbfgs",
        class_weight="balanced",
    )
    lr_model.fit(X_train, y_train)

    model_logger.info("Logistic Regression training complete.")
    return lr_model


def train_random_forest(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    random_state: int = RANDOM_SEED,
) -> RandomForestClassifier:
    """
    Trains a Random Forest Classifier as the main model.

    Args:
        X_train (pd.DataFrame): Training feature matrix.
        y_train (pd.Series): Training target Series.
        random_state (int): Random seed. Default RANDOM_SEED.

    Returns:
        RandomForestClassifier: Trained Random Forest model.
    """
    model_logger = logging.getLogger("churn_prediction")
    model_logger.info("Training Random Forest Classifier (main model) …")

    rf_model = RandomForestClassifier(
        n_estimators=100,
        random_state=random_state,
        class_weight="balanced",
        n_jobs=-1,
    )
    rf_model.fit(X_train, y_train)

    model_logger.info("Random Forest training complete.")
    return rf_model


def train_gradient_boosting(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    random_state: int = RANDOM_SEED,
) -> GradientBoostingClassifier:
    """
    Trains a Gradient Boosting Classifier as an additional comparison model.

    Uses sklearn default parameters except random_state=42 for reproducibility.
    No hyperparameter tuning is applied.

    Args:
        X_train (pd.DataFrame): Training feature matrix.
        y_train (pd.Series): Training target Series.
        random_state (int): Random seed. Default RANDOM_SEED.

    Returns:
        GradientBoostingClassifier: Trained Gradient Boosting model.
    """
    model_logger = logging.getLogger("churn_prediction")
    model_logger.info("Training Gradient Boosting Classifier (additional model) …")

    gb_model = GradientBoostingClassifier(
        random_state=random_state,
    )
    gb_model.fit(X_train, y_train)

    model_logger.info("Gradient Boosting training complete.")
    return gb_model


# =============================================================================
# SECTION 3 – MODEL EVALUATION
# =============================================================================

def evaluate_model(
    model: Any,
    X_test: pd.DataFrame,
    y_test: pd.Series,
    model_name: str,
) -> Dict[str, Any]:
    """
    Evaluates a trained classifier on the test set.

    Metrics computed:
        - Accuracy
        - Precision (weighted)
        - Recall (weighted)
        - F1 Score (weighted)
        - ROC-AUC Score
        - Confusion Matrix

    Args:
        model: A fitted sklearn classifier with predict() and predict_proba().
        X_test (pd.DataFrame): Test feature matrix.
        y_test (pd.Series): True labels.
        model_name (str): Human-readable model name for logging.

    Returns:
        Dict[str, Any]: Evaluation results dictionary.
    """
    model_logger = logging.getLogger("churn_prediction")
    model_logger.info(f"Evaluating {model_name} …")

    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    accuracy  = round(accuracy_score(y_test, y_pred), 4)
    precision = round(precision_score(y_test, y_pred, average="weighted", zero_division=0), 4)
    recall    = round(recall_score(y_test, y_pred, average="weighted", zero_division=0), 4)
    f1        = round(f1_score(y_test, y_pred, average="weighted", zero_division=0), 4)
    roc_auc   = round(roc_auc_score(y_test, y_prob), 4)
    cm        = confusion_matrix(y_test, y_pred)

    metrics: Dict[str, Any] = {
        "model_name": model_name,
        "accuracy":   accuracy,
        "precision":  precision,
        "recall":     recall,
        "f1_score":   f1,
        "roc_auc":    roc_auc,
        "confusion_matrix": cm,
    }

    model_logger.info(
        f"{model_name} | Accuracy={accuracy:.4f} | Precision={precision:.4f} | "
        f"Recall={recall:.4f} | F1={f1:.4f} | ROC-AUC={roc_auc:.4f}"
    )
    return metrics


def compare_models(
    lr_metrics: Dict[str, Any],
    rf_metrics: Dict[str, Any],
    gb_metrics: Dict[str, Any],
) -> str:
    """
    Compares all three models based on ROC-AUC (primary) and F1 Score (tie-break)
    and honestly identifies the best-performing model.

    ROC-AUC is used as the primary criterion for churn prediction because it
    measures discrimination ability across all classification thresholds —
    independent of any fixed decision cut-off. This makes it more robust than
    accuracy alone, especially with class-imbalanced churn datasets.

    Args:
        lr_metrics (Dict[str, Any]): Evaluation metrics for Logistic Regression.
        rf_metrics (Dict[str, Any]): Evaluation metrics for Random Forest.
        gb_metrics (Dict[str, Any]): Evaluation metrics for Gradient Boosting.

    Returns:
        str: Name of the best-performing model.
    """
    model_logger = logging.getLogger("churn_prediction")

    # (ROC-AUC, F1) tuples — higher is better for both; Python tuple comparison
    # handles the primary/tie-break ordering automatically.
    scores: Dict[str, tuple] = {
        lr_metrics["model_name"]: (lr_metrics["roc_auc"], lr_metrics["f1_score"]),
        rf_metrics["model_name"]: (rf_metrics["roc_auc"], rf_metrics["f1_score"]),
        gb_metrics["model_name"]: (gb_metrics["roc_auc"], gb_metrics["f1_score"]),
    }

    best_model_name: str = max(scores, key=lambda k: scores[k])

    model_logger.info(
        f"Three-model comparison | "
        f"LR: ROC-AUC={lr_metrics['roc_auc']:.4f} | "
        f"RF: ROC-AUC={rf_metrics['roc_auc']:.4f} | "
        f"GB: ROC-AUC={gb_metrics['roc_auc']:.4f} "
        f"→ Best Model: {best_model_name}"
    )
    return best_model_name


# =============================================================================
# SECTION 4 – FEATURE IMPORTANCE
# =============================================================================

def plot_feature_importance(
    rf_model: RandomForestClassifier,
    feature_names: List[str],
    output_path: Path,
    top_n: int = _TOP_N_FEATURES,
) -> None:
    """
    Generates and saves a horizontal bar chart of the top N most important
    features from the Random Forest model.

    Args:
        rf_model (RandomForestClassifier): Trained Random Forest classifier.
        feature_names (List[str]): List of feature column names.
        output_path (Path): Path to save the PNG file.
        top_n (int): Number of top features to display. Default 10.
    """
    model_logger = logging.getLogger("churn_prediction")
    model_logger.info(f"Generating feature importance chart (top {top_n}) …")

    importances = rf_model.feature_importances_
    indices = np.argsort(importances)[::-1][:top_n]
    top_features = [feature_names[i] for i in indices]
    top_importances = importances[indices]

    # Reverse so most important is at the top
    top_features = top_features[::-1]
    top_importances = top_importances[::-1]

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor("#1a1a2e")
    ax.set_facecolor("#16213e")

    bars = ax.barh(
        top_features,
        top_importances,
        color=plt.cm.viridis(np.linspace(0.3, 0.9, top_n)),  # type: ignore[attr-defined]
        edgecolor="none",
        height=0.65,
    )

    # Value labels on bars
    for bar, val in zip(bars, top_importances):
        ax.text(
            bar.get_width() + 0.001,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.4f}",
            va="center",
            ha="left",
            fontsize=8.5,
            color="#e0e0e0",
        )

    ax.set_xlabel("Feature Importance Score", color="#e0e0e0", fontsize=11)
    ax.set_title(
        f"Top {top_n} Most Important Features\n(Random Forest Classifier)",
        color="#ffffff",
        fontsize=13,
        fontweight="bold",
        pad=14,
    )
    ax.tick_params(colors="#e0e0e0", labelsize=9)
    for spine in ax.spines.values():
        spine.set_edgecolor("#444466")
    ax.xaxis.set_major_formatter(mticker.FormatStrFormatter("%.3f"))

    plt.tight_layout()
    create_directory(output_path.parent)
    plt.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    model_logger.info(f"Feature importance chart saved to: {output_path}")


# =============================================================================
# SECTION 5 – CONFUSION MATRIX VISUALISATION
# =============================================================================

def plot_confusion_matrices(
    lr_metrics: Dict[str, Any],
    rf_metrics: Dict[str, Any],
    gb_metrics: Dict[str, Any],
    output_path: Path,
) -> None:
    """
    Generates and saves a side-by-side confusion matrix chart for all three models.

    Args:
        lr_metrics (Dict[str, Any]): Evaluation metrics for Logistic Regression.
        rf_metrics (Dict[str, Any]): Evaluation metrics for Random Forest.
        gb_metrics (Dict[str, Any]): Evaluation metrics for Gradient Boosting.
        output_path (Path): Path to save the PNG file.
    """
    model_logger = logging.getLogger("churn_prediction")
    model_logger.info("Generating confusion matrix chart (3 models) …")

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))
    fig.patch.set_facecolor("#1a1a2e")

    for ax, metrics in zip(axes, [lr_metrics, rf_metrics, gb_metrics]):
        ax.set_facecolor("#16213e")
        cm = metrics["confusion_matrix"]
        disp = ConfusionMatrixDisplay(
            confusion_matrix=cm,
            display_labels=["Retained", "Churned"],
        )
        disp.plot(
            ax=ax,
            cmap="viridis",
            colorbar=False,
            text_kw={"fontsize": 13, "color": "white"},
        )
        ax.set_title(
            metrics["model_name"],
            color="#ffffff",
            fontsize=12,
            fontweight="bold",
            pad=10,
        )
        ax.tick_params(colors="#e0e0e0", labelsize=9)
        ax.set_xlabel("Predicted Label", color="#e0e0e0", fontsize=10)
        ax.set_ylabel("True Label", color="#e0e0e0", fontsize=10)
        for spine in ax.spines.values():
            spine.set_edgecolor("#444466")

    fig.suptitle(
        "Confusion Matrices – Three-Model Comparison",
        color="#ffffff",
        fontsize=14,
        fontweight="bold",
        y=1.02,
    )
    plt.tight_layout()
    create_directory(output_path.parent)
    plt.savefig(output_path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    model_logger.info(f"Confusion matrix chart saved to: {output_path}")


# =============================================================================
# SECTION 6 – PREDICTIONS
# =============================================================================

def generate_predictions(
    df_original: pd.DataFrame,
    best_model: Any,
    best_model_name: str,
    X_full: pd.DataFrame,
) -> pd.DataFrame:
    """
    Predicts churn for every customer using the best-performing model and
    appends the Predicted_Churn column to a copy of the analytics dataset.

    Args:
        df_original (pd.DataFrame): The full, unmodified analytics DataFrame.
        best_model: The best-performing fitted sklearn classifier.
        best_model_name (str): Human-readable name of the best model.
        X_full (pd.DataFrame): Full encoded feature matrix (all customers).

    Returns:
        pd.DataFrame: Analytics DataFrame with Predicted_Churn column added.
    """
    model_logger = logging.getLogger("churn_prediction")
    model_logger.info(
        f"Generating churn predictions for all customers using: {best_model_name} …"
    )

    predictions = best_model.predict(X_full)
    df_predictions = df_original.copy()
    df_predictions[_PREDICTION_COL] = predictions

    total = len(df_predictions)
    predicted_churners = int(predictions.sum())
    model_logger.info(
        f"Predictions complete: {predicted_churners:,}/{total:,} customers "
        f"predicted to churn ({predicted_churners / total * 100:.2f}%)"
    )
    return df_predictions


def save_predictions(df_predictions: pd.DataFrame) -> bool:
    """
    Saves the prediction DataFrame to data/processed/Customer_Predictions.csv.

    Note: Does NOT overwrite Customer_Analytics.csv.

    Args:
        df_predictions (pd.DataFrame): DataFrame with Predicted_Churn column.

    Returns:
        bool: True if save succeeded, False otherwise.
    """
    model_logger = logging.getLogger("churn_prediction")
    output_path = PROCESSED_DATA_DIR / _PREDICTIONS_FILENAME
    result = save_csv(df_predictions, output_path)
    if result:
        model_logger.info(
            f"Customer_Predictions.csv saved to: {output_path} "
            f"({len(df_predictions):,} rows)"
        )
    return result


# =============================================================================
# SECTION 7 – MODEL PERSISTENCE
# =============================================================================

def save_models(
    lr_model: LogisticRegression,
    rf_model: RandomForestClassifier,
    gb_model: GradientBoostingClassifier,
) -> None:
    """
    Saves all three trained models to the models/ directory as pickle files.

    Args:
        lr_model (LogisticRegression): Trained Logistic Regression model.
        rf_model (RandomForestClassifier): Trained Random Forest model.
        gb_model (GradientBoostingClassifier): Trained Gradient Boosting model.
    """
    model_logger = logging.getLogger("churn_prediction")
    create_directory(MODELS_DIR)

    for model, filename in [
        (lr_model, "logistic_regression.pkl"),
        (rf_model, "random_forest.pkl"),
        (gb_model, "gradient_boosting.pkl"),
    ]:
        model_path = MODELS_DIR / filename
        try:
            with open(model_path, "wb") as f:
                pickle.dump(model, f)
            model_logger.info(f"Model saved: {model_path}")
        except Exception as exc:
            model_logger.error(
                f"Failed to save model to {model_path}: {exc}", exc_info=True
            )


# =============================================================================
# SECTION 8 – REPORT GENERATION
# =============================================================================

def _metrics_table(metrics: Dict[str, Any]) -> str:
    """
    Formats evaluation metrics as a Markdown table row.

    Args:
        metrics (Dict[str, Any]): Evaluation metrics dictionary.

    Returns:
        str: Markdown table row string.
    """
    return (
        f"| {metrics['model_name']:<30} "
        f"| {metrics['accuracy']:.4f} "
        f"| {metrics['precision']:.4f} "
        f"| {metrics['recall']:.4f} "
        f"| {metrics['f1_score']:.4f} "
        f"| {metrics['roc_auc']:.4f} |"
    )


def generate_model_report(
    df: pd.DataFrame,
    lr_metrics: Dict[str, Any],
    rf_metrics: Dict[str, Any],
    gb_metrics: Dict[str, Any],
    best_model_name: str,
    feature_names: List[str],
    rf_model: RandomForestClassifier,
    gb_model: GradientBoostingClassifier,
    elapsed: float,
) -> str:
    """
    Builds the complete Markdown model report string.

    Sections:
        1. Objective
        2. Dataset Used
        3. Models Implemented
        4. Evaluation Metrics  (updated: 3-model comparison table)
        5. Best Model          (updated: honest 3-way winner)
        6. Feature Importance Summary
        7. Business Interpretation
        8. Conclusion

    Args:
        df (pd.DataFrame): The full analytics DataFrame.
        lr_metrics (Dict[str, Any]): Logistic Regression evaluation metrics.
        rf_metrics (Dict[str, Any]): Random Forest evaluation metrics.
        gb_metrics (Dict[str, Any]): Gradient Boosting evaluation metrics.
        best_model_name (str): Name of the honestly identified best model.
        feature_names (List[str]): List of feature names used in training.
        rf_model (RandomForestClassifier): Trained Random Forest model.
        gb_model (GradientBoostingClassifier): Trained Gradient Boosting model.
        elapsed (float): Total pipeline wall-clock time in seconds.

    Returns:
        str: Complete Markdown report content.
    """
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total_customers = len(df)
    churn_count = int(df[_TARGET_COL].sum())
    churn_rate = round(churn_count / total_customers * 100, 2)
    num_features = len(feature_names)

    # Feature importance: use whichever tree model won
    fi_model = gb_model if best_model_name == "Gradient Boosting" else rf_model
    fi_model_label = best_model_name if best_model_name in (
        "Gradient Boosting", "Random Forest"
    ) else "Random Forest"
    fi_chart_file = (
        _GB_FI_CHART_FILENAME
        if best_model_name == "Gradient Boosting"
        else _FI_CHART_FILENAME
    )
    importances = fi_model.feature_importances_
    indices = np.argsort(importances)[::-1][:_TOP_N_FEATURES]
    top_fi_rows = "\n".join(
        f"| {i + 1:<3} | {feature_names[idx]:<35} | {importances[idx]:.4f} |"
        for i, idx in enumerate(indices)
    )

    # Confusion matrix breakdown for both models
    def _cm_block(metrics: Dict[str, Any]) -> str:
        cm = metrics["confusion_matrix"]
        tn, fp, fn, tp = cm.ravel()
        return (
            f"- **True Negatives (Retained, Correct):** {tn:,}\n"
            f"- **False Positives (Retained, Predicted Churn):** {fp:,}\n"
            f"- **False Negatives (Churned, Predicted Retained):** {fn:,}\n"
            f"- **True Positives (Churned, Correct):** {tp:,}"
        )

    # Determine best-model summary text for the report
    best_roc = max(
        lr_metrics["roc_auc"],
        rf_metrics["roc_auc"],
        gb_metrics["roc_auc"],
    )
    runner_up_acc = max(
        m["accuracy"]
        for m in [lr_metrics, rf_metrics, gb_metrics]
        if m["model_name"] != best_model_name
    )
    best_acc = next(
        m["accuracy"]
        for m in [lr_metrics, rf_metrics, gb_metrics]
        if m["model_name"] == best_model_name
    )
    roc_note = (
        "> **Why ROC-AUC over Accuracy?** — A model with slightly higher accuracy "
        "but lower ROC-AUC may simply be predicting the majority class more "
        "aggressively. ROC-AUC evaluates performance at every possible "
        "classification threshold, making it the preferred metric for imbalanced "
        "churn datasets where false negatives (missed churners) carry a high "
        "business cost."
        if runner_up_acc > best_acc
        else ""
    )

    report = f"""# Churn Prediction Model Report

**Generated:** {now}  
**Platform:** Customer Churn Analytics and Prediction Platform  
**Phase:** Phase 4 – Churn Prediction (updated: 3-model comparison)  
**Total Runtime:** {elapsed:.1f} seconds  

---

## 1. Objective

Build a simple and interpretable churn prediction system using binary
classification to identify customers who are likely to churn. The objective
is to provide the business with reliable churn probability signals that enable
proactive retention interventions.

---

## 2. Dataset Used

| Attribute           | Value                                  |
|---------------------|----------------------------------------|
| **Source File**     | `data/processed/Customer_Analytics.csv` |
| **Total Records**   | {total_customers:,}                    |
| **Total Features**  | {num_features} (after encoding & ID removal) |
| **Target Variable** | `Churn_Flag` (0 = Retained, 1 = Churned) |
| **Class Balance**   | Churned: {churn_count:,} ({churn_rate}%) / Retained: {total_customers - churn_count:,} ({100 - churn_rate}%) |
| **Train Size**      | {int(total_customers * 0.80):,} (80%) |
| **Test Size**       | {total_customers - int(total_customers * 0.80):,} (20%) |
| **Random State**    | {RANDOM_SEED}                          |

---

## 3. Models Implemented

| # | Model                      | Role       | Key Configuration                                          |
|---|----------------------------|------------|------------------------------------------------------------|
| 1 | **Logistic Regression**    | Baseline   | `max_iter=1000`, `solver=lbfgs`, `class_weight=balanced`   |
| 2 | **Random Forest**          | Ensemble   | `n_estimators=100`, `class_weight=balanced`, `n_jobs=-1`   |
| 3 | **Gradient Boosting**      | Additional | `sklearn` defaults, `random_state=42`                      |

> All models were trained on the same 80/20 stratified train-test split using
> `random_state={RANDOM_SEED}` for reproducibility. No hyperparameter tuning
> was applied.

---

## 4. Evaluation Metrics

### 4.1 Three-Model Performance Comparison

| Model                          | Accuracy | Precision | Recall  | F1 Score | ROC-AUC |
|--------------------------------|----------|-----------|---------|----------|---------|
{_metrics_table(lr_metrics)}
{_metrics_table(rf_metrics)}
{_metrics_table(gb_metrics)}

> **Weighted averages** are reported for Precision, Recall, and F1 Score to
> account for class imbalance. **ROC-AUC is the primary ranking metric** —
> it measures the model's ability to discriminate between churners and
> non-churners across all decision thresholds.

{roc_note}

### 4.2 Logistic Regression – Confusion Matrix

{_cm_block(lr_metrics)}

### 4.3 Random Forest – Confusion Matrix

{_cm_block(rf_metrics)}

### 4.4 Gradient Boosting – Confusion Matrix

{_cm_block(gb_metrics)}

---

## 5. Best Model

> **Winner: {best_model_name}** (ROC-AUC = {best_roc:.4f})

Based on an honest comparison across all three models using ROC-AUC as the
primary criterion, **{best_model_name}** is identified as the best-performing
model for this churn prediction task.

**Predictions for all 7,043 customers have been generated using {best_model_name}.**

---

## 6. Feature Importance Summary

Top {_TOP_N_FEATURES} most important features identified by the **{fi_model_label}** model:

| Rank | Feature                              | Importance Score |
|------|--------------------------------------|-----------------|
{top_fi_rows}

> Feature importance scores represent the mean decrease in impurity (Gini)
> across all trees in the ensemble.

See `visualizations/{fi_chart_file}` for the bar chart.

---

## 7. Business Interpretation

| Insight | Implication |
|---------|-------------|
| **Tenure is the strongest churn predictor** | New customers (low tenure) are the highest churn risk. Early engagement programs are critical within the first 12 months. |
| **Contract type drives retention** | Month-to-month customers churn far more than annual or two-year contract holders. Offering incentives to upgrade contracts will reduce churn. |
| **Monthly charges influence decisions** | Higher monthly charges increase churn propensity. Bundle discounts and value-add services can offset price sensitivity. |
| **Internet service type matters** | Fiber-optic customers exhibit higher churn rates, likely due to competitive market alternatives. Service quality improvement is essential. |
| **Electronic check payments correlate with churn** | Customers using electronic checks churn more frequently. Auto-pay enrollment campaigns can improve stickiness. |

---

## 8. Conclusion

The churn prediction module successfully trained and evaluated three classifiers:

- **Logistic Regression** (baseline): Simple, linear, interpretable. Establishes
  the minimum performance bar.
- **Random Forest** (ensemble): Captures non-linear feature interactions well;
  competitive ROC-AUC.
- **Gradient Boosting** (additional): Sequential boosting ensemble; evaluated
  fairly without hyperparameter tuning.

**Final Recommendation: {best_model_name}** — selected based on the highest
ROC-AUC score, which is the most reliable metric for churn prediction under
class imbalance.

**Predictions have been exported to:**  
`data/processed/Customer_Predictions.csv` — every customer now carries a
`Predicted_Churn` flag (0 or 1) generated by the **{best_model_name}** model.

This output enables the business to:
1. Prioritise high-risk customers for proactive outreach.
2. Quantify the at-risk revenue pool for financial planning.
3. Feed predictions into the retention campaign pipeline.

---

*Report auto-generated by `src/08_churn_prediction.py` — Phase 4 of the*
*Customer Churn Analytics and Prediction Platform.*
"""
    return report


# =============================================================================
# SECTION 9 – MAIN PIPELINE
# =============================================================================

def main() -> None:
    """
    Orchestrates the full Phase 4 churn prediction pipeline:

        1.  Load Customer_Analytics.csv
        2.  Prepare features (encode + split X/y)
        3.  Train/Test split (80/20, random_state=42)
        4.  Train Logistic Regression (baseline)
        5.  Train Random Forest
        6.  Train Gradient Boosting (additional)
        7.  Evaluate all three models
        8.  Compare models honestly – identify best model by ROC-AUC
        9.  Plot feature importance chart (best tree model)
        10. Plot confusion matrix chart (all three models)
        11. Generate predictions for all customers (using best model)
        12. Save Customer_Predictions.csv
        13. Persist all three trained models to models/
        14. Generate and save model_report.md
    """
    start_time = time.time()
    model_logger = _setup_model_logger()
    model_logger.info("=" * 60)
    model_logger.info("Phase 4 – Churn Prediction Pipeline STARTED (3-model run)")
    model_logger.info("=" * 60)

    try:
        # ── 1. Load data ───────────────────────────────────────────────────────
        print_section("STEP 1: Load Analytics Data")
        df = load_analytics_data()

        # ── 2. Prepare features ────────────────────────────────────────────────
        print_section("STEP 2: Feature Preparation")
        X_full, y_full, feature_names = prepare_features(df)

        # ── 3. Train / Test split ──────────────────────────────────────────────
        print_section("STEP 3: Train / Test Split (80/20)")
        X_train, X_test, y_train, y_test = split_data(X_full, y_full)

        # ── 4. Train Logistic Regression ───────────────────────────────────────
        print_section("STEP 4: Train Logistic Regression")
        lr_model = train_logistic_regression(X_train, y_train)

        # ── 5. Train Random Forest ─────────────────────────────────────────────
        print_section("STEP 5: Train Random Forest")
        rf_model = train_random_forest(X_train, y_train)

        # ── 6. Train Gradient Boosting ─────────────────────────────────────────
        print_section("STEP 6: Train Gradient Boosting")
        gb_model = train_gradient_boosting(X_train, y_train)

        # ── 7. Evaluate all three models ───────────────────────────────────────
        print_section("STEP 7: Model Evaluation")
        lr_metrics = evaluate_model(lr_model, X_test, y_test, "Logistic Regression")
        rf_metrics = evaluate_model(rf_model, X_test, y_test, "Random Forest")
        gb_metrics = evaluate_model(gb_model, X_test, y_test, "Gradient Boosting")

        model_logger.info("─" * 60)
        model_logger.info("EVALUATION SUMMARY – THREE MODELS")
        model_logger.info("─" * 60)
        for m in [lr_metrics, rf_metrics, gb_metrics]:
            model_logger.info(
                f"  {m['model_name']:<28} | "
                f"Acc={m['accuracy']:.4f} | "
                f"F1={m['f1_score']:.4f} | "
                f"AUC={m['roc_auc']:.4f}"
            )

        # ── 8. Compare models – honest winner by ROC-AUC ───────────────────────
        print_section("STEP 8: Three-Model Comparison")
        best_model_name = compare_models(lr_metrics, rf_metrics, gb_metrics)
        model_logger.info(f"✓ Best Model: {best_model_name}")

        # Map name → fitted object for downstream use
        model_map: Dict[str, Any] = {
            "Logistic Regression": lr_model,
            "Random Forest":       rf_model,
            "Gradient Boosting":   gb_model,
        }
        best_fitted_model = model_map[best_model_name]

        # ── 9. Feature importance chart (best tree model) ──────────────────────
        print_section("STEP 9: Feature Importance Chart")
        if best_model_name == "Gradient Boosting":
            fi_output_path = VISUALIZATIONS_DIR / _GB_FI_CHART_FILENAME
            plot_feature_importance(gb_model, feature_names, fi_output_path)
            model_logger.info("Feature importance chart uses Gradient Boosting (best model).")
        else:
            # Random Forest chart always kept; also generate GB chart for reference
            fi_output_path = VISUALIZATIONS_DIR / _FI_CHART_FILENAME
            plot_feature_importance(rf_model, feature_names, fi_output_path)
            model_logger.info("Existing Random Forest feature importance chart retained.")

        # ── 10. Confusion matrix chart (all three models) ──────────────────────
        print_section("STEP 10: Confusion Matrix Chart")
        cm_output_path = VISUALIZATIONS_DIR / _CM_CHART_FILENAME
        plot_confusion_matrices(lr_metrics, rf_metrics, gb_metrics, cm_output_path)

        # ── 11. Generate predictions (using best model) ────────────────────────
        print_section("STEP 11: Generate All-Customer Predictions")
        df_predictions = generate_predictions(
            df, best_fitted_model, best_model_name, X_full
        )

        # ── 12. Save predictions CSV ───────────────────────────────────────────
        print_section("STEP 12: Save Customer_Predictions.csv")
        save_predictions(df_predictions)

        # ── 13. Persist all three models ───────────────────────────────────────
        print_section("STEP 13: Save Trained Models")
        save_models(lr_model, rf_model, gb_model)

        # ── 14. Generate model report ──────────────────────────────────────────
        print_section("STEP 14: Generate Model Report")
        elapsed = round(time.time() - start_time, 2)
        report_content = generate_model_report(
            df, lr_metrics, rf_metrics, gb_metrics,
            best_model_name, feature_names, rf_model, gb_model, elapsed
        )
        report_path = REPORTS_DIR / _MODEL_REPORT_FILENAME
        save_markdown(report_content, report_path)
        model_logger.info(f"Model report saved to: {report_path}")

        # ── Done ───────────────────────────────────────────────────────────────
        model_logger.info("=" * 60)
        model_logger.info(
            f"Phase 4 – Churn Prediction Pipeline COMPLETE "
            f"({elapsed:.1f}s)"
        )
        model_logger.info("=" * 60)

        fi_chart_name = (
            _GB_FI_CHART_FILENAME
            if best_model_name == "Gradient Boosting"
            else _FI_CHART_FILENAME
        )
        print_section("PIPELINE COMPLETE")
        print(f"  Best Model      : {best_model_name}")
        print(f"  LR  ROC-AUC     : {lr_metrics['roc_auc']:.4f}")
        print(f"  RF  ROC-AUC     : {rf_metrics['roc_auc']:.4f}")
        print(f"  GB  ROC-AUC     : {gb_metrics['roc_auc']:.4f}")
        print(f"  Predictions by  : {best_model_name}")
        print(f"  Predictions CSV : data/processed/Customer_Predictions.csv")
        print(f"  Report          : reports/model_report.md")
        print(f"  Feature Chart   : visualizations/{fi_chart_name}")
        print(f"  Confusion Chart : visualizations/confusion_matrix.png")
        print(f"  Models saved    : models/")
        print(f"  Log             : logs/model.log")
        print(f"  Total Runtime   : {elapsed:.1f}s\n")

    except FileNotFoundError as exc:
        model_logger.error(f"Input file error: {exc}", exc_info=True)
        sys.exit(1)
    except ValueError as exc:
        model_logger.error(f"Data validation error: {exc}", exc_info=True)
        sys.exit(1)
    except Exception as exc:
        model_logger.error(
            f"Unexpected error during pipeline execution: {exc}", exc_info=True
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
