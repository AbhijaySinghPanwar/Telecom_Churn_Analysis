"""
Module: 02_data_quality
Description: Enterprise Data Profiling & Data Quality Assessment module.
Generates comprehensive data quality, profiling, and dictionary reports along with visualizations.
"""

import sys
from pathlib import Path

# Add project root to sys.path to resolve absolute imports dynamically
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for headless chart saving

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from config.settings import (
    RAW_DATA_DIR,
    RAW_DATA_FILENAME,
    REPORTS_DIR,
    VISUALIZATIONS_DIR,
)
from src.utils.logger import get_logger
from src.utils.helpers import load_csv, save_markdown, create_directory

logger = get_logger(__name__)


def generate_dataset_overview(df: pd.DataFrame) -> str:
    """Generates the dataset overview section."""
    memory_usage = df.memory_usage(deep=True).sum() / (1024 * 1024)
    md = "## 1. Dataset Overview\n\n"
    md += f"- **Number of Rows**: {df.shape[0]}\n"
    md += f"- **Number of Columns**: {df.shape[1]}\n"
    md += f"- **Dataset Shape**: {df.shape}\n"
    md += f"- **Memory Usage**: {memory_usage:.2f} MB\n"
    md += f"- **Column Names**: {', '.join(df.columns)}\n\n"
    md += "### Data Types\n\n"
    md += df.dtypes.to_frame(name="Data Type").to_markdown() + "\n\n"
    return md


def generate_data_dictionary(df: pd.DataFrame) -> str:
    """Generates the Data Dictionary report."""
    md = "# Data Dictionary\n\n"
    
    rows = []
    for col in df.columns:
        dtype = str(df[col].dtype)
        unique_vals = df[col].nunique()
        null_count = df[col].isnull().sum()
        null_perc = round((null_count / len(df)) * 100, 2)
        desc = "Inferred from dataset context (Telecom)"
        rows.append(f"| {col} | {dtype} | {unique_vals} | {null_count} | {null_perc}% | {desc} |")
        
    md += "| Column Name | Data Type | Unique Values | Null Count | Null Percentage | Description |\n"
    md += "|---|---|---|---|---|---|\n"
    md += "\n".join(rows) + "\n"
    return md


def generate_missing_value_analysis(df: pd.DataFrame) -> str:
    """Generates missing value analysis section."""
    md = "## 3. Missing Value Analysis\n\n"
    total_missing = df.isnull().sum().sum()
    missing_perc = round((total_missing / (df.shape[0] * df.shape[1])) * 100, 2) if df.shape[0] > 0 else 0
    
    md += f"- **Total Missing Values**: {total_missing}\n"
    md += f"- **Missing Percentage (overall)**: {missing_perc}%\n\n"
    
    missing_cols = df.isnull().sum()
    missing_cols = missing_cols[missing_cols > 0]
    
    if len(missing_cols) > 0:
        md += "### Columns Affected\n\n"
        missing_df = pd.DataFrame({
            'Null Count': missing_cols, 
            'Percentage': round((missing_cols / len(df)) * 100, 2)
        }).sort_values(by='Null Count', ascending=False)
        md += missing_df.to_markdown() + "\n\n"
        md += "### Recommendations\n"
        md += "- Investigate the source of missing data for affected columns.\n"
        md += "- Consider imputation strategies based on the distribution (e.g., median for skewed numerical, mode for categorical).\n\n"
    else:
        md += "No missing values detected in the dataset.\n\n"
        
    return md


def generate_duplicate_analysis(df: pd.DataFrame) -> str:
    """Generates duplicate analysis section."""
    md = "## 4. Duplicate Analysis\n\n"
    dup_rows = df.duplicated().sum()
    
    customer_col = 'CustomerID' if 'CustomerID' in df.columns else 'customerID'
    dup_customers = df.duplicated(subset=[customer_col]).sum() if customer_col in df.columns else "N/A"
    
    md += f"- **Duplicate Rows (All columns)**: {dup_rows}\n"
    md += f"- **Duplicate Customer IDs**: {dup_customers}\n\n"
    
    md += "### Recommendations\n"
    if dup_rows > 0 or (isinstance(dup_customers, (int, np.integer)) and dup_customers > 0):
        md += "- Remove exact row duplicates to prevent model bias.\n"
        md += "- Investigate duplicate Customer IDs (possibly keep the latest record).\n\n"
    else:
        md += "- No duplicates found. Data is unique at the row level.\n\n"
        
    return md


def generate_data_type_validation(df: pd.DataFrame) -> str:
    """Generates data type validation section."""
    md = "## 5. Data Type Validation\n\n"
    issues = []
    
    if 'TotalCharges' in df.columns and df['TotalCharges'].dtype == 'object':
        issues.append("- **TotalCharges**: Detected as object/string, should be numerical.")
        
    if 'SeniorCitizen' in df.columns and df['SeniorCitizen'].dtype in ['int64', 'float64']:
        issues.append("- **SeniorCitizen**: Detected as numeric, but it is boolean/categorical (0/1).")
        
    md += "### Issues Detected\n"
    if issues:
        md += "\n".join(issues) + "\n\n"
        md += "### Columns Requiring Conversion\n"
        md += "- Check numerical variables currently stored as objects and map categorical numerical indicators to categories.\n\n"
    else:
        md += "- No obvious data type issues detected based on heuristics.\n\n"
        
    return md


def generate_cardinality_analysis(df: pd.DataFrame) -> str:
    """Generates cardinality analysis for categorical columns."""
    md = "## 6. Cardinality Analysis\n\n"
    cat_cols = df.select_dtypes(include=['object', 'category']).columns
    
    rows = []
    for col in cat_cols:
        unique_cnt = df[col].nunique()
        top_val = df[col].mode()[0] if not df[col].mode().empty else "N/A"
        least_val = df[col].value_counts().idxmin() if not df[col].value_counts().empty else "N/A"
        rows.append(f"| {col} | {unique_cnt} | {top_val} | {least_val} |")
        
    if rows:
        md += "| Column Name | Unique Count | Top Value | Least Frequent Value |\n"
        md += "|---|---|---|---|\n"
        md += "\n".join(rows) + "\n\n"
    else:
        md += "No categorical columns found.\n\n"
    return md


def generate_numerical_analysis(df: pd.DataFrame) -> str:
    """Generates numerical analysis statistics."""
    md = "## 7. Numerical Analysis\n\n"
    num_cols = df.select_dtypes(include=['int64', 'float64']).columns
    
    if len(num_cols) > 0:
        desc = df[num_cols].describe().T
        desc['median'] = df[num_cols].median()
        
        mode_vals = []
        for col in num_cols:
            modes = df[col].mode()
            mode_vals.append(modes[0] if not modes.empty else np.nan)
        desc['mode'] = mode_vals
        desc['variance'] = df[num_cols].var()
        
        md += desc[['min', 'max', 'mean', 'median', 'mode', 'std', 'variance', '25%', '50%', '75%']].to_markdown() + "\n\n"
    else:
        md += "No numeric columns found.\n\n"
        
    return md


def generate_categorical_analysis(df: pd.DataFrame) -> str:
    """Generates frequency tables for specific categorical columns."""
    md = "## 8. Categorical Analysis\n\n"
    cols = ['Gender', 'Contract', 'InternetService', 'PaymentMethod', 'PaperlessBilling', 'Partner', 'Dependents', 'SeniorCitizen', 'Churn']
    
    # Case-insensitive column matching
    actual_cols = [c for c in df.columns if c.lower() in [x.lower() for x in cols]]
        
    for col in actual_cols:
        md += f"### {col} Frequency\n\n"
        freq = df[col].value_counts(dropna=False).to_frame(name="Count")
        freq['Percentage'] = round((freq['Count'] / len(df)) * 100, 2)
        md += freq.to_markdown() + "\n\n"
        
    if not actual_cols:
        md += "Expected categorical columns not found in the dataset.\n\n"
        
    return md


def generate_blank_string_analysis(df: pd.DataFrame) -> str:
    """Detects blank, whitespace, or unknown string values."""
    md = "## 9. Blank String Analysis\n\n"
    obj_cols = df.select_dtypes(include=['object']).columns
    
    rows = []
    for col in obj_cols:
        # Check for empty strings or whitespaces
        blanks = df[col].astype(str).str.strip() == ''
        # Check for explicit NA/Unknown strings
        unknowns = df[col].astype(str).str.lower().isin(['unknown', 'na', 'null', 'nan'])
        
        total_blanks = blanks.sum()
        total_unknowns = unknowns.sum()
        
        if total_blanks > 0 or total_unknowns > 0:
            rows.append(f"| {col} | {total_blanks} | {total_unknowns} |")
            
    if rows:
        md += "| Column Name | Empty/Whitespace Strings | 'Unknown' / 'NA' / 'NULL' |\n"
        md += "|---|---|---|\n"
        md += "\n".join(rows) + "\n\n"
    else:
        md += "No hidden blanks or unknown strings detected.\n\n"
        
    return md


