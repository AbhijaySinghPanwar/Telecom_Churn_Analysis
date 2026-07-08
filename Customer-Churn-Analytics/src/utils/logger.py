"""
Reusable logging utilities for the enterprise architecture.
"""
import io
import logging
import sys
from pathlib import Path

# Ensure project root is on the path so config/ can be resolved from any entry point
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

# Force stdout to UTF-8 on Windows to prevent cp1252 UnicodeEncodeErrors
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from config.settings import LOGS_DIR, LOG_FILE_NAME, LOG_FORMAT, LOG_LEVEL


def get_logger(name: str) -> logging.Logger:
    """
    Creates and returns a logger with console and file handlers.

    Args:
        name (str): The name of the logger, typically __name__.

    Returns:
        logging.Logger: Configured logger instance.
    """
    logger = logging.getLogger(name)
    logger.setLevel(LOG_LEVEL)

    # Avoid duplicate handlers if get_logger is called multiple times
    if not logger.handlers:
        formatter = logging.Formatter(LOG_FORMAT)

        # Ensure log directory exists
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        log_file_path = LOGS_DIR / LOG_FILE_NAME

        # File Handler
        file_handler = logging.FileHandler(log_file_path)
        file_handler.setLevel(LOG_LEVEL)
        file_handler.setFormatter(formatter)

        # Console Handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(LOG_LEVEL)
        console_handler.setFormatter(formatter)

        logger.addHandler(file_handler)
        logger.addHandler(console_handler)

    return logger
