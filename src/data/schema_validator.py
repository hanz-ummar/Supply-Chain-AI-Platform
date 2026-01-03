"""
Supply Chain AI Platform - Schema Validator
============================================
Validates and cleans CSV data according to the defined schema.
"""

import re
from typing import Any

import pandas as pd

from src.config import CSV_SCHEMA, AVAILABILITY_STATUSES, INSPECTION_RESULTS
from src.utils.helpers import logger


class SchemaValidationError(Exception):
    """Custom exception for schema validation errors."""
    pass


class SchemaValidator:
    """
    Validates CSV data against the defined schema.
    Performs data cleaning and normalization.
    """
    
    def __init__(self):
        """Initialize validator with schema configuration."""
        self.required_columns = CSV_SCHEMA["required_columns"]
        self.column_types = CSV_SCHEMA["column_types"]
    
    def validate(self, df: pd.DataFrame) -> tuple[bool, list[str], pd.DataFrame]:
        """
        Validate DataFrame against the schema.
        
        Args:
            df: Input DataFrame
            
        Returns:
            Tuple of (is_valid, error_messages, cleaned_df)
        """
        errors = []
        
        # Step 1: Normalize column names
        df = self._normalize_columns(df)
        
        # Step 2: Check required columns
        missing = self._check_required_columns(df)
        if missing:
            errors.append(f"Missing required columns: {', '.join(missing)}")
        
        # Step 3: Validate data types
        type_errors = self._validate_types(df)
        errors.extend(type_errors)
        
        # Step 4: Validate value ranges
        range_errors = self._validate_ranges(df)
        errors.extend(range_errors)
        
        # Step 5: Clean data
        if not errors:
            df = self._clean_data(df)
        
        is_valid = len(errors) == 0
        
        if is_valid:
            logger.info(f"Schema validation passed: {len(df)} rows")
        else:
            logger.warning(f"Schema validation failed with {len(errors)} errors")
        
        return is_valid, errors, df
    
    def _normalize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """Normalize column names to match schema."""
        # Convert to lowercase, replace spaces with underscores
        df.columns = [
            col.lower().strip().replace(" ", "_").replace("-", "_")
            for col in df.columns
        ]
        return df
    
    def _check_required_columns(self, df: pd.DataFrame) -> list[str]:
        """Check for missing required columns."""
        missing = []
        for col in self.required_columns:
            if col not in df.columns:
                missing.append(col)
        return missing
    
    def _validate_types(self, df: pd.DataFrame) -> list[str]:
        """Validate and convert data types."""
        errors = []
        
        for col, expected_type in self.column_types.items():
            if col not in df.columns:
                continue
            
            try:
                if expected_type == "float":
                    df[col] = pd.to_numeric(df[col], errors="coerce")
                    null_count = df[col].isna().sum()
                    if null_count > 0:
                        errors.append(f"Column '{col}': {null_count} values could not be converted to float")
                
                elif expected_type == "int":
                    df[col] = pd.to_numeric(df[col], errors="coerce")
                    null_count = df[col].isna().sum()
                    if null_count > 0:
                        errors.append(f"Column '{col}': {null_count} values could not be converted to int")
                
                elif expected_type == "string":
                    df[col] = df[col].astype(str).str.strip()
                
                elif expected_type == "date":
                    df[col] = pd.to_datetime(df[col], errors="coerce")
                    null_count = df[col].isna().sum()
                    if null_count > 0:
                        errors.append(f"Column '{col}': {null_count} values could not be converted to date")
                    
            except Exception as e:
                errors.append(f"Column '{col}': Type conversion error - {str(e)}")
        
        return errors
    
    def _validate_ranges(self, df: pd.DataFrame) -> list[str]:
        """Validate value ranges for specific columns."""
        errors = []
        
        # Price should be positive
        if "price" in df.columns:
            invalid = (df["price"] <= 0).sum()
            if invalid > 0:
                errors.append(f"Column 'price': {invalid} values are not positive")
        
        # Defect rates should be 0-100%
        if "defect_rates" in df.columns:
            invalid = ((df["defect_rates"] < 0) | (df["defect_rates"] > 100)).sum()
            if invalid > 0:
                errors.append(f"Column 'defect_rates': {invalid} values outside 0-100 range")
        
        # Stock levels should be non-negative
        if "stock_levels" in df.columns:
            invalid = (df["stock_levels"] < 0).sum()
            if invalid > 0:
                errors.append(f"Column 'stock_levels': {invalid} values are negative")
        
        # Validate availability values
        if "availability" in df.columns:
            valid_statuses = [s.lower() for s in AVAILABILITY_STATUSES]
            invalid = ~df["availability"].str.lower().isin(valid_statuses)
            if invalid.sum() > 0:
                errors.append(f"Column 'availability': {invalid.sum()} invalid status values")
        
        # Validate inspection results
        if "inspection_results" in df.columns:
            valid_results = [r.lower() for r in INSPECTION_RESULTS]
            invalid = ~df["inspection_results"].str.lower().isin(valid_results)
            if invalid.sum() > 0:
                errors.append(f"Column 'inspection_results': {invalid.sum()} invalid values")
        
        return errors
    
    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and normalize data values."""
        # Standardize text columns
        text_columns = [col for col, dtype in self.column_types.items() 
                       if dtype == "string" and col in df.columns]
        
        for col in text_columns:
            df[col] = df[col].str.strip()
            # Title case for certain columns
            if col in ["product_type", "supplier_name", "shipping_carriers", 
                      "customer_demographics", "transportation_modes"]:
                df[col] = df[col].str.title()
        
        # Standardize availability
        if "availability" in df.columns:
            df["availability"] = df["availability"].str.title()
        
        # Standardize inspection results
        if "inspection_results" in df.columns:
            df["inspection_results"] = df["inspection_results"].str.title()
        
        # Fill NaN in numeric columns with 0
        numeric_columns = [col for col, dtype in self.column_types.items() 
                          if dtype in ["int", "float"] and col in df.columns]
        
        for col in numeric_columns:
            df[col] = df[col].fillna(0)
        
        # Round float columns to 2 decimal places
        float_columns = [col for col, dtype in self.column_types.items() 
                        if dtype == "float" and col in df.columns]
        
        for col in float_columns:
            df[col] = df[col].round(2)
        
        # Format date columns as standard YYYY-MM-DD strings
        date_columns = [col for col, dtype in self.column_types.items() 
                       if dtype == "date" and col in df.columns]
        
        for col in date_columns:
            df[col] = df[col].dt.strftime("%Y-%m-%d")
            
        return df
    
    def get_validation_summary(self, df: pd.DataFrame) -> dict[str, Any]:
        """
        Get a summary of the data after validation.
        
        Args:
            df: Validated DataFrame
            
        Returns:
            Summary statistics dict
        """
        summary = {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "columns": list(df.columns),
            "null_counts": df.isnull().sum().to_dict(),
            "dtypes": df.dtypes.astype(str).to_dict(),
        }
        
        # Add statistics for key columns
        if "product_type" in df.columns:
            summary["product_types"] = df["product_type"].value_counts().to_dict()
        
        if "supplier_name" in df.columns:
            summary["supplier_count"] = df["supplier_name"].nunique()
        
        if "revenue_generated" in df.columns:
            summary["total_revenue"] = float(df["revenue_generated"].sum())
        
        if "defect_rates" in df.columns:
            summary["avg_defect_rate"] = float(df["defect_rates"].mean())
        
        return summary


def validate_csv(df: pd.DataFrame) -> tuple[bool, list[str], pd.DataFrame]:
    """
    Convenience function to validate a DataFrame.
    
    Args:
        df: Input DataFrame
        
    Returns:
        Tuple of (is_valid, errors, cleaned_df)
    """
    validator = SchemaValidator()
    return validator.validate(df)
