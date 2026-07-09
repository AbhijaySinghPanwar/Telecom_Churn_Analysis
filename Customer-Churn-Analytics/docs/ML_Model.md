# 🤖 Machine Learning Model Documentation

**Module:** `src/08_churn_prediction.py`  
**Phase:** Phase 4 – Churn Prediction  
**Author:** Tech Mahindra – Data Science Engineering Team

---

## Overview

This document describes the machine learning pipeline implemented for customer churn prediction. Three binary classification models were trained, evaluated, and compared to identify the best-performing algorithm for predicting customer churn.

---

## ML Pipeline Architecture

```mermaid
flowchart TD
    A["Customer_Analytics.csv\n7,043 rows × 36 cols"] --> B["Feature Preparation\nDrop ID + leaky cols\nLabel-encode categoricals"]
    B --> C["Train/Test Split\n80/20 stratified\nrandom_state=42"]
    C --> D1["Logistic Regression\nBaseline model\nmax_iter=1000\nsolver=lbfgs\nclass_weight=balanced"]
    C --> D2["Random Forest\nEnsemble model\nn_estimators=100\nclass_weight=balanced\nn_jobs=-1"]
    C --> D3["Gradient Boosting\nBoosting model\nsklearn defaults\nrandom_state=42"]
    D1 & D2 & D3 --> E["Model Evaluation\nAccuracy · Precision · Recall\nF1 Score · ROC-AUC\nConfusion Matrix"]
    E --> F["Best Model Selection\nPrimary: ROC-AUC\nTie-break: F1 Score"]
    F --> G["Winner: Logistic Regression\nROC-AUC = 0.8443"]
    G --> H["Predict All 7,043 Customers\nAppend Predicted_Churn column"]
    H --> I["Customer_Predictions.csv\nModel exports: *.pkl"]
    D2 --> J["Feature Importance\nTop 10 features chart\nfeature_importance.png"]
    D1 & D2 & D3 --> K["Confusion Matrix\n3-panel comparison chart\nconfusion_matrix.png"]
```

---

## Dataset Specification

| Attribute | Value |
|-----------|-------|
| **Source File** | `data/processed/Customer_Analytics.csv` |
| **Total Records** | 7,043 customers |
| **Raw Features** | 21 original features |
| **Engineered Features** | 15 additional features |
| **Total Features (ML)** | 30 (after encoding & ID removal) |
| **Target Variable** | `Churn_Flag` (0 = Retained, 1 = Churned) |
| **Class Balance** | Churned: 1,869 (26.54%) / Retained: 5,174 (73.46%) |
| **Train Size** | 5,634 rows (80%) |
| **Test Size** | 1,409 rows (20%) |
| **Random State** | 42 (fixed for reproducibility) |

---

## Feature Preparation

### Columns Dropped Before Training

| Column | Reason |
|--------|--------|
| `customerID` | Identifier — not a predictive signal |
| `Churn` | Raw text version of target (data leakage) |
| `Churn_Risk_Score` | Engineered from the churn label itself |
| `Churn_Risk_Level` | Categorical bucket of Churn_Risk_Score |
| `Retention_Priority` | Derived from Churn_Risk_Level |

> ⚠️ **Leaky columns** were engineered using the actual Churn label. Including them would give the model a "cheat sheet" and artificially inflate metrics.

### Encoding Strategy

All categorical (`object`) and boolean columns are **label-encoded** using `sklearn.preprocessing.LabelEncoder`. This was chosen for compatibility with all three tree-based and linear models without requiring one-hot expansion.

---

## Models Implemented

### Model 1: Logistic Regression (Baseline)

```python
LogisticRegression(
    max_iter=1000,
    random_state=42,
    solver="lbfgs",
    class_weight="balanced"
)
```

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `max_iter` | 1000 | Ensure convergence on 30-feature dataset |
| `solver` | lbfgs | Efficient for multi-class, handles L2 regularization |
| `class_weight` | balanced | Compensates for 73/27 class imbalance |

**Role:** Linear baseline that provides interpretable coefficient weights and establishes minimum performance bar.

---

### Model 2: Random Forest (Ensemble)

```python
RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    class_weight="balanced",
    n_jobs=-1
)
```

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `n_estimators` | 100 | Strong ensemble without excessive compute |
| `class_weight` | balanced | Addresses class imbalance |
| `n_jobs` | -1 | Use all CPU cores for parallel tree training |

**Role:** Captures non-linear feature interactions; provides feature importance scores.

---

### Model 3: Gradient Boosting (Additional)

```python
GradientBoostingClassifier(
    random_state=42
    # All other parameters: sklearn defaults
)
```

**Role:** Sequential boosting ensemble; competitive comparison point. Evaluated fairly without additional hyperparameter tuning.

---

## Evaluation Metrics

### Why ROC-AUC?

ROC-AUC (Receiver Operating Characteristic – Area Under Curve) is selected as the **primary ranking metric** for churn prediction because:

1. **Threshold-independent** — evaluates discrimination across all possible decision cut-offs
2. **Class imbalance robust** — not biased by the 73/27 class split
3. **Business-aligned** — false negatives (missed churners) carry high cost; ROC-AUC captures the full precision-recall trade-off
4. **Standard telecom practice** — industry standard for churn scoring models

### Three-Model Performance Comparison

| Model | Accuracy | Precision | Recall | F1 Score | ROC-AUC |
|-------|----------|-----------|--------|----------|---------|
| **Logistic Regression** ⭐ | 0.7452 | 0.8091 | 0.7452 | 0.7591 | **0.8443** |
| **Random Forest** | 0.7679 | 0.7785 | 0.7679 | 0.7722 | 0.8231 |
| **Gradient Boosting** | 0.8062 | 0.7961 | 0.8062 | 0.7974 | 0.8434 |