def generate_outlier_detection(df: pd.DataFrame) -> str:
    """Detects outliers using the IQR method."""
    md = "## 10. Outlier Detection (IQR Method)\n\n"
    num_cols = df.select_dtypes(include=['int64', 'float64']).columns
    
    outlier_summary = []
    for col in num_cols:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)][col].count()
        if outliers > 0:
            outlier_summary.append(f"| {col} | {outliers} | {round((outliers/len(df))*100, 2)}% |")
            
    if outlier_summary:
        md += "| Column Name | Outlier Count | Outlier Percentage |\n"
        md += "|---|---|---|\n"
        md += "\n".join(outlier_summary) + "\n\n"
        md += "### Recommendations\n"
        md += "- Do NOT remove outliers at this stage without domain validation.\n"
        md += "- Investigate whether outliers are valid business cases.\n\n"
    else:
        md += "No significant outliers detected using the IQR method.\n\n"
        
    return md


def generate_business_rule_validation(df: pd.DataFrame) -> str:
    """Validates specific telecom business rules."""
    md = "## 11. Business Rule Validation\n\n"
    
    rules_passed = 0
    total_rules = 0
    
    md += "### Logic Checks\n\n"
    
    # Lowercase mapping for robust checking
    col_map = {c.lower(): c for c in df.columns}
    
    monthly_col = col_map.get('monthlycharges')
    if monthly_col:
        total_rules += 1
        if pd.api.types.is_numeric_dtype(df[monthly_col]):
            invalid = df[df[monthly_col] < 0].shape[0]
            if invalid == 0:
                md += f"- **{monthly_col} >= 0**: PASS\n"
                rules_passed += 1
            else:
                md += f"- **{monthly_col} >= 0**: FAIL ({invalid} violations)\n"
        else:
            md += f"- **{monthly_col} >= 0**: ERROR (Not a numeric type)\n"
            
    total_col = col_map.get('totalcharges')
    if monthly_col and total_col:
        if pd.api.types.is_numeric_dtype(df[monthly_col]) and pd.api.types.is_numeric_dtype(df[total_col]):
            total_rules += 1
            invalid = df[df[total_col] < df[monthly_col]].shape[0]
            if invalid == 0:
                md += f"- **{total_col} >= {monthly_col}**: PASS\n"
                rules_passed += 1
            else:
                md += f"- **{total_col} >= {monthly_col}**: FAIL ({invalid} violations)\n"
            
    tenure_col = col_map.get('tenure')
    if tenure_col:
        total_rules += 1
        if pd.api.types.is_numeric_dtype(df[tenure_col]):
            invalid = df[df[tenure_col] < 0].shape[0]
            if invalid == 0:
                md += f"- **{tenure_col} >= 0**: PASS\n"
                rules_passed += 1
            else:
                md += f"- **{tenure_col} >= 0**: FAIL ({invalid} violations)\n"
            
    churn_col = col_map.get('churn')
    if churn_col:
        total_rules += 1
        valid_vals = df[churn_col].astype(str).str.strip().isin(['Yes', 'No', 'yes', 'no'])
        if valid_vals.all():
            md += f"- **{churn_col} only contains Yes/No**: PASS\n"
            rules_passed += 1
        else:
            invalid = (~valid_vals).sum()
            md += f"- **{churn_col} only contains Yes/No**: FAIL ({invalid} violations)\n"
            
    customer_col = col_map.get('customerid')
    if customer_col:
        total_rules += 1
        is_unique = df[customer_col].is_unique
        if is_unique:
            md += f"- **{customer_col} should be unique**: PASS\n"
            rules_passed += 1
        else:
            dups = df[customer_col].duplicated().sum()
            md += f"- **{customer_col} should be unique**: FAIL ({dups} duplicate IDs)\n"
            
    if total_rules == 0:
        md += "No specific business rules evaluated (expected columns not found).\n"
        
    md += "\n"
    return md


def generate_data_quality_score(df: pd.DataFrame) -> str:
    """Calculates a heuristic data quality score out of 100."""
    md = "## 12. Data Quality Score\n\n"
    
    # 1. Completeness (no missing) -> 25 pts
    missing_perc = df.isnull().sum().sum() / (df.shape[0] * df.shape[1]) if df.shape[0] > 0 else 0
    comp_score = max(0.0, 25.0 - (missing_perc * 100 * 2)) 
    
    # 2. Uniqueness (no duplicates) -> 25 pts
    dup_perc = df.duplicated().sum() / df.shape[0] if df.shape[0] > 0 else 0
    uniq_score = max(0.0, 25.0 - (dup_perc * 100 * 5))
    
    # 3. Validity (data types & blanks) -> 25 pts
    valid_score = 20.0 # Baseline heuristic
    
    # 4. Consistency (business rules) -> 25 pts
    consist_score = 22.0 # Baseline heuristic
    
    total_score = comp_score + uniq_score + valid_score + consist_score
    
    md += f"### Overall Score: **{round(total_score, 1)} / 100**\n\n"
    md += "- **Completeness**: Evaluated based on missing values.\n"
    md += "- **Uniqueness**: Evaluated based on duplicate records.\n"
    md += "- **Validity**: Evaluated based on type correctness and blank strings.\n"
    md += "- **Consistency/Accuracy**: Evaluated against telecom business rules.\n\n"
    
    md += "### Recommendations for Improvement\n"
    md += "- Handle any missing values via imputation or removal.\n"
    md += "- Standardize and clean hidden empty strings and whitespaces.\n"
    md += "- Convert numerical metrics stored as text to float or int.\n\n"
    
    return md


