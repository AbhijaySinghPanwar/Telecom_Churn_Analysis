"""
Project settings and configuration using pathlib for dynamic paths.
"""
import logging
from pathlib import Path

# Project Root Directory (assumes this file is in config/settings.py)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Data Directories
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
EXTERNAL_DATA_DIR = DATA_DIR / "external"

# Output Directories
REPORTS_DIR = PROJECT_ROOT / "reports"
VISUALIZATIONS_DIR = PROJECT_ROOT / "visualizations"
LOGS_DIR = PROJECT_ROOT / "logs"

# File Names
RAW_DATA_FILENAME = "Customer.csv"
CLEAN_DATA_FILENAME = "Customer_Clean.csv"
ANALYTICS_DATA_FILENAME = "Customer_Analytics.csv"

# Logging Configuration
LOG_FILE_NAME = "app.log"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_LEVEL = logging.INFO

# Default Random Seed for Reproducibility
RANDOM_SEED = 42

# MySQL Database Configuration
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_USER = "root"
MYSQL_PASSWORD = "1234"
MYSQL_DATABASE = "telco_churn"
