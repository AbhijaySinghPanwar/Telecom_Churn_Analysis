"""
Reusable helper functions for file handling, directory management, and UI.
"""
import sys
from pathlib import Path
from typing import Optional, Union

import pandas as pd

# Ensure project root is on path for cross-module imports
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from src.utils.logger import get_logger

logger = get_logger(__name__)


def create_directory(dir_path: Union[str, Path]) -> None:
    """
    Creates a directory if it does not exist.

    Args:
        dir_path (Union[str, Path]): Path to the directory.
    """
    path = Path(dir_path)
    if not path.exists():
        path.mkdir(parents=True, exist_ok=True)
        logger.info(f"Directory created at: {path}")
    else:
        logger.debug(f"Directory already exists at: {path}")


def validate_file_exists(file_path: Union[str, Path]) -> bool:
    """
    Validates whether a file exists at the given path.

    Args:
        file_path (Union[str, Path]): Path to the file.

    Returns:
        bool: True if file exists, False otherwise.
    """
    path = Path(file_path)
    exists = path.is_file()
    if exists:
        logger.debug(f"File found: {path}")
    else:
        logger.error(f"File not found: {path}")
    return exists


def load_csv(file_path: Union[str, Path], **kwargs) -> Optional[pd.DataFrame]:
    """
    Loads a CSV file into a pandas DataFrame.

    Args:
        file_path (Union[str, Path]): Path to the CSV file.
        **kwargs: Additional keyword arguments for pd.read_csv.

    Returns:
        Optional[pd.DataFrame]: The loaded DataFrame or None if an error occurs.
    """
    path = Path(file_path)
    if not validate_file_exists(path):
        return None

    try:
        df = pd.read_csv(path, **kwargs)
        logger.info(f"Successfully loaded CSV from {path}. Shape: {df.shape}")
        return df
    except Exception as e:
        logger.error(f"Failed to load CSV from {path}: {e}", exc_info=True)
        return None


def save_csv(df: pd.DataFrame, file_path: Union[str, Path], index: bool = False, **kwargs) -> bool:
    """
    Saves a pandas DataFrame to a CSV file.

    Args:
        df (pd.DataFrame): DataFrame to save.
        file_path (Union[str, Path]): Target path for the CSV file.
        index (bool): Whether to write row names (index). Defaults to False.
        **kwargs: Additional keyword arguments for df.to_csv.

    Returns:
        bool: True if successful, False otherwise.
    """
    path = Path(file_path)
    create_directory(path.parent)

    try:
        df.to_csv(path, index=index, **kwargs)
        logger.info(f"Successfully saved DataFrame to {path}")
        return True
    except Exception as e:
        logger.error(f"Failed to save CSV to {path}: {e}", exc_info=True)
        return False


def print_section(title: str) -> None:
    """
    Prints a formatted section title to the console for better readability.

    Args:
        title (str): The title of the section.
    """
    divider = "=" * 40
    print(f"\n{divider}")
    print(f"{title.center(40)}")
    print(f"{divider}\n")
    logger.info(f"--- Section: {title} ---")


def save_markdown(content: str, file_path: Union[str, Path]) -> bool:
    """
    Saves text content to a Markdown file.

    Args:
        content (str): The markdown content to save.
        file_path (Union[str, Path]): Target path for the markdown file.

    Returns:
        bool: True if successful, False otherwise.
    """
    path = Path(file_path)
    create_directory(path.parent)

    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        logger.info(f"Successfully saved Markdown file to {path}")
        return True
    except Exception as e:
        logger.error(f"Failed to save Markdown to {path}: {e}", exc_info=True)
        return False
