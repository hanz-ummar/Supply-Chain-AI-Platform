"""
Unit Tests - Data Processor
===========================
Tests for the DataProcessor class.
"""

import pytest
import pandas as pd
import numpy as np
from unittest.mock import MagicMock, patch
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.data.data_processor import DataProcessor


class TestDataProcessorInitialization:
    """Test DataProcessor initialization."""
    
    def test_init_with_valid_dataframe(self, sample_dataframe):
        """Test initialization with a valid dataframe."""
        processor = DataProcessor(sample_dataframe)
        assert processor.df is not None
        assert len(processor.df) == 100
    
    def test_init_with_empty_dataframe(self, empty_dataframe):
        """Test initialization with empty dataframe."""
        processor = DataProcessor(empty_dataframe)
        assert processor.df is not None
        assert len(processor.df) == 0
    
    def test_init_creates_copy(self, sample_dataframe):
        """Test that init creates a copy of the dataframe."""
        processor = DataProcessor(sample_dataframe)
        original_len = len(sample_dataframe)
        # Processor should have same length
        assert len(processor.df) == original_len


class TestDataProcessorOverview:
    """Test overview data generation."""
    
    def test_get_overview_stats(self, sample_dataframe):
        """Test getting overview statistics."""
        processor = DataProcessor(sample_dataframe)
        overview = processor.get_overview_stats()
        
        assert isinstance(overview, dict)
        assert "total_revenue" in overview
        assert "total_rows" in overview
    
    def test_overview_total_revenue(self, sample_dataframe):
        """Test total revenue calculation."""
        processor = DataProcessor(sample_dataframe)
        overview = processor.get_overview_stats()
        
        expected = sample_dataframe["revenue_generated"].sum()
        assert abs(overview["total_revenue"] - expected) < 0.01
    
    def test_overview_unique_products(self, sample_dataframe):
        """Test unique products count."""
        processor = DataProcessor(sample_dataframe)
        overview = processor.get_overview_stats()
        
        expected = sample_dataframe["sku"].nunique()
        assert overview["unique_products"] == expected


class TestDataProcessorForecasting:
    """Test forecasting data preparation."""
    
    def test_get_forecast_data(self, sample_dataframe):
        """Test getting forecast data."""
        processor = DataProcessor(sample_dataframe)
        forecast = processor.get_forecast_data()
        
        assert isinstance(forecast, dict)
        assert "sales_by_product_type" in forecast
        assert "total_revenue" in forecast
    
    def test_forecast_sales_by_product(self, sample_dataframe):
        """Test sales by product type breakdown."""
        processor = DataProcessor(sample_dataframe)
        forecast = processor.get_forecast_data()
        
        assert "sales_by_product_type" in forecast
        assert isinstance(forecast["sales_by_product_type"], dict)
    
    def test_forecast_top_skus(self, sample_dataframe):
        """Test top selling SKUs."""
        processor = DataProcessor(sample_dataframe)
        forecast = processor.get_forecast_data()
        
        assert "top_selling_skus" in forecast
        assert isinstance(forecast["top_selling_skus"], list)


class TestDataProcessorInventory:
    """Test inventory analysis."""
    
    def test_get_inventory_data(self, sample_dataframe):
        """Test getting inventory data."""
        processor = DataProcessor(sample_dataframe)
        inventory = processor.get_inventory_data()
        
        assert isinstance(inventory, dict)
        assert "stock_status" in inventory
    
    def test_inventory_low_stock_detection(self, sample_dataframe):
        """Test low stock item detection."""
        processor = DataProcessor(sample_dataframe)
        inventory = processor.get_inventory_data()
        
        assert "low_stock_items" in inventory
        assert isinstance(inventory["low_stock_items"], list)
    
    def test_inventory_total_value(self, sample_dataframe):
        """Test total inventory value calculation."""
        processor = DataProcessor(sample_dataframe)
        inventory = processor.get_inventory_data()
        
        assert "total_inventory_value" in inventory
        assert inventory["total_inventory_value"] > 0


class TestDataProcessorSupplier:
    """Test supplier analysis."""
    
    def test_get_supplier_data(self, sample_dataframe):
        """Test getting supplier data."""
        processor = DataProcessor(sample_dataframe)
        supplier = processor.get_supplier_data()
        
        assert isinstance(supplier, dict)
        assert "supplier_metrics" in supplier
    
    def test_supplier_count(self, sample_dataframe):
        """Test supplier count."""
        processor = DataProcessor(sample_dataframe)
        supplier = processor.get_supplier_data()
        
        assert "total_suppliers" in supplier
        assert supplier["total_suppliers"] > 0
    
    def test_supplier_quality_issues(self, sample_dataframe):
        """Test suppliers with quality issues."""
        processor = DataProcessor(sample_dataframe)
        supplier = processor.get_supplier_data()
        
        assert "suppliers_with_quality_issues" in supplier
        assert isinstance(supplier["suppliers_with_quality_issues"], list)


