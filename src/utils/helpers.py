"""
Supply Chain AI Platform - Utility Helpers
===========================================
Common utility functions used across the application.
"""

import hashlib
import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from rich.console import Console
from rich.logging import RichHandler

# Rich console for pretty output
console = Console()

# Project root for log file
_project_root = Path(__file__).parent.parent.parent
_log_dir = _project_root / "logs"
_log_dir.mkdir(exist_ok=True)
_log_file = _log_dir / "app.log"


def setup_logging(level: str = "INFO") -> logging.Logger:
    """
    Setup application logging with Rich handler + FileHandler.
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR)
        
    Returns:
        Configured logger instance
    """
    # Get our specific logger (not root)
    app_logger = logging.getLogger("supply_chain")
    app_logger.setLevel(level)
    
    # Clear existing handlers to avoid duplicates
    app_logger.handlers.clear()
    
    # File handler for log file
    file_handler = logging.FileHandler(_log_file, mode='a', encoding='utf-8')
    file_handler.setLevel(level)
    file_handler.setFormatter(logging.Formatter(
        fmt="[%(asctime)s] %(levelname)-8s %(message)s",
        datefmt="%H:%M:%S"
    ))
    app_logger.addHandler(file_handler)
    
    # Create a Rich console that explicitly writes to stderr (survives Streamlit redirect)
    stderr_console = Console(file=sys.stderr, force_terminal=True)
    
    # Rich console handler - using stderr to ensure visibility in terminal
    rich_handler = RichHandler(
        console=stderr_console,
        rich_tracebacks=True,
        show_time=True,
        show_path=False,
    )
    rich_handler.setLevel(level)
    app_logger.addHandler(rich_handler)
    
    # Also add a basic StreamHandler as fallback (in case Rich has issues)
    stream_handler = logging.StreamHandler(sys.stderr)
    stream_handler.setLevel(logging.WARNING)  # Only warnings and above as fallback
    stream_handler.setFormatter(logging.Formatter(
        fmt="[%(asctime)s] %(levelname)-8s %(message)s",
        datefmt="%H:%M:%S"
    ))
    app_logger.addHandler(stream_handler)
    
    # Ensure propagation is disabled (we handle our own output)
    app_logger.propagate = False
    
    # Suppress noisy loggers
    logging.getLogger("httpx").setLevel(logging.WARNING)

    logging.getLogger("urllib3").setLevel(logging.WARNING)
    
    return app_logger


# Initialize logger
logger = setup_logging()


def get_file_hash(content: bytes) -> str:
    """
    Generate MD5 hash for file content.
    
    Args:
        content: File content as bytes
        
    Returns:
        MD5 hash string
    """
    return hashlib.md5(content).hexdigest()


def format_timestamp(dt: datetime | None = None) -> str:
    """
    Format datetime to ISO string.
    
    Args:
        dt: Datetime object (defaults to now)
        
    Returns:
        ISO formatted string
    """
    if dt is None:
        dt = datetime.now()
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def format_currency(value: float, symbol: str = "$") -> str:
    """
    Format number as currency.
    
    Args:
        value: Numeric value
        symbol: Currency symbol
        
    Returns:
        Formatted currency string
    """
    return f"{symbol}{value:,.2f}"


def format_percentage(value: float, decimals: int = 1) -> str:
    """
    Format number as percentage.
    
    Args:
        value: Numeric value (0-100 or 0-1)
        decimals: Decimal places
        
    Returns:
        Formatted percentage string
    """
    # Handle both 0-1 and 0-100 ranges
    if value <= 1:
        value *= 100
    return f"{value:.{decimals}f}%"


def format_number(value: float | int, decimals: int = 0) -> str:
    """
    Format number with thousand separators.
    
    Args:
        value: Numeric value
        decimals: Decimal places
        
    Returns:
        Formatted number string
    """
    if decimals > 0:
        return f"{value:,.{decimals}f}"
    return f"{value:,.0f}"


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to maximum length.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def safe_divide(numerator, denominator, default: float = 0.0):
    """
    Safely divide two numbers or pandas Series, returning default if denominator is zero.
    
    Args:
        numerator: Top number (scalar or pandas Series)
        denominator: Bottom number (scalar or pandas Series)
        default: Default value if division fails
        
    Returns:
        Division result or default
    """
    import pandas as pd
    import numpy as np
    
    # Handle pandas Series
    if isinstance(numerator, pd.Series) or isinstance(denominator, pd.Series):
        # Use numpy divide with where to handle zeros
        result = np.where(
            denominator != 0,
            numerator / denominator,
            default
        )
        if isinstance(numerator, pd.Series):
            return pd.Series(result, index=numerator.index)
        elif isinstance(denominator, pd.Series):
            return pd.Series(result, index=denominator.index)
        return result
    
    # Handle scalar values
    if denominator == 0:
        return default
    return numerator / denominator


def chunk_list(lst: list[Any], chunk_size: int) -> list[list[Any]]:
    """
    Split a list into chunks of specified size.
    
    Args:
        lst: List to chunk
        chunk_size: Size of each chunk
        
    Returns:
        List of chunks
    """
    return [lst[i : i + chunk_size] for i in range(0, len(lst), chunk_size)]


def ensure_directory(path: str | Path) -> Path:
    """
    Ensure a directory exists, creating it if necessary.
    
    Args:
        path: Directory path
        
    Returns:
        Path object
    """
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_project_root() -> Path:
    """
    Get the project root directory.
    
    Returns:
        Path to project root
    """
    # Navigate up from this file to find project root
    current = Path(__file__).resolve()
    for parent in current.parents:
        if (parent / "pyproject.toml").exists():
            return parent
    return Path.cwd()


def calculate_trend(values: list[float]) -> str:
    """
    Calculate trend direction from a list of values.
    
    Args:
        values: List of numeric values
        
    Returns:
        Trend indicator (↑, ↓, →)
    """
    if len(values) < 2:
        return "→"
    
    recent = values[-1]
    previous = values[-2]
    
    if recent > previous * 1.05:  # 5% increase
        return "↑"
    elif recent < previous * 0.95:  # 5% decrease
        return "↓"
    return "→"


def get_status_color(status: str) -> str:
    """
    Get color code for status display.
    
    Args:
        status: Status string
        
    Returns:
        Color name
    """
    status_colors = {
        "pass": "green",
        "fail": "red",
        "conditional pass": "yellow",
        "in stock": "green",
        "out of stock": "red",
        "low stock": "yellow",
        "on order": "blue",
        "high": "red",
        "medium": "yellow",
        "low": "green",
    }
    return status_colors.get(status.lower(), "gray")


def validate_csv_columns(columns: list[str], required: list[str]) -> tuple[bool, list[str]]:
    """
    Validate that CSV has required columns.
    
    Args:
        columns: Actual columns in CSV
        required: Required column names
        
    Returns:
        Tuple of (is_valid, missing_columns)
    """
    # Normalize column names
    normalized_columns = [col.lower().strip().replace(" ", "_") for col in columns]
    normalized_required = [col.lower().strip().replace(" ", "_") for col in required]
    
    missing = [req for req in normalized_required if req not in normalized_columns]
    
    return len(missing) == 0, missing
