"""
End-to-End Tests - Complete Workflow
=====================================
Tests for complete application workflows.
"""

import pytest
import pandas as pd
from unittest.mock import MagicMock, patch
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class TestCompleteWorkflow:
    """Test complete analysis workflow."""
    
    @patch('src.agents.base_agent.Ollama')
    def test_full_workflow(self, mock_ollama, sample_dataframe):
        """Test complete workflow from data to agent."""
        from src.data.data_processor import DataProcessor
        from src.agents.deep.forecast_agent import ForecastAgent
        
        mock_ollama.return_value = MagicMock()
        
        # Process data
        processor = DataProcessor(sample_dataframe)
        overview = processor.get_overview_stats()
        
        # Initialize agent
        agent = ForecastAgent()
        
        assert overview is not None
        assert agent is not None
    
    @patch('src.agents.base_agent.Ollama')
    def test_all_tabs_data_generated(self, mock_ollama, sample_dataframe):
        """Test all dashboard tabs have data."""
        from src.data.data_processor import DataProcessor
        
        mock_ollama.return_value = MagicMock()
        
        processor = DataProcessor(sample_dataframe)
        all_data = processor.get_all_agent_data()
        
        # 8 sections of data
        expected_keys = ["overview", "forecast", "inventory", "supplier", 
                         "logistics", "manufacturing", "risk", "procurement"]
        
        for key in expected_keys:
            assert key in all_data
            assert isinstance(all_data[key], dict)


class TestUIDataFormats:
    """Test data formats for UI display."""
    
    def test_overview_data_format(self, sample_dataframe):
        """Test overview data is UI-ready."""
        from src.data.data_processor import DataProcessor
        
        processor = DataProcessor(sample_dataframe)
        overview = processor.get_overview_stats()
        
        # Should have numeric values
        assert isinstance(overview["total_revenue"], (int, float))
        assert isinstance(overview["total_rows"], int)
        assert isinstance(overview["avg_price"], (int, float))
    
    def test_inventory_data_format(self, sample_dataframe):
        """Test inventory data is UI-ready."""
        from src.data.data_processor import DataProcessor
        
        processor = DataProcessor(sample_dataframe)
        inventory = processor.get_inventory_data()
        
        # Should have list for low stock items
        assert isinstance(inventory["low_stock_items"], list)
    
    def test_supplier_data_format(self, sample_dataframe):
        """Test supplier data is UI-ready."""
        from src.data.data_processor import DataProcessor
        
        processor = DataProcessor(sample_dataframe)
        supplier = processor.get_supplier_data()
        
        # Should have supplier metrics
        assert isinstance(supplier["supplier_metrics"], dict)


class TestAgentResultFormats:
    """Test agent result formats."""
    
    def test_sample_agent_result_format(self, sample_agent_result):
        """Test sample agent result format."""
        assert "findings" in sample_agent_result
        assert "analysis" in sample_agent_result
        assert "recommendations" in sample_agent_result
        
        assert isinstance(sample_agent_result["findings"], list)
        assert isinstance(sample_agent_result["recommendations"], list)
    
    def test_agent_result_has_content(self, sample_agent_result):
        """Test agent result has content."""
        assert len(sample_agent_result["findings"]) > 0
        assert len(sample_agent_result["recommendations"]) > 0


class TestConfigImports:
    """Test configuration imports."""
    
    def test_settings_import(self):
        """Test settings can be imported."""
        from src.config import settings
        assert settings is not None
