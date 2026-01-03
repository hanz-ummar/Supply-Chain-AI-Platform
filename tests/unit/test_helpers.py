"""
Unit Tests - Helpers
====================
Tests for utility functions.
"""

import pytest
import pandas as pd
import numpy as np
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class TestHelperImports:
    """Test helper imports."""
    
    def test_helpers_module_import(self):
        """Test helpers module can be imported."""
        from src.utils import helpers
        assert helpers is not None
    
    def test_safe_divide_import(self):
        """Test safe_divide can be imported."""
        from src.utils.helpers import safe_divide
        assert safe_divide is not None
    
    def test_logger_import(self):
        """Test logger can be imported."""
        from src.utils.helpers import logger
        assert logger is not None


class TestSafeDivide:
    """Test safe_divide function."""
    
    def test_normal_division(self):
        """Test normal division."""
        from src.utils.helpers import safe_divide
        result = safe_divide(10, 2)
        assert result == 5.0
    
    def test_division_by_zero(self):
        """Test division by zero returns 0."""
        from src.utils.helpers import safe_divide
        result = safe_divide(10, 0)
        assert result == 0
    
    def test_division_with_floats(self):
        """Test division with floats."""
        from src.utils.helpers import safe_divide
        result = safe_divide(10.0, 4.0)
        assert result == 2.5
    
    def test_division_with_series(self):
        """Test division with pandas Series."""
        from src.utils.helpers import safe_divide
        
        num = pd.Series([10, 20, 30])
        denom = pd.Series([2, 0, 5])
        
        result = safe_divide(num, denom)
        
        assert isinstance(result, pd.Series)
        assert result.iloc[0] == 5.0
        assert result.iloc[1] == 0  # Division by zero
        assert result.iloc[2] == 6.0
    
    def test_division_negative_numbers(self):
        """Test division with negative numbers."""
        from src.utils.helpers import safe_divide
        result = safe_divide(-10, 2)
        assert result == -5.0


class TestFormatFunctions:
    """Test formatting functions."""
    
    def test_format_currency_exists(self):
        """Test format_currency function exists."""
        from src.utils.helpers import format_currency
        assert format_currency is not None
    
    def test_format_currency_basic(self):
        """Test basic currency formatting."""
        from src.utils.helpers import format_currency
        result = format_currency(1000)
        assert isinstance(result, str)
        assert '$' in result or '1' in result
    
    def test_format_percentage_exists(self):
        """Test format_percentage function exists."""
        from src.utils.helpers import format_percentage
        assert format_percentage is not None
    
    def test_format_percentage_basic(self):
        """Test basic percentage formatting."""
        from src.utils.helpers import format_percentage
        result = format_percentage(0.5)
        assert isinstance(result, str)


class TestLoggerFunctions:
    """Test logger functionality."""
    
    def test_logger_info(self):
        """Test logger can log info."""
        from src.utils.helpers import logger
        # Should not raise
        logger.info("Test log message")
        assert True
    
    def test_logger_debug(self):
        """Test logger can log debug."""
        from src.utils.helpers import logger
        # Should not raise
        logger.debug("Test debug message")
        assert True
    
    def test_logger_error(self):
        """Test logger can log error."""
        from src.utils.helpers import logger
        # Should not raise
        logger.error("Test error message")
        assert True
