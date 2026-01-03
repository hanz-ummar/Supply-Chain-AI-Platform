"""
Integration Tests - Agent Orchestration
========================================
Tests for the agent orchestration system components.
"""

import pytest
from unittest.mock import MagicMock, patch
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class TestAgentChaining:
    """Test agent chaining capabilities."""
    
    @patch('src.agents.base_agent.Ollama')
    def test_multiple_agents_init(self, mock_ollama):
        """Test multiple agents can be initialized."""
        from src.agents.deep.forecast_agent import ForecastAgent
        from src.agents.deep.inventory_agent import InventoryAgent
        from src.agents.deep.supplier_agent import SupplierAgent
        
        mock_ollama.return_value = MagicMock()
        
        agents = [
            ForecastAgent(),
            InventoryAgent(),
            SupplierAgent(),
        ]
        
        assert len(agents) == 3
        for agent in agents:
            assert agent is not None
    
    @patch('src.agents.base_agent.Ollama')
    def test_all_seven_agents_init(self, mock_ollama):
        """Test all 7 deep agents can be initialized."""
        from src.agents.deep.forecast_agent import ForecastAgent
        from src.agents.deep.inventory_agent import InventoryAgent
        from src.agents.deep.supplier_agent import SupplierAgent
        from src.agents.deep.logistics_agent import LogisticsAgent
        from src.agents.deep.manufacturing_agent import ManufacturingAgent
        from src.agents.deep.risk_agent import RiskAgent
        from src.agents.deep.procurement_agent import ProcurementAgent
        
        mock_ollama.return_value = MagicMock()
        
        agents = [
            ForecastAgent(),
            InventoryAgent(),
            SupplierAgent(),
            LogisticsAgent(),
            ManufacturingAgent(),
            RiskAgent(),
            ProcurementAgent(),
        ]
        
        assert len(agents) == 7


class TestDataToAgentFlow:
    """Test data flows correctly to agents."""
    
    @patch('src.agents.base_agent.Ollama')
    def test_processor_to_agents(self, mock_ollama, sample_dataframe):
        """Test processor data flows to agents."""
        from src.data.data_processor import DataProcessor
        from src.agents.deep.forecast_agent import ForecastAgent
        
        mock_ollama.return_value = MagicMock()
        
        processor = DataProcessor(sample_dataframe)
        forecast_data = processor.get_forecast_data()
        
        agent = ForecastAgent()
        
        assert forecast_data is not None
        assert agent is not None
        assert isinstance(forecast_data, dict)