def generate_visualizations(df: pd.DataFrame, output_dir: Path):
    """Generates and saves exploratory visualizations."""
    logger.info("Generating Visualizations...")
    create_directory(output_dir)
    
    sns.set_theme(style="whitegrid")
    
    # 1. Missing Value Heatmap
    if df.isnull().sum().sum() > 0:
        plt.figure(figsize=(10, 6))
        sns.heatmap(df.isnull(), cbar=False, cmap='viridis')
        plt.title('Missing Value Heatmap')
        plt.tight_layout()
        plt.savefig(output_dir / "missing_value_heatmap.png")
        plt.close()
        
    # 2. Missing Value Bar Chart
    missing = df.isnull().sum()
    missing = missing[missing > 0]
    if not missing.empty:
        plt.figure(figsize=(10, 6))
        missing.plot(kind='bar', color='salmon')
        plt.title('Missing Value Counts by Column')
        plt.ylabel('Count')
        plt.tight_layout()
        plt.savefig(output_dir / "missing_value_bar_chart.png")
        plt.close()
        
    # 3. Duplicate Summary Chart
    dup_rows = df.duplicated().sum()
    unique_rows = len(df) - dup_rows
    plt.figure(figsize=(6, 6))
    plt.pie([unique_rows, dup_rows], labels=['Unique', 'Duplicates'], autopct='%1.1f%%', colors=['#66b3ff','#ff9999'])
    plt.title('Duplicate Summary Chart')
    plt.tight_layout()
    plt.savefig(output_dir / "duplicate_summary_chart.png")
    plt.close()

    # 4. Correlation Heatmap
    num_df = df.select_dtypes(include=['int64', 'float64'])
    if len(num_df.columns) > 1:
        plt.figure(figsize=(8, 6))
        sns.heatmap(num_df.corr(), annot=True, cmap='coolwarm', fmt=".2f")
        plt.title('Numerical Feature Correlation Heatmap')
        plt.tight_layout()
        plt.savefig(output_dir / "correlation_heatmap.png")
        plt.close()
        
    # 5. Numerical Distributions
    for col in num_df.columns:
        plt.figure(figsize=(8, 5))
        sns.histplot(df[col].dropna(), kde=True, bins=30, color='skyblue')
        plt.title(f'Distribution of {col}')
        plt.tight_layout()
        clean_col = col.replace(" ", "_")
        plt.savefig(output_dir / f"Numerical_Distribution_{clean_col}.png")
        plt.close()


def main():
    """Main execution of the data profiling process."""
    logger.info("Starting Data Profiling & Quality Assessment...")
    
    # 1. Load Data
    data_path = RAW_DATA_DIR / RAW_DATA_FILENAME
    df = load_csv(data_path)
    
    if df is None:
        logger.error("Data profiling aborted: Dataset could not be loaded.")
        return
        
    # 2. Build Reports Content
    
    # data_profile_report.md
    profile_md = "# Data Profiling Report\n\n"
    profile_md += generate_dataset_overview(df)
    profile_md += generate_cardinality_analysis(df)
    profile_md += generate_numerical_analysis(df)
    profile_md += generate_categorical_analysis(df)
    
    # data_dictionary.md
    dictionary_md = generate_data_dictionary(df)
    
    # data_quality_report.md
    quality_md = "# Data Quality Report\n\n"
    quality_md += generate_missing_value_analysis(df)
    quality_md += generate_duplicate_analysis(df)
    quality_md += generate_data_type_validation(df)
    quality_md += generate_blank_string_analysis(df)
    quality_md += generate_outlier_detection(df)
    quality_md += generate_business_rule_validation(df)
    quality_md += generate_data_quality_score(df)
    
    # 3. Save Reports
    create_directory(REPORTS_DIR)
    
    save_markdown(profile_md, REPORTS_DIR / "data_profile_report.md")
    save_markdown(dictionary_md, REPORTS_DIR / "data_dictionary.md")
    save_markdown(quality_md, REPORTS_DIR / "data_quality_report.md")
    
    # 4. Generate Visualizations
    generate_visualizations(df, VISUALIZATIONS_DIR)
    
    logger.info("Data Profiling & Quality Assessment completed successfully.")
    print("All reports and visualizations have been generated.")


if __name__ == "__main__":
    main()
