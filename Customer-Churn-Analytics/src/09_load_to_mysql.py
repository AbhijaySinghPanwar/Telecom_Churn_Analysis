"""
Module  : 09_load_to_mysql
Phase   : Phase 5 – Database Integration
Description:
    Production-ready ETL loader for the Customer Churn Analytics and
    Prediction Platform.

    Reads six processed/dashboard CSV datasets and loads each one into the
    MySQL database (telco_churn) using SQLAlchemy + PyMySQL.  After every
    load the row count is verified by querying MySQL directly so no counts
    are ever hardcoded.

    Loading order
    ─────────────
    1. customer_analytics   ← data/processed/Customer_Analytics.csv
    2. customer_predictions ← data/processed/Customer_Predictions.csv
    3. monthly_kpis         ← dashboard/monthly_kpis.csv
    4. customer_kpis        ← dashboard/customer_kpis.csv
    5. revenue_kpis         ← dashboard/revenue_kpis.csv
    6. churn_kpis           ← dashboard/churn_kpis.csv

Author  : Tech Mahindra – Data Engineering Team
Standard: PEP-8, type hints, docstrings, logging, exception handling.
"""

import sys
import logging
import time
from pathlib import Path
from typing import List, Tuple

# ── Resolve project root so all absolute imports work regardless of CWD ────────
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Force UTF-8 console output on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from config.settings import (
    PROCESSED_DATA_DIR,
    LOGS_DIR,
    LOG_FORMAT,
    LOG_LEVEL,
    MYSQL_HOST,
    MYSQL_PORT,
    MYSQL_USER,
    MYSQL_PASSWORD,
    MYSQL_DATABASE,
)
from src.utils.helpers import (
    validate_file_exists,
    print_section,
)

# ── Dashboard directory (mirrors 06_kpi_engine.py convention) ─────────────────
DASHBOARD_DIR: Path = PROJECT_ROOT / "dashboard"

# ── Dedicated log file for this module ────────────────────────────────────────
_LOADER_LOG_FILENAME: str = "mysql_loader.log"

# ── Ordered list of (csv_path, mysql_table_name) pairs ────────────────────────
LOAD_MANIFEST: List[Tuple[Path, str]] = [
    (PROCESSED_DATA_DIR / "Customer_Analytics.csv",    "customer_analytics"),
    (PROCESSED_DATA_DIR / "Customer_Predictions.csv",  "customer_predictions"),
    (DASHBOARD_DIR      / "monthly_kpis.csv",          "monthly_kpis"),
    (DASHBOARD_DIR      / "customer_kpis.csv",         "customer_kpis"),
    (DASHBOARD_DIR      / "revenue_kpis.csv",          "revenue_kpis"),
    (DASHBOARD_DIR      / "churn_kpis.csv",            "churn_kpis"),
]


# =============================================================================
# SECTION 1 – DEDICATED LOGGER
# =============================================================================

def _setup_loader_logger() -> logging.Logger:
    """
    Creates a dedicated logger that writes to logs/mysql_loader.log
    and echoes every message to the console.

    Returns:
        logging.Logger: Configured MySQL loader logger.
    """
    loader_logger = logging.getLogger("mysql_loader")
    loader_logger.setLevel(LOG_LEVEL)

    if not loader_logger.handlers:
        formatter = logging.Formatter(LOG_FORMAT)

        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        log_path = LOGS_DIR / _LOADER_LOG_FILENAME

        # File handler – dedicated log file
        fh = logging.FileHandler(log_path, encoding="utf-8")
        fh.setLevel(LOG_LEVEL)
        fh.setFormatter(formatter)

        # Console handler
        ch = logging.StreamHandler(sys.stdout)
        ch.setLevel(LOG_LEVEL)
        ch.setFormatter(formatter)

        loader_logger.addHandler(fh)
        loader_logger.addHandler(ch)

    return loader_logger


# =============================================================================
# SECTION 2 – ENGINE CREATION
# =============================================================================

def create_mysql_engine() -> Engine:
    """
    Creates and returns a SQLAlchemy engine connected to the MySQL database
    using credentials stored in config/settings.py.

    The connection string follows the format:
        mysql+pymysql://<user>:<password>@<host>:<port>/<database>

    Returns:
        Engine: Connected SQLAlchemy engine.

    Raises:
        Exception: If the engine cannot be created or the connection test fails.
    """
    loader_logger = logging.getLogger("mysql_loader")

    connection_url = (
        f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
        f"@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"
    )

    loader_logger.info(
        f"Creating SQLAlchemy engine -> "
        f"{MYSQL_USER}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"
    )

    engine = create_engine(connection_url)

    # Validate connectivity before proceeding
    with engine.connect():
        pass

    loader_logger.info("Connected to MySQL successfully.")
    return engine


# =============================================================================
# SECTION 3 – TABLE LOADER
# =============================================================================

