# Data Quality Report

## 3. Missing Value Analysis

- **Total Missing Values**: 0
- **Missing Percentage (overall)**: 0.0%

No missing values detected in the dataset.

## 4. Duplicate Analysis

- **Duplicate Rows (All columns)**: 0
- **Duplicate Customer IDs**: 0

### Recommendations
- No duplicates found. Data is unique at the row level.

## 5. Data Type Validation

### Issues Detected
- **SeniorCitizen**: Detected as numeric, but it is boolean/categorical (0/1).

### Columns Requiring Conversion
- Check numerical variables currently stored as objects and map categorical numerical indicators to categories.

## 9. Blank String Analysis

| Column Name | Empty/Whitespace Strings | 'Unknown' / 'NA' / 'NULL' |
|---|---|---|
| TotalCharges | 11 | 0 |

## 10. Outlier Detection (IQR Method)

| Column Name | Outlier Count | Outlier Percentage |
|---|---|---|
| SeniorCitizen | 1142 | 16.21% |

### Recommendations
- Do NOT remove outliers at this stage without domain validation.
- Investigate whether outliers are valid business cases.

## 11. Business Rule Validation

### Logic Checks

- **MonthlyCharges >= 0**: PASS
- **tenure >= 0**: PASS
- **Churn only contains Yes/No**: PASS
- **customerID should be unique**: PASS

## 12. Data Quality Score

### Overall Score: **92.0 / 100**

- **Completeness**: Evaluated based on missing values.
- **Uniqueness**: Evaluated based on duplicate records.
- **Validity**: Evaluated based on type correctness and blank strings.
- **Consistency/Accuracy**: Evaluated against telecom business rules.

### Recommendations for Improvement
- Handle any missing values via imputation or removal.
- Standardize and clean hidden empty strings and whitespaces.
- Convert numerical metrics stored as text to float or int.

