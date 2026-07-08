"""
Module: 03_data_cleaning
Phase:  Phase 2 – Step 3
Description:
    Enterprise-grade ETL Data Cleaning Pipeline for the Customer Churn Analytics
    and Prediction Platform.

    Reads raw data → applies ordered cleaning steps → exports a validated,
    analytics-ready Customer_Clean.csv while preserving the original dataset.

Author  : Tech Mahindra – Senior Data Engineering Team
Standard: PEP-8, type hints, modular functions, full logging
"""

import sys
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple

# ── Resolve project root so all absolute imports work regardless of CWD ──────
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np
import pandas as pd

from config.settings import (
    RAW_DATA_DIR,
    RAW_DATA_FILENAME,
    PROCESSED_DATA_DIR,
    CLEAN_DATA_FILENAME,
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
    validate_file_exists,
)

# ── Module-level logger ───────────────────────────────────────────────────────
logger = get_logger(__name__)

# ── Known numeric columns (used only for targeted type-casting) ───────────────
_NUMERIC_COLS_TO_CAST: list[str] = ["TotalCharges"]
_VALIDATED_NUMERIC: list[str] = ["MonthlyCharges", "TotalCharges", "tenure"]
_TARGET_COLUMN: str = "Churn"
_CUSTOMER_ID_COL: str = "customerID"


# =============================================================================
# HELPER: Audit structure
# =============================================================================

class CleaningAudit:
    """
    Lightweight audit tracker.  Each cleaning step appends a record so the
    final report can be generated without re-analysing the DataFrame.
    """

    def __init__(self) -> None:
        self.start_time: datetime = datetime.now()
        self.steps: list[dict] = []
        self.initial_shape: Tuple[int, int] = (0, 0)
        self.final_shape: Tuple[int, int] = (0, 0)

    def record(self, step: str, detail: str) -> None:
        """Append one audit record and log it."""
        entry = {"step": step, "detail": detail}
        self.steps.append(entry)
        logger.info(f"[AUDIT] {step}: {detail}")

    def summary_md(self) -> str:
        """Render the full cleaning report as a Markdown string."""
        elapsed = (datetime.now() - self.start_time).total_seconds()
        rows_removed = self.initial_shape[0] - self.final_shape[0]

        md = "# Data Cleaning Report\n\n"
        md += "## Executive Summary\n\n"
        md += (
            f"| Metric | Value |\n"
            f"|---|---|\n"
            f"| **Run Date** | {self.start_time.strftime('%Y-%m-%d %H:%M:%S')} |\n"
            f"| **Elapsed Time** | {elapsed:.2f} seconds |\n"
            f"| **Initial Shape** | {self.initial_shape[0]:,} rows × {self.initial_shape[1]} columns |\n"
            f"| **Final Shape** | {self.final_shape[0]:,} rows × {self.final_shape[1]} columns |\n"
            f"| **Rows Removed** | {rows_removed:,} |\n"
            f"| **Output File** | `data/processed/Customer_Clean.csv` |\n\n"
        )

        md += "## Cleaning Steps\n\n"
        md += "| Step | Detail |\n|---|---|\n"
        for entry in self.steps:
            md += f"| {entry['step']} | {entry['detail']} |\n"

        md += "\n## Recommendations\n\n"
        md += (
            "- Validate TotalCharges imputation against CRM source data.\n"
            "- SeniorCitizen is stored as 0/1 integer; consider converting to "
            "categorical ('Yes'/'No') during feature engineering.\n"
            "- Periodically re-run this pipeline when new raw data is received "
            "to maintain data freshness.\n"
        )
        return md


# =============================================================================
# STEP 1 – Load raw data
# =============================================================================

def step1_load_data(raw_path: Path) -> Optional[pd.DataFrame]:
    """
    Load the raw CSV using the project helper.
    Returns None (and logs) if the file cannot be loaded.

    Args:
        raw_path (Path): Absolute path to Customer.csv.

    Returns:
        Optional[pd.DataFrame]: Loaded DataFrame or None on failure.
    """
    print_section("STEP 1 – Load Raw Data")
    df = load_csv(raw_path)
    if df is None:
        logger.error("Dataset could not be loaded.  Aborting pipeline.")
    else:
        logger.info(f"Raw dataset loaded: {df.shape[0]:,} rows × {df.shape[1]} columns.")
    return df