def load_table_to_mysql(
    csv_path: Path,
    table_name: str,
    engine: Engine,
) -> int:
    """
    Reads a CSV file into a pandas DataFrame and loads it into a MySQL table.

    Behaviour:
        - Replaces the table if it already exists (if_exists="replace").
        - Does not write the DataFrame index as a column (index=False).
        - Returns the number of rows successfully loaded.

    Args:
        csv_path (Path): Absolute path to the source CSV file.
        table_name (str): Target MySQL table name.
        engine (Engine): Active SQLAlchemy engine.

    Returns:
        int: Number of rows loaded into the table.

    Raises:
        FileNotFoundError: If the CSV file does not exist.
        Exception: If the pandas or SQLAlchemy write operation fails.
    """
    loader_logger = logging.getLogger("mysql_loader")

    if not validate_file_exists(csv_path):
        raise FileNotFoundError(f"Source file not found: {csv_path}")

    loader_logger.info(f"Loading {table_name} ...")

    df = pd.read_csv(csv_path)
    row_count = len(df)

    df.to_sql(
        name=table_name,
        con=engine,
        if_exists="replace",
        index=False,
    )

    loader_logger.info(f"Loaded successfully. ({row_count:,} rows written)")
    return row_count


# =============================================================================
# SECTION 4 – ROW COUNT VERIFICATION
# =============================================================================

def verify_row_count(table_name: str, engine: Engine) -> int:
    """
    Queries MySQL to retrieve the actual row count of a loaded table.

    Args:
        table_name (str): MySQL table to query.
        engine (Engine): Active SQLAlchemy engine.

    Returns:
        int: Number of rows present in the table according to MySQL.
    """
    with engine.connect() as conn:
        result = conn.execute(text(f"SELECT COUNT(*) FROM `{table_name}`"))
        count: int = result.scalar()
    return count


# =============================================================================
# SECTION 5 – MAIN PIPELINE
# =============================================================================

def main() -> None:
    """
    Orchestrates the full Phase 5 database loading pipeline:

        1. Set up the dedicated mysql_loader.log logger.
        2. Create the SQLAlchemy engine and verify connectivity.
        3. Validate that all six source CSV files exist.
        4. Sequentially load each CSV into its MySQL table.
        5. Verify row counts directly from MySQL after each load.
        6. Print a formatted summary table to the console.
    """
    start_time = time.time()
    loader_logger = _setup_loader_logger()

    loader_logger.info("=" * 60)
    loader_logger.info("Phase 5 - MySQL Loader Pipeline STARTED")
    loader_logger.info("=" * 60)

    try:
        # -- 1. Create engine and verify connection ----------------------------
        print_section("STEP 1: Connect to MySQL")
        engine = create_mysql_engine()

        # -- 2. Validate all source files before loading anything --------------
        print_section("STEP 2: Validate Source Files")
        for csv_path, table_name in LOAD_MANIFEST:
            if not validate_file_exists(csv_path):
                raise FileNotFoundError(
                    f"Required source file missing: {csv_path}"
                )
            loader_logger.info(f"  Found: {csv_path.name}")

        # -- 3. Load all tables sequentially -----------------------------------
        print_section("STEP 3: Load Tables into MySQL")

        verified_counts: List[Tuple[str, int]] = []

        for csv_path, table_name in LOAD_MANIFEST:
            load_table_to_mysql(csv_path, table_name, engine)

            # Verify row count directly from MySQL after each load
            db_row_count = verify_row_count(table_name, engine)
            verified_counts.append((table_name, db_row_count))
            loader_logger.info(
                f"  Verified '{table_name}' in MySQL -> {db_row_count:,} rows."
            )

        # -- 4. Print verification summary ------------------------------------
        print_section("STEP 4: Row Count Verification (from MySQL)")

        col_width = max(len(t) for t, _ in verified_counts) + 2
        print(f"\n  {'Table':<{col_width}}  Rows")
        print(f"  {'-' * col_width}  --------")
        for table_name, count in verified_counts:
            print(f"  {table_name:<{col_width}}  {count:,}")
        print()

        # -- Done -------------------------------------------------------------
        elapsed = round(time.time() - start_time, 2)
        loader_logger.info("=" * 60)
        loader_logger.info("All tables loaded successfully.")
        loader_logger.info(
            f"Phase 5 - MySQL Loader Pipeline COMPLETE ({elapsed:.1f}s)"
        )
        loader_logger.info("=" * 60)

        print_section("PIPELINE COMPLETE")
        print(f"  Database      : {MYSQL_DATABASE}")
        print(f"  Tables loaded : {len(LOAD_MANIFEST)}")
        print(f"  Log file      : logs/{_LOADER_LOG_FILENAME}")
        print(f"  Total Runtime : {elapsed:.1f}s\n")

    except FileNotFoundError as exc:
        loader_logger.error(f"File error: {exc}", exc_info=True)
        sys.exit(1)
    except Exception as exc:
        loader_logger.error(
            f"Unexpected error during pipeline execution: {exc}", exc_info=True
        )
        sys.exit(1)


if __name__ == "__main__":
    main()