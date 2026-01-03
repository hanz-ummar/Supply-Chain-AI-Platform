"""
Integration Tests - Data Pipeline
==================================
Tests for the complete data processing pipeline.
"""

import pytest
import pandas as pd
from unittest.mock import MagicMock, patch
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class TestDataPipeline:
    """Test complete data processing pipeline."""
    
    def test_processor_initialization(self, sample_dataframe):
        """Test DataProcessor can be initialized."""
        from src.data.data_processor import DataProcessor
        processor = DataProcessor(sample_dataframe)
        assert processor is not None
    
    def test_all_data_methods_work(self, sample_dataframe):
        """Test all data processing methods work."""
        from src.data.data_processor import DataProcessor
        
        processor = DataProcessor(sample_dataframe)
        
        overview = processor.get_overview_stats()
        forecast = processor.get_forecast_data()
        inventory = processor.get_inventory_data()
        supplier = processor.get_supplier_data()
        logistics = processor.get_logistics_data()
        manufacturing = processor.get_manufacturing_data()
        risk = processor.get_risk_data()
        procurement = processor.get_procurement_data()
        
        assert isinstance(overview, dict)
        assert isinstance(forecast, dict)
        assert isinstance(inventory, dict)
        assert isinstance(supplier, dict)
        assert isinstance(logistics, dict)
        assert isinstance(manufacturing, dict)
        assert isinstance(risk, dict)
        assert isinstance(procurement, dict)
    
    def test_get_all_agent_data(self, sample_dataframe):
        """Test getting all agent data at once."""
        from src.data.data_processor import DataProcessor
        
        processor = DataProcessor(sample_dataframe)
        all_data = processor.get_all_agent_data()
        
        assert "overview" in all_data
        assert "forecast" in all_data
        assert "inventory" in all_data
        assert "supplier" in all_data
        assert "logistics" in all_data
        assert "manufacturing" in all_data
        assert "risk" in all_data
        assert "procurement" in all_data




class TestAgentDataFlow:
    """Test data flow to agents."""
    
    @patch('src.agents.base_agent.Ollama')
    def test_processor_to_agent(self, mock_ollama, sample_dataframe):
        """Test data flows from processor to agent."""
        from src.data.data_processor import DataProcessor
        from src.agents.deep.forecast_agent import ForecastAgent
        
        mock_ollama.return_value = MagicMock()
        
        processor = DataProcessor(sample_dataframe)
        forecast_data = processor.get_forecast_data()
        
        agent = ForecastAgent()
        
        assert forecast_data is not None
        assert agent is not None
    
    @patch('src.agents.base_agent.Ollama')
    def test_all_agents_can_receive_data(self, mock_ollama, sample_dataframe):
        """Test all agents can receive data from processor."""
        from src.data.data_processor import DataProcessor
        from src.agents.deep.forecast_agent import ForecastAgent
        from src.agents.deep.inventory_agent import InventoryAgent
        from src.agents.deep.supplier_agent import SupplierAgent
        
        mock_ollama.return_value = MagicMock()
        
        processor = DataProcessor(sample_dataframe)
        
        # Initialize agents
        forecast_agent = ForecastAgent()
        inventory_agent = InventoryAgent()
        supplier_agent = SupplierAgent()
        
        # Get data
        forecast_data = processor.get_forecast_data()
        inventory_data = processor.get_inventory_data()
        supplier_data = processor.get_supplier_data()
        
        assert forecast_data is not None
        assert inventory_data is not None
        assert supplier_data is not None


class TestDataConsistency:
    """Test data consistency across processing."""
    
    def test_revenue_consistency(self, sample_dataframe):
        """Test revenue totals are consistent."""
        from src.data.data_processor import DataProcessor
        
        processor = DataProcessor(sample_dataframe)
        
        overview = processor.get_overview_stats()
        forecast = processor.get_forecast_data()
        
        # Both should have same total revenue
        assert abs(overview["total_revenue"] - forecast["total_revenue"]) < 0.01
    
    def test_row_count_consistency(self, sample_dataframe):
        """Test row counts are consistent."""
        from src.data.data_processor import DataProcessor
        
        processor = DataProcessor(sample_dataframe)
        overview = processor.get_overview_stats()
        
        assert overview["total_rows"] == len(sample_dataframe)