# =============================================================================
# STEP 2 – Working copy
# =============================================================================

def step2_create_working_copy(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create a deep copy of the raw DataFrame so the original is never mutated.

    Args:
        df (pd.DataFrame): The original loaded DataFrame.

    Returns:
        pd.DataFrame: An independent deep copy.
    """
    print_section("STEP 2 – Working Copy")
    df_clean = df.copy(deep=True)
    logger.info("Working copy created.  Original DataFrame will not be modified.")
    return df_clean


# =============================================================================
# STEP 3 – Duplicate rows
# =============================================================================

def step3_remove_duplicate_rows(
    df: pd.DataFrame, audit: CleaningAudit
) -> pd.DataFrame:
    """
    Detect and remove fully duplicate rows.

    Args:
        df (pd.DataFrame): Working copy.
        audit (CleaningAudit): Audit tracker.

    Returns:
        pd.DataFrame: DataFrame with duplicates removed.
    """
    print_section("STEP 3 – Duplicate Row Removal")
    total = len(df)
    dup_count = int(df.duplicated().sum())
    dup_pct = round((dup_count / total) * 100, 4) if total > 0 else 0.0

    logger.info(f"Duplicate rows found: {dup_count} ({dup_pct}%)")

    if dup_count > 0:
        df = df.drop_duplicates().reset_index(drop=True)
        logger.info(f"Duplicate rows removed.  Remaining rows: {len(df):,}")
        audit.record(
            "Duplicate Rows Removed",
            f"{dup_count} rows removed ({dup_pct}% of raw data)",
        )
    else:
        logger.info("No duplicate rows detected.")
        audit.record("Duplicate Rows", "None found – no action required")

    return df


# =============================================================================
# STEP 4 – Duplicate Customer IDs
# =============================================================================

def step4_handle_duplicate_ids(
    df: pd.DataFrame, audit: CleaningAudit
) -> pd.DataFrame:
    """
    Check for and resolve duplicate Customer IDs by keeping the first
    occurrence of each ID.

    Args:
        df (pd.DataFrame): Working copy.
        audit (CleaningAudit): Audit tracker.

    Returns:
        pd.DataFrame: DataFrame with unique Customer IDs.
    """
    print_section("STEP 4 – Duplicate Customer IDs")
    id_col = _CUSTOMER_ID_COL

    if id_col not in df.columns:
        msg = f"Column '{id_col}' not found.  Skipping ID deduplication."
        logger.warning(msg)
        audit.record("Duplicate Customer IDs", msg)
        return df

    dup_ids = int(df.duplicated(subset=[id_col]).sum())
    logger.info(f"Duplicate Customer IDs found: {dup_ids}")

    if dup_ids > 0:
        df = df.drop_duplicates(subset=[id_col], keep="first").reset_index(drop=True)
        logger.info(f"Kept first occurrence for each ID.  Remaining rows: {len(df):,}")
        audit.record(
            "Duplicate Customer IDs Removed",
            f"{dup_ids} duplicate IDs removed; first occurrence kept",
        )
    else:
        logger.info("All Customer IDs are unique.")
        audit.record("Duplicate Customer IDs", "All unique – no action required")

    return df


# =============================================================================
# STEP 5 – Missing values
# =============================================================================

def step5_handle_missing_values(
    df: pd.DataFrame, audit: CleaningAudit
) -> pd.DataFrame:
    """
    Detect and impute missing values.

    Strategy:
    - String columns with blank / whitespace-only values → convert to NaN.
    - Numeric columns  → impute with column median.
    - String/object columns → impute with column mode (first).

    Args:
        df (pd.DataFrame): Working copy.
        audit (CleaningAudit): Audit tracker.

    Returns:
        pd.DataFrame: DataFrame with missing values handled.
    """
    print_section("STEP 5 – Missing Value Treatment")

    # ── 5a. Convert blank strings to NaN across all object columns ────────────
    obj_cols = [c for c in df.columns if df[c].dtype == object or str(df[c].dtype) == "str"]
    blanks_converted = 0
    for col in obj_cols:
        mask = df[col].astype(str).str.strip() == ""
        count = int(mask.sum())
        if count > 0:
            df.loc[mask, col] = np.nan
            blanks_converted += count
            logger.info(f"  Blank strings -> NaN in '{col}': {count} cells")

    if blanks_converted > 0:
        audit.record(
            "Blank Strings Converted",
            f"{blanks_converted} blank/whitespace cells converted to NaN before imputation",
        )
    else:
        audit.record("Blank Strings", "No blank strings detected")

    # ── 5b. Report missing values ─────────────────────────────────────────────
    missing_series = df.isnull().sum()
    missing_cols = missing_series[missing_series > 0]
    total_missing = int(missing_series.sum())
    logger.info(f"Total missing cells after blank conversion: {total_missing}")

    if total_missing == 0:
        audit.record("Missing Values", "No missing values after blank conversion")
        return df

    for col, cnt in missing_cols.items():
        pct = round((cnt / len(df)) * 100, 3)
        logger.info(f"  '{col}': {cnt} missing ({pct}%)")

    # ── 5c. Impute ────────────────────────────────────────────────────────────
    imputed_cols: list[str] = []

    for col in df.columns:
        null_count = int(df[col].isnull().sum())
        if null_count == 0:
            continue

        col_dtype = str(df[col].dtype)
        is_numeric = col_dtype in ("int64", "float64", "Int64", "Float64")

        # Columns that *should* be numeric but are currently stored as str
        # will be cast in Step 7; handle their blanks here with median-after-cast.
        # For now, cast them temporarily to detect numeric values.
        if col in _NUMERIC_COLS_TO_CAST and not is_numeric:
            temp = pd.to_numeric(df[col], errors="coerce")
            median_val = temp.median()
            df[col] = temp  # promote to float now; Step 7 will validate
            df[col] = df[col].fillna(median_val)
            logger.info(
                f"  '{col}' cast to numeric; {null_count} NaN -> median ({median_val:.2f})"
            )
            imputed_cols.append(f"{col} (median={median_val:.2f})")
        elif is_numeric:
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)
            logger.info(f"  '{col}' numeric imputed → median ({median_val:.2f})")
            imputed_cols.append(f"{col} (median={median_val:.2f})")
        else:
            mode_series = df[col].mode()
            if mode_series.empty:
                df[col] = df[col].fillna("Unknown")
                logger.info(f"  '{col}' categorical imputed → 'Unknown' (no mode)")
                imputed_cols.append(f"{col} (Unknown – no mode)")
            else:
                mode_val = mode_series.iloc[0]
                df[col] = df[col].fillna(mode_val)
                logger.info(f"  '{col}' categorical imputed → mode ('{mode_val}')")
                imputed_cols.append(f"{col} (mode='{mode_val}')")

    audit.record(
        "Missing Values Imputed",
        f"Total missing cells treated: {total_missing}; "
        f"Columns: {', '.join(imputed_cols) if imputed_cols else 'None'}",
    )
    return df


# =============================================================================
# STEP 6 – Text cleaning
# =============================================================================

def step6_clean_text_columns(
    df: pd.DataFrame, audit: CleaningAudit
) -> pd.DataFrame:
    """
    Standardise all string/object columns:
    - Strip leading/trailing whitespace.
    - Title-case 'Yes'/'No' variants for consistency.
    - Collapse multiple internal spaces.

    Args:
        df (pd.DataFrame): Working copy.
        audit (CleaningAudit): Audit tracker.

    Returns:
        pd.DataFrame: DataFrame with cleaned text columns.
    """
    print_section("STEP 6 – Text Column Standardisation")

    yes_no_map = {
        "yes": "Yes", "YES": "Yes", "Y": "Yes", "y": "Yes",
        "no": "No",  "NO": "No",  "N": "No",  "n": "No",
    }

    cleaned_cols: list[str] = []

    for col in df.columns:
        if str(df[col].dtype) not in ("object", "str", "string"):
            continue

        original = df[col].copy()

        # Strip & collapse whitespace
        df[col] = df[col].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
        df[col] = df[col].replace("nan", np.nan)  # re-introduce NaN after str conversion

        # Standardise Yes/No
        df[col] = df[col].replace(yes_no_map)

        changes = int((original != df[col]).sum())
        if changes > 0:
            cleaned_cols.append(f"{col} ({changes} cells)")
            logger.info(f"  Cleaned '{col}': {changes} cells modified")

    summary = ", ".join(cleaned_cols) if cleaned_cols else "No changes required"
    audit.record("Text Columns Cleaned", summary)
    logger.info(f"Text cleaning complete.  Columns modified: {len(cleaned_cols)}")
    return df


# =============================================================================
# STEP 7 – Numeric type validation & casting
# =============================================================================

def step7_validate_numeric_columns(
    df: pd.DataFrame, audit: CleaningAudit
) -> pd.DataFrame:
    """
    Ensure all expected numeric columns are cast to float64.
    Conversion failures are coerced to NaN, then imputed with the column median.

    Target columns: MonthlyCharges, TotalCharges, tenure.

    Args:
        df (pd.DataFrame): Working copy.
        audit (CleaningAudit): Audit tracker.

    Returns:
        pd.DataFrame: DataFrame with validated numeric columns.
    """
    print_section("STEP 7 – Numeric Type Validation")

    type_changes: list[str] = []

    for col in _VALIDATED_NUMERIC:
        if col not in df.columns:
            logger.warning(f"  Expected numeric column '{col}' not found.  Skipping.")
            continue

        before_dtype = str(df[col].dtype)
        df[col] = pd.to_numeric(df[col], errors="coerce")
        after_dtype = str(df[col].dtype)

        new_nulls = int(df[col].isnull().sum())
        if new_nulls > 0:
            median_val = df[col].median()
            df[col] = df[col].fillna(median_val)
            logger.info(
                f"  '{col}': {new_nulls} coercion failures imputed with median ({median_val:.2f})"
            )

        if before_dtype != after_dtype:
            type_changes.append(f"{col}: {before_dtype} → {after_dtype}")
            logger.info(f"  '{col}' dtype changed: {before_dtype} → {after_dtype}")
        else:
            logger.info(f"  '{col}' already {after_dtype} – validated OK")

    summary = ", ".join(type_changes) if type_changes else "No dtype changes required"
    audit.record("Numeric Type Validation", summary)
    return df


# =============================================================================
# STEP 8 – Business Rule Validation
# =============================================================================

def step8_business_rule_validation(
    df: pd.DataFrame, audit: CleaningAudit
) -> pd.DataFrame:
    """
    Validate and enforce core telecom business rules.
    Violations are logged as warnings; no rows are silently dropped.

    Rules checked:
    1. MonthlyCharges >= 0
    2. TotalCharges   >= 0
    3. tenure         >= 0
    4. CustomerID     is unique
    5. Churn          ∈ {'Yes', 'No'}

    Args:
        df (pd.DataFrame): Working copy.
        audit (CleaningAudit): Audit tracker.

    Returns:
        pd.DataFrame: DataFrame after rule enforcement.
    """
    print_section("STEP 8 – Business Rule Validation")

    violations: list[str] = []
    passes: list[str] = []

    # ── Rule 1–3: Non-negative numeric fields ─────────────────────────────────
    for col in ["MonthlyCharges", "TotalCharges", "tenure"]:
        if col not in df.columns:
            continue
        if not pd.api.types.is_numeric_dtype(df[col]):
            logger.warning(f"  '{col}' is not numeric – skipping range check.")
            violations.append(f"{col}: non-numeric, skipped")
            continue

        neg_mask = df[col] < 0
        neg_count = int(neg_mask.sum())
        if neg_count > 0:
            logger.warning(f"  VIOLATION: '{col}' has {neg_count} negative values → clamping to 0")
            df.loc[neg_mask, col] = 0
            violations.append(f"{col}: {neg_count} negative values clamped to 0")
        else:
            logger.info(f"  '{col}' >= 0: PASS")
            passes.append(f"{col} >= 0")

    # ── Rule 4: CustomerID uniqueness ─────────────────────────────────────────
    id_col = _CUSTOMER_ID_COL
    if id_col in df.columns:
        dups = int(df[id_col].duplicated().sum())
        if dups > 0:
            logger.warning(f"  VIOLATION: '{id_col}' has {dups} duplicates remaining.")
            violations.append(f"{id_col}: {dups} duplicates remaining after Step 4")
        else:
            logger.info(f"  '{id_col}' uniqueness: PASS")
            passes.append(f"{id_col} unique")

    # ── Rule 5: Churn values ──────────────────────────────────────────────────
    churn_col = _TARGET_COLUMN
    if churn_col in df.columns:
        valid_churn = {"Yes", "No"}
        invalid_mask = ~df[churn_col].isin(valid_churn)
        invalid_count = int(invalid_mask.sum())
        if invalid_count > 0:
            logger.warning(
                f"  VIOLATION: '{churn_col}' has {invalid_count} unexpected values: "
                f"{df.loc[invalid_mask, churn_col].unique().tolist()}"
            )
            violations.append(
                f"{churn_col}: {invalid_count} unexpected values"
            )
        else:
            logger.info(f"  '{churn_col}' values (Yes/No only): PASS")
            passes.append(f"{churn_col} in [Yes, No]")

    # ── Audit ─────────────────────────────────────────────────────────────────
    audit.record(
        "Business Rules - PASS",
        ", ".join(passes) if passes else "None",
    )
    audit.record(
        "Business Rules - VIOLATIONS",
        ", ".join(violations) if violations else "None",
    )
    logger.info(
        f"Business rule validation complete.  "
        f"Passed: {len(passes)}, Violations: {len(violations)}"
    )
    return df


# =============================================================================
# STEP 9 – Final validation
# =============================================================================

def step9_final_validation(df: pd.DataFrame, audit: CleaningAudit) -> bool:
    """
    Run a final quality gate before exporting.

    Checks:
    - No duplicate rows.
    - No duplicate Customer IDs.
    - All expected numeric columns are numeric dtype.
    - No unexpected NaN values remain.

    Args:
        df (pd.DataFrame): Cleaned DataFrame.
        audit (CleaningAudit): Audit tracker.

    Returns:
        bool: True if all checks pass, False if any critical check fails.
    """
    print_section("STEP 9 – Final Validation")
    all_passed = True

    # Duplicate rows
    dup_rows = int(df.duplicated().sum())
    status = "PASS" if dup_rows == 0 else f"FAIL ({dup_rows} duplicates)"
    logger.info(f"  Duplicate rows: {status}")
    audit.record("Final – Duplicate Rows", status)
    if dup_rows > 0:
        all_passed = False

    # Duplicate IDs
    if _CUSTOMER_ID_COL in df.columns:
        dup_ids = int(df[_CUSTOMER_ID_COL].duplicated().sum())
        status = "PASS" if dup_ids == 0 else f"FAIL ({dup_ids} duplicate IDs)"
        logger.info(f"  Duplicate Customer IDs: {status}")
        audit.record("Final – Duplicate IDs", status)
        if dup_ids > 0:
            all_passed = False

    # Numeric dtypes
    for col in _VALIDATED_NUMERIC:
        if col not in df.columns:
            continue
        is_num = pd.api.types.is_numeric_dtype(df[col])
        status = "PASS" if is_num else f"FAIL (dtype={df[col].dtype})"
        logger.info(f"  '{col}' is numeric: {status}")
        audit.record(f"Final – {col} dtype", status)
        if not is_num:
            all_passed = False

    # Remaining NaN
    total_nan = int(df.isnull().sum().sum())
    status = "PASS" if total_nan == 0 else f"WARNING ({total_nan} NaN cells remain)"
    logger.info(f"  Remaining NaN cells: {status}")
    audit.record("Final – Remaining NaN", status)

    # Dataset ready?
    readiness = "READY" if all_passed else "NEEDS REVIEW"
    audit.record("Final – Dataset Status", readiness)
    logger.info(f"Final validation result: {readiness}")
    return all_passed


# =============================================================================
# STEP 10 – Export
# =============================================================================

def step10_export_clean_data(df: pd.DataFrame, audit: CleaningAudit) -> None:
    """
    Export the cleaned DataFrame to data/processed/Customer_Clean.csv.

    Args:
        df (pd.DataFrame): Final cleaned DataFrame.
        audit (CleaningAudit): Audit tracker.
    """
    print_section("STEP 10 – Export Cleaned Dataset")
    create_directory(PROCESSED_DATA_DIR)
    output_path = PROCESSED_DATA_DIR / CLEAN_DATA_FILENAME

    success = save_csv(df, output_path, index=False)
    if success:
        file_size_kb = round(output_path.stat().st_size / 1024, 2)
        audit.record(
            "Export",
            f"Saved to `{output_path}` | "
            f"{df.shape[0]:,} rows × {df.shape[1]} columns | "
            f"{file_size_kb} KB",
        )
        audit.final_shape = df.shape
        logger.info(f"Cleaned dataset exported: {output_path}")
    else:
        audit.record("Export", "FAILED – see log for details")
        logger.error("Export failed.")


# =============================================================================
# REPORT
# =============================================================================

def generate_report(audit: CleaningAudit) -> None:
    """
    Render the Markdown cleaning report and save it to reports/.

    Args:
        audit (CleaningAudit): Populated audit tracker.
    """
    print_section("Generating Cleaning Report")
    create_directory(REPORTS_DIR)
    report_path = REPORTS_DIR / "data_cleaning_report.md"
    md = audit.summary_md()
    save_markdown(md, report_path)
    logger.info(f"Cleaning report saved: {report_path}")


# =============================================================================
# MAIN
# =============================================================================

def main() -> None:
    """
    Orchestrate the full data cleaning pipeline (Steps 1–10).
    """
    logger.info("=" * 60)
    logger.info("  PHASE 2 – STEP 3 | Enterprise Data Cleaning Pipeline")
    logger.info("=" * 60)

    audit = CleaningAudit()

    # ── Step 1: Load ──────────────────────────────────────────────────────────
    raw_path = RAW_DATA_DIR / RAW_DATA_FILENAME
    df_raw = step1_load_data(raw_path)
    if df_raw is None:
        logger.error("Pipeline aborted: raw data unavailable.")
        sys.exit(1)

    audit.initial_shape = df_raw.shape
    audit.record(
        "Raw Dataset Loaded",
        f"{df_raw.shape[0]:,} rows × {df_raw.shape[1]} columns from `{raw_path.name}`",
    )

    # ── Step 2: Working copy ──────────────────────────────────────────────────
    df = step2_create_working_copy(df_raw)

    # ── Step 3: Duplicate rows ────────────────────────────────────────────────
    df = step3_remove_duplicate_rows(df, audit)

    # ── Step 4: Duplicate IDs ─────────────────────────────────────────────────
    df = step4_handle_duplicate_ids(df, audit)

    # ── Step 5: Missing values ────────────────────────────────────────────────
    df = step5_handle_missing_values(df, audit)

    # ── Step 6: Text cleaning ─────────────────────────────────────────────────
    df = step6_clean_text_columns(df, audit)

    # ── Step 7: Numeric type validation ───────────────────────────────────────
    df = step7_validate_numeric_columns(df, audit)

    # ── Step 8: Business rules ────────────────────────────────────────────────
    df = step8_business_rule_validation(df, audit)

    # ── Step 9: Final validation ──────────────────────────────────────────────
    step9_final_validation(df, audit)

    # ── Step 10: Export ───────────────────────────────────────────────────────
    step10_export_clean_data(df, audit)

    # ── Report ────────────────────────────────────────────────────────────────
    # -- Report
    generate_report(audit)

    logger.info("=" * 60)
    logger.info("  Data Cleaning Pipeline completed successfully.")
    logger.info("=" * 60)
    print("\n[OK] Pipeline complete.  See reports/data_cleaning_report.md and logs/app.log for details.")


if __name__ == "__main__":
    main()
