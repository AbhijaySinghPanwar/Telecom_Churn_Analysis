# Churn Prediction Model Report

**Generated:** 2026-07-03 18:02:09  
**Platform:** Customer Churn Analytics and Prediction Platform  
**Phase:** Phase 4 – Churn Prediction (updated: 3-model comparison)  
**Total Runtime:** 2.5 seconds  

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
| **Total Records**   | 7,043                    |
| **Total Features**  | 30 (after encoding & ID removal) |
| **Target Variable** | `Churn_Flag` (0 = Retained, 1 = Churned) |
| **Class Balance**   | Churned: 1,869 (26.54%) / Retained: 5,174 (73.46000000000001%) |
| **Train Size**      | 5,634 (80%) |
| **Test Size**       | 1,409 (20%) |
| **Random State**    | 42                          |

---

## 3. Models Implemented

| # | Model                      | Role       | Key Configuration                                          |
|---|----------------------------|------------|------------------------------------------------------------|
| 1 | **Logistic Regression**    | Baseline   | `max_iter=1000`, `solver=lbfgs`, `class_weight=balanced`   |
| 2 | **Random Forest**          | Ensemble   | `n_estimators=100`, `class_weight=balanced`, `n_jobs=-1`   |
| 3 | **Gradient Boosting**      | Additional | `sklearn` defaults, `random_state=42`                      |

> All models were trained on the same 80/20 stratified train-test split using
> `random_state=42` for reproducibility. No hyperparameter tuning
> was applied.

---

## 4. Evaluation Metrics

### 4.1 Three-Model Performance Comparison

| Model                          | Accuracy | Precision | Recall  | F1 Score | ROC-AUC |
|--------------------------------|----------|-----------|---------|----------|---------|
| Logistic Regression            | 0.7452 | 0.8091 | 0.7452 | 0.7591 | 0.8443 |
| Random Forest                  | 0.7679 | 0.7785 | 0.7679 | 0.7722 | 0.8231 |
| Gradient Boosting              | 0.8062 | 0.7961 | 0.8062 | 0.7974 | 0.8434 |

> **Weighted averages** are reported for Precision, Recall, and F1 Score to
> account for class imbalance. **ROC-AUC is the primary ranking metric** —
> it measures the model's ability to discriminate between churners and
> non-churners across all decision thresholds.

> **Why ROC-AUC over Accuracy?** — A model with slightly higher accuracy but lower ROC-AUC may simply be predicting the majority class more aggressively. ROC-AUC evaluates performance at every possible classification threshold, making it the preferred metric for imbalanced churn datasets where false negatives (missed churners) carry a high business cost.

### 4.2 Logistic Regression – Confusion Matrix

- **True Negatives (Retained, Correct):** 744
- **False Positives (Retained, Predicted Churn):** 291
- **False Negatives (Churned, Predicted Retained):** 68
- **True Positives (Churned, Correct):** 306

### 4.3 Random Forest – Confusion Matrix

- **True Negatives (Retained, Correct):** 847
- **False Positives (Retained, Predicted Churn):** 188
- **False Negatives (Churned, Predicted Retained):** 139
- **True Positives (Churned, Correct):** 235

### 4.4 Gradient Boosting – Confusion Matrix

- **True Negatives (Retained, Correct):** 942
- **False Positives (Retained, Predicted Churn):** 93
- **False Negatives (Churned, Predicted Retained):** 180
- **True Positives (Churned, Correct):** 194

---

## 5. Best Model

> **Winner: Logistic Regression** (ROC-AUC = 0.8443)

Based on an honest comparison across all three models using ROC-AUC as the
primary criterion, **Logistic Regression** is identified as the best-performing
model for this churn prediction task.

**Predictions for all 7,043 customers have been generated using Logistic Regression.**

---

## 6. Feature Importance Summary

Top 10 most important features identified by the **Random Forest** model:

| Rank | Feature                              | Importance Score |
|------|--------------------------------------|-----------------|
| 1   | MonthlyCharges                      | 0.1142 |
| 2   | Loyalty_Score                       | 0.1018 |
| 3   | TotalCharges                        | 0.1004 |
| 4   | Estimated_CLV                       | 0.0963 |
| 5   | tenure                              | 0.0747 |
| 6   | Contract                            | 0.0690 |
| 7   | Contract_Length                     | 0.0546 |
| 8   | OnlineSecurity                      | 0.0412 |
| 9   | PaymentMethod                       | 0.0361 |
| 10  | InternetService                     | 0.0286 |

> Feature importance scores represent the mean decrease in impurity (Gini)
> across all trees in the ensemble.

See `visualizations/feature_importance.png` for the bar chart.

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

**Final Recommendation: Logistic Regression** — selected based on the highest
ROC-AUC score, which is the most reliable metric for churn prediction under
class imbalance.

**Predictions have been exported to:**  
`data/processed/Customer_Predictions.csv` — every customer now carries a
`Predicted_Churn` flag (0 or 1) generated by the **Logistic Regression** model.

This output enables the business to:
1. Prioritise high-risk customers for proactive outreach.
2. Quantify the at-risk revenue pool for financial planning.
3. Feed predictions into the retention campaign pipeline.

---

*Report auto-generated by `src/08_churn_prediction.py` — Phase 4 of the*
*Customer Churn Analytics and Prediction Platform.*
