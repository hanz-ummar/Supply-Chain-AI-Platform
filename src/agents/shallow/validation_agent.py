"""
Supply Chain AI Platform - Validation Agent (Shallow)
======================================================
Validates data schema and quality before processing.
"""

from typing import Any

import pandas as pd

from src.agents.base_agent import BaseAgent
from src.data.schema_validator import SchemaValidator, validate_csv
from src.utils.helpers import logger


class ValidationAgent(BaseAgent):
    """
    Shallow agent for data validation and preprocessing.
    
    This agent doesn't use LLM for its core function - it performs
    deterministic schema validation and data quality checks.
    """
    
    def __init__(self):
        """Initialize the validation agent."""
        super().__init__(
            name="Data Validation Agent",
            description="Validates CSV schema, data types, and quality before processing",
        )
        self.validator = SchemaValidator()
    
    def get_system_prompt(self) -> str:
        """Return system prompt (minimal use for this agent)."""
        return """You are a data quality expert. When given validation results,
        provide a brief summary of data quality issues and recommendations for fixing them."""
    
    def analyze(self, data: dict[str, Any], context: str = "") -> dict[str, Any]:
        """
        Validate the provided DataFrame.
        
        Args:
            data: Dict containing 'dataframe' key with pandas DataFrame
            context: Not used for validation
            
        Returns:
            Validation results dict
        """
        df = data.get("dataframe")
        
        if df is None or not isinstance(df, pd.DataFrame):
            return {
                "agent_name": self.name,
                "status": "error",
                "is_valid": False,
                "errors": ["No valid DataFrame provided"],
                "warnings": [],
                "summary": None,
                "cleaned_dataframe": None,
            }
        
        logger.info(f"Validating DataFrame with {len(df)} rows")
        
        # Run validation
        is_valid, errors, cleaned_df = self.validator.validate(df)
        
        # Get validation summary
        summary = self.validator.get_validation_summary(cleaned_df) if is_valid else None
        
        # Generate warnings for potential issues
        warnings = self._check_warnings(cleaned_df if is_valid else df)
        
        result = {
            "agent_name": self.name,
            "status": "success" if is_valid else "validation_failed",
            "is_valid": is_valid,
            "errors": errors,
            "warnings": warnings,
            "summary": summary,
            "cleaned_dataframe": cleaned_df if is_valid else None,
            "original_row_count": len(df),
            "original_columns": list(df.columns),
        }
        
        if is_valid:
            logger.info(f"Validation passed: {len(cleaned_df)} rows ready for processing")
        else:
            logger.warning(f"Validation failed with {len(errors)} errors")
        
        return result
    
    def _check_warnings(self, df: pd.DataFrame) -> list[str]:
        """Check for data quality warnings (non-blocking issues)."""
        warnings = []
        
        # Check for high null ratios
        null_ratios = df.isnull().sum() / len(df)
        high_null_cols = null_ratios[null_ratios > 0.1].index.tolist()
        if high_null_cols:
            warnings.append(
                f"High null ratio (>10%) in columns: {', '.join(high_null_cols)}"
            )
        
        # Check for potential duplicates
        if "sku" in df.columns:
            dup_count = df["sku"].duplicated().sum()
            if dup_count > 0:
                warnings.append(f"Found {dup_count} duplicate SKU values")
        
        # Check for outliers in price
        if "price" in df.columns:
            q99 = df["price"].quantile(0.99)
            outliers = (df["price"] > q99 * 2).sum()
            if outliers > 0:
                warnings.append(f"Found {outliers} potential price outliers (>2x 99th percentile)")
        
        # Check for negative values where unexpected
        if "revenue_generated" in df.columns:
            negative_revenue = (df["revenue_generated"] < 0).sum()
            if negative_revenue > 0:
                warnings.append(f"Found {negative_revenue} rows with negative revenue")
        
        # Check defect rate range
        if "defect_rates" in df.columns:
            high_defect = (df["defect_rates"] > 5).sum()
            if high_defect > 0:
                warnings.append(f"Found {high_defect} items with defect rate > 5%")
        
        return warnings
    
    def get_quality_report(self, validation_result: dict[str, Any]) -> str:
        """
        Generate a human-readable quality report.
        
        Args:
            validation_result: Result from analyze()
            
        Returns:
            Formatted report string
        """
        lines = ["=" * 50]
        lines.append("DATA QUALITY REPORT")
        lines.append("=" * 50)
        
        # Status
        status = "✅ PASSED" if validation_result["is_valid"] else "❌ FAILED"
        lines.append(f"\nValidation Status: {status}")
        lines.append(f"Original Rows: {validation_result.get('original_row_count', 'N/A')}")
        
        # Errors
        if validation_result["errors"]:
            lines.append("\n🔴 Errors:")
            for error in validation_result["errors"]:
                lines.append(f"  - {error}")
        
        # Warnings
        if validation_result["warnings"]:
            lines.append("\n🟡 Warnings:")
            for warning in validation_result["warnings"]:
                lines.append(f"  - {warning}")
        
        # Summary
        summary = validation_result.get("summary")
        if summary:
            lines.append("\n📊 Data Summary:")
            lines.append(f"  - Total Rows: {summary.get('total_rows', 'N/A')}")
            lines.append(f"  - Columns: {summary.get('total_columns', 'N/A')}")
            
            if "product_types" in summary:
                lines.append(f"  - Product Types: {len(summary['product_types'])}")
            if "supplier_count" in summary:
                lines.append(f"  - Unique Suppliers: {summary['supplier_count']}")
            if "total_revenue" in summary:
                lines.append(f"  - Total Revenue: ${summary['total_revenue']:,.2f}")
        
        lines.append("\n" + "=" * 50)
        
        return "\n".join(lines)