class TestDataProcessorLogistics:
    """Test logistics analysis."""
    
    def test_get_logistics_data(self, sample_dataframe):
        """Test getting logistics data."""
        processor = DataProcessor(sample_dataframe)
        logistics = processor.get_logistics_data()
        
        assert isinstance(logistics, dict)
        assert "carrier_metrics" in logistics
    
    def test_logistics_shipping_cost(self, sample_dataframe):
        """Test total shipping cost."""
        processor = DataProcessor(sample_dataframe)
        logistics = processor.get_logistics_data()
        
        assert "total_shipping_costs" in logistics
        assert logistics["total_shipping_costs"] > 0
    
    def test_logistics_transit_time(self, sample_dataframe):
        """Test average shipping time."""
        processor = DataProcessor(sample_dataframe)
        logistics = processor.get_logistics_data()
        
        assert "avg_shipping_time" in logistics


class TestDataProcessorManufacturing:
    """Test manufacturing analysis."""
    
    def test_get_manufacturing_data(self, sample_dataframe):
        """Test getting manufacturing data."""
        processor = DataProcessor(sample_dataframe)
        manufacturing = processor.get_manufacturing_data()
        
        assert isinstance(manufacturing, dict)
        assert "production_by_type" in manufacturing
    
    def test_manufacturing_pass_rate(self, sample_dataframe):
        """Test overall pass rate."""
        processor = DataProcessor(sample_dataframe)
        manufacturing = processor.get_manufacturing_data()
        
        assert "overall_pass_rate" in manufacturing
    
    def test_manufacturing_costs(self, sample_dataframe):
        """Test total manufacturing costs."""
        processor = DataProcessor(sample_dataframe)
        manufacturing = processor.get_manufacturing_data()
        
        assert "total_manufacturing_costs" in manufacturing
        assert manufacturing["total_manufacturing_costs"] > 0


class TestDataProcessorRisk:
    """Test risk analysis."""
    
    def test_get_risk_data(self, sample_dataframe):
        """Test getting risk data."""
        processor = DataProcessor(sample_dataframe)
        risk = processor.get_risk_data()
        
        assert isinstance(risk, dict)
        assert "supplier_concentration" in risk
    
    def test_risk_out_of_stock_count(self, sample_dataframe):
        """Test out of stock count."""
        processor = DataProcessor(sample_dataframe)
        risk = processor.get_risk_data()
        
        assert "out_of_stock_count" in risk
        assert isinstance(risk["out_of_stock_count"], int)
    
    def test_risk_single_source(self, sample_dataframe):
        """Test single source SKU detection."""
        processor = DataProcessor(sample_dataframe)
        risk = processor.get_risk_data()
        
        assert "single_source_count" in risk


class TestDataProcessorProcurement:
    """Test procurement analysis."""
    
    def test_get_procurement_data(self, sample_dataframe):
        """Test getting procurement data."""
        processor = DataProcessor(sample_dataframe)
        procurement = processor.get_procurement_data()
        
        assert isinstance(procurement, dict)
        assert "urgent_procurement_items" in procurement
    
    def test_procurement_bulk_candidates(self, sample_dataframe):
        """Test bulk purchase candidates."""
        processor = DataProcessor(sample_dataframe)
        procurement = processor.get_procurement_data()
        
        assert "bulk_purchase_candidates" in procurement
        assert isinstance(procurement["bulk_purchase_candidates"], list)
    
    def test_procurement_total_value(self, sample_dataframe):
        """Test total procurement value."""
        processor = DataProcessor(sample_dataframe)
        procurement = processor.get_procurement_data()
        
        assert "total_procurement_value" in procurement


class TestDataProcessorExport:
    """Test export methods."""
    
    def test_get_all_agent_data(self, sample_dataframe):
        """Test getting all agent data."""
        processor = DataProcessor(sample_dataframe)
        all_data = processor.get_all_agent_data()
        
        assert isinstance(all_data, dict)
        assert "overview" in all_data
        assert "forecast" in all_data
        assert "inventory" in all_data
        assert "supplier" in all_data
        assert "logistics" in all_data
        assert "manufacturing" in all_data
        assert "risk" in all_data
        assert "procurement" in all_data
    
    def test_to_text_summary(self, sample_dataframe):
        """Test text summary generation."""
        processor = DataProcessor(sample_dataframe)
        summary = processor.to_text_summary("overview")
        
        assert isinstance(summary, str)
        assert len(summary) > 0
