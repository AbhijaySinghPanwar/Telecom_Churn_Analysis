"""
Module: 01_data_ingestion
Description: This module is responsible for ingesting the raw customer data,
validating its structure, and returning a pandas DataFrame for downstream processing.
It utilizes pathlib for robust path handling and standard logging for operational tracking.
"""

import logging
import sys
from pathlib import Path
from typing import Optional

import pandas as pd


def setup_logger(log_file_path: Path) -> logging.Logger:
    """
    Configures the logger for the data ingestion process.
    
    Args:
        log_file_path (Path): The path to the log file.
        
    Returns:
        logging.Logger: Configured logger instance.
    """
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.INFO)
    
    # Avoid adding multiple handlers if logger already has them
    if not logger.handlers:
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # File handler
        file_handler = logging.FileHandler(log_file_path)
        file_handler.setFormatter(formatter)
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
    return logger


def load_dataset(file_path: Path, logger: logging.Logger) -> Optional[pd.DataFrame]:
    """
    Loads a dataset from the specified file path using pandas.
    
    Args:
        file_path (Path): Path to the CSV dataset.
        logger (logging.Logger): Logger instance for recording operations.
        
    Returns:
        Optional[pd.DataFrame]: The loaded dataset as a pandas DataFrame, or None if loading fails.
    """
    logger.info(f"Attempting to load dataset from: {file_path}")
    
    if not file_path.exists():
        logger.error(f"File not found: {file_path}")
        return None
        
    try:
        df = pd.read_csv(file_path)
        logger.info("Dataset loaded successfully.")
        return df
    except Exception as e:
        logger.error(f"Error occurred while loading the dataset: {e}", exc_info=True)
        return None


def inspect_dataset(df: pd.DataFrame, logger: logging.Logger) -> None:
    """
    Inspects the loaded DataFrame and logs various properties such as shape,
    columns, data types, and memory usage.
    
    Args:
        df (pd.DataFrame): The DataFrame to inspect.
        logger (logging.Logger): Logger instance for recording operations.
    """
    logger.info("Starting dataset inspection...")
    
    # Shape
    logger.info(f"Dataset Shape: {df.shape}")
    logger.info(f"Number of Rows: {df.shape[0]}")
    logger.info(f"Number of Columns: {df.shape[1]}")
    
    # Columns
    logger.info(f"Column Names: {list(df.columns)}")
    
    # Data Types
    logger.info(f"Data Types:\\n{df.dtypes}")
    
    # Memory Usage
    memory_usage = df.memory_usage(deep=True).sum() / (1024 * 1024)
    logger.info(f"Memory Usage: {memory_usage:.2f} MB")
    
    # First 5 records
    logger.info(f"First 5 Records:\\n{df.head(5)}")
    
    # Last 5 records
    logger.info(f"Last 5 Records:\\n{df.tail(5)}")
    
    logger.info("Dataset inspection completed.")


def main() -> None:
    """
    Main function to execute the data ingestion pipeline.
    """
    # Define paths using pathlib
    project_root = Path(__file__).resolve().parent.parent
    data_dir = project_root / "data" / "raw"
    log_dir = project_root / "logs"
    
    # Ensure log directory exists
    log_dir.mkdir(parents=True, exist_ok=True)
    
    log_file_path = log_dir / "data_ingestion.log"
    data_file_path = data_dir / "Customer.csv"
    
    # Setup logger
    logger = setup_logger(log_file_path)
    logger.info("=== Data Ingestion Process Started ===")
    
    # Load data
    df = load_dataset(data_file_path, logger)
    
    # Verify and inspect data
    if df is not None:
        inspect_dataset(df, logger)
        logger.info("=== Data Ingestion Process Completed Successfully ===")
    else:
        logger.error("=== Data Ingestion Process Failed ===")
        sys.exit(1)


if __name__ == "__main__":
    main()