> *Weighted averages reported for Precision, Recall, and F1 to account for class imbalance.*

---

## Confusion Matrix Analysis

### Logistic Regression

| | Predicted Retained | Predicted Churned |
|--|--|--|
| **Actual Retained** | 744 (TN) | 291 (FP) |
| **Actual Churned** | 68 (FN) | 306 (TP) |

### Random Forest

| | Predicted Retained | Predicted Churned |
|--|--|--|
| **Actual Retained** | 847 (TN) | 188 (FP) |
| **Actual Churned** | 139 (FN) | 235 (TP) |

### Gradient Boosting

| | Predicted Retained | Predicted Churned |
|--|--|--|
| **Actual Retained** | 942 (TN) | 93 (FP) |
| **Actual Churned** | 180 (FN) | 194 (TP) |

> **Business Note:** In churn prediction, **False Negatives (FN)** — churners predicted as retained — are the most costly error. Logistic Regression's lower FN count (68 vs 139/180) makes it the business-preferred choice despite lower raw accuracy.

---

## Feature Importance

Top 10 most important features identified by the **Random Forest** model (Gini importance):

```mermaid
xychart-beta horizontal
    title "Top 10 Feature Importance Scores"
    x-axis ["InternetService", "PaymentMethod", "OnlineSecurity", "Contract_Length", "Contract", "tenure", "Estimated_CLV", "TotalCharges", "Loyalty_Score", "MonthlyCharges"]
    bar [0.0286, 0.0361, 0.0412, 0.0546, 0.0690, 0.0747, 0.0963, 0.1004, 0.1018, 0.1142]
```

| Rank | Feature | Importance Score | Business Meaning |
|------|---------|-----------------|-----------------|
| 1 | MonthlyCharges | 0.1142 | Price sensitivity — key churn driver |
| 2 | Loyalty_Score | 0.1018 | Composite engagement health |
| 3 | TotalCharges | 0.1004 | Lifetime spend (correlated with tenure) |
| 4 | Estimated_CLV | 0.0963 | Predicted customer lifetime value |
| 5 | tenure | 0.0747 | Tenure inversely correlated with churn |
| 6 | Contract | 0.0690 | Contract type strongly separates churners |
| 7 | Contract_Length | 0.0546 | Duration-based contract representation |
| 8 | OnlineSecurity | 0.0412 | Service adoption signal |
| 9 | PaymentMethod | 0.0361 | Payment friction correlates with churn |
| 10 | InternetService | 0.0286 | Service type indicates competitive exposure |

---

## Business Interpretation

| ML Finding | Business Implication | Recommended Action |
|------------|---------------------|-------------------|
| High monthly charges → Higher churn | Price sensitivity is real | Bundle discounts, value-add services |
| Low tenure → Higher churn | First 12 months are highest risk | Proactive onboarding, loyalty milestones |
| Month-to-month contract → Higher churn | Contract flexibility enables easy exit | Contract upgrade campaigns with incentives |
| Fiber optic → Higher churn | Competitive market pressure | Service quality improvement, NPS tracking |
| Electronic check → Higher churn | Payment friction signals dissatisfaction | Auto-pay migration campaigns |

---

## Model Persistence

All three trained models are serialized with `pickle` to `models/`:

```
models/
├── logistic_regression.pkl    # Best model (1.5 KB)
├── random_forest.pkl          # Ensemble (17.4 MB — 100 trees)
└── gradient_boosting.pkl      # Boosting (135 KB)
```

### Loading a Saved Model

```python
import pickle
from pathlib import Path

model_path = Path("models/logistic_regression.pkl")
with open(model_path, "rb") as f:
    model = pickle.load(f)

# Score new customers
predictions = model.predict(X_new)
probabilities = model.predict_proba(X_new)[:, 1]
```

---

## Output Files

| File | Location | Description |
|------|----------|-------------|
| `Customer_Predictions.csv` | `data/processed/` | All 7,043 customers + `Predicted_Churn` column |
| `feature_importance.png` | `visualizations/` | Top 10 features bar chart |
| `confusion_matrix.png` | `visualizations/` | 3-model side-by-side confusion matrices |
| `model_report.md` | `reports/` | Complete model evaluation report |
| `model.log` | `logs/` | Full training & evaluation log |

---

## Reproducibility

All randomness in this module is controlled by `RANDOM_SEED = 42` (defined in `config/settings.py`). This seed is passed to:

- `train_test_split(stratify=y, random_state=42)` — consistent data split
- `LogisticRegression(random_state=42)` — solver initialization
- `RandomForestClassifier(random_state=42)` — tree bootstrap sampling
- `GradientBoostingClassifier(random_state=42)` — boosting initialization

**Re-running `python src/08_churn_prediction.py` will produce identical results.**

---

## Limitations & Future Improvements

| Limitation | Suggested Improvement |
|------------|----------------------|
| No hyperparameter tuning | Implement GridSearchCV or Optuna |
| Label encoding only | Try one-hot encoding for non-ordinal categoricals |
| No cross-validation | Add k-fold CV for more robust performance estimates |
| No SHAP explainability | Integrate SHAP for per-customer explanations |
| Static model | Add scheduled retraining with Airflow/Prefect |
| LR is linear | Consider XGBoost/LightGBM for potential uplift |

---

*Generated by `src/08_churn_prediction.py` — Phase 4 of the Customer Churn Analytics Platform*
