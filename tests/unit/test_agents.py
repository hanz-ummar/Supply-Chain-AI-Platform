"""
Unit Tests - Agents
===================
Tests for all AI agents - import and initialization.
"""

import pytest
from unittest.mock import MagicMock, patch
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class TestAgentImports:
    """Test all agents can be imported."""
    
    def test_base_agent_import(self):
        """Test BaseAgent import."""
        from src.agents.base_agent import BaseAgent
        assert BaseAgent is not None
    
    def test_forecast_agent_import(self):
        """Test ForecastAgent import."""
        from src.agents.deep.forecast_agent import ForecastAgent
        assert ForecastAgent is not None
    
    def test_inventory_agent_import(self):
        """Test InventoryAgent import."""
        from src.agents.deep.inventory_agent import InventoryAgent
        assert InventoryAgent is not None
    
    def test_supplier_agent_import(self):
        """Test SupplierAgent import."""
        from src.agents.deep.supplier_agent import SupplierAgent
        assert SupplierAgent is not None
    
    def test_logistics_agent_import(self):
        """Test LogisticsAgent import."""
        from src.agents.deep.logistics_agent import LogisticsAgent
        assert LogisticsAgent is not None
    
    def test_manufacturing_agent_import(self):
        """Test ManufacturingAgent import."""
        from src.agents.deep.manufacturing_agent import ManufacturingAgent
        assert ManufacturingAgent is not None
    
    def test_risk_agent_import(self):
        """Test RiskAgent import."""
        from src.agents.deep.risk_agent import RiskAgent
        assert RiskAgent is not None
    
    def test_procurement_agent_import(self):
        """Test ProcurementAgent import."""
        from src.agents.deep.procurement_agent import ProcurementAgent
        assert ProcurementAgent is not None
    
    def test_validation_agent_import(self):
        """Test ValidationAgent import."""
        from src.agents.shallow.validation_agent import ValidationAgent
        assert ValidationAgent is not None
    
    def test_summary_agent_import(self):
        """Test SummaryAgent import."""
        from src.agents.shallow.summary_agent import SummaryAgent
        assert SummaryAgent is not None
    
    def test_chat_agent_import(self):
        """Test ChatAgent import."""
        from src.agents.chat_agent import ChatAgent
        assert ChatAgent is not None


class TestAgentInitialization:
    """Test agent initialization with mocked LLM."""
    
    @patch('src.agents.base_agent.Ollama')
    def test_forecast_agent_init(self, mock_ollama):
        """Test ForecastAgent initialization."""
        from src.agents.deep.forecast_agent import ForecastAgent
        mock_ollama.return_value = MagicMock()
        agent = ForecastAgent()
        assert agent is not None
        assert hasattr(agent, 'name')
    
    @patch('src.agents.base_agent.Ollama')
    def test_inventory_agent_init(self, mock_ollama):
        """Test InventoryAgent initialization."""
        from src.agents.deep.inventory_agent import InventoryAgent
        mock_ollama.return_value = MagicMock()
        agent = InventoryAgent()
        assert agent is not None
    
    @patch('src.agents.base_agent.Ollama')
    def test_supplier_agent_init(self, mock_ollama):
        """Test SupplierAgent initialization."""
        from src.agents.deep.supplier_agent import SupplierAgent
        mock_ollama.return_value = MagicMock()
        agent = SupplierAgent()
        assert agent is not None
    
    @patch('src.agents.base_agent.Ollama')
    def test_logistics_agent_init(self, mock_ollama):
        """Test LogisticsAgent initialization."""
        from src.agents.deep.logistics_agent import LogisticsAgent
        mock_ollama.return_value = MagicMock()
        agent = LogisticsAgent()
        assert agent is not None
    
    @patch('src.agents.base_agent.Ollama')
    def test_manufacturing_agent_init(self, mock_ollama):
        """Test ManufacturingAgent initialization."""
        from src.agents.deep.manufacturing_agent import ManufacturingAgent
        mock_ollama.return_value = MagicMock()
        agent = ManufacturingAgent()
        assert agent is not None
    
    @patch('src.agents.base_agent.Ollama')
    def test_risk_agent_init(self, mock_ollama):
        """Test RiskAgent initialization."""
        from src.agents.deep.risk_agent import RiskAgent
        mock_ollama.return_value = MagicMock()
        agent = RiskAgent()
        assert agent is not None
    
    @patch('src.agents.base_agent.Ollama')
    def test_procurement_agent_init(self, mock_ollama):
        """Test ProcurementAgent initialization."""
        from src.agents.deep.procurement_agent import ProcurementAgent
        mock_ollama.return_value = MagicMock()
        agent = ProcurementAgent()
        assert agent is not None
    
    @patch('src.agents.base_agent.Ollama')
    def test_summary_agent_init(self, mock_ollama):
        """Test SummaryAgent initialization."""
        from src.agents.shallow.summary_agent import SummaryAgent
        mock_ollama.return_value = MagicMock()
        agent = SummaryAgent()
        assert agent is not None
    
    @patch('llama_index.llms.ollama.Ollama')
    def test_chat_agent_init(self, mock_ollama):
        """Test ChatAgent initialization."""
        from src.agents.chat_agent import ChatAgent
        mock_ollama.return_value = MagicMock()
        agent = ChatAgent()
        assert agent is not None


class TestAgentMethods:
    """Test agent methods exist."""
    
    @patch('src.agents.base_agent.Ollama')
    def test_agent_has_analyze_method(self, mock_ollama):
        """Test agent has analyze method."""
        from src.agents.deep.forecast_agent import ForecastAgent
        mock_ollama.return_value = MagicMock()
        agent = ForecastAgent()
        assert hasattr(agent, 'analyze')
    
    @patch('src.agents.base_agent.Ollama')
    def test_agent_has_parse_response(self, mock_ollama):
        """Test agent has parse_response method."""
        from src.agents.deep.forecast_agent import ForecastAgent
        mock_ollama.return_value = MagicMock()
        agent = ForecastAgent()
        assert hasattr(agent, 'parse_response')
    
    @patch('llama_index.llms.ollama.Ollama')
    def test_chat_agent_has_chat_method(self, mock_ollama):
        """Test ChatAgent has chat method."""
        from src.agents.chat_agent import ChatAgent
        mock_ollama.return_value = MagicMock()
        agent = ChatAgent()
        assert hasattr(agent, 'chat')


class TestAgentResponseParsing:
    """Test agent response parsing."""
    
    @patch('src.agents.base_agent.Ollama')
    def test_parse_well_formatted_response(self, mock_ollama):
        """Test parsing well-formatted response."""
        from src.agents.base_agent import BaseAgent
        mock_ollama.return_value = MagicMock()
        
        response = """
## Key Findings
- Finding 1: Important insight
- Finding 2: Another insight

## Analysis
Detailed analysis of the data.

## Recommendations
1. First recommendation
2. Second recommendation

## Risks
- Risk 1: Potential issue
"""
        
        # Get any agent to test parsing
        from src.agents.deep.forecast_agent import ForecastAgent
        agent = ForecastAgent()
        result = agent.parse_response(response)
        
        assert isinstance(result, dict)
        assert "findings" in result
        assert "recommendations" in result
    
    @patch('src.agents.base_agent.Ollama')
    def test_parse_empty_response(self, mock_ollama):
        """Test parsing empty response."""
        from src.agents.deep.forecast_agent import ForecastAgent
        mock_ollama.return_value = MagicMock()
        
        agent = ForecastAgent()
        result = agent.parse_response("")
        
        assert isinstance(result, dict)
    
    @patch('src.agents.base_agent.Ollama')
    def test_parse_minimal_response(self, mock_ollama):
        """Test parsing minimal response."""
        from src.agents.deep.forecast_agent import ForecastAgent
        mock_ollama.return_value = MagicMock()
        
        agent = ForecastAgent()
        result = agent.parse_response("Just some text without sections")
        
        assert isinstance(result, dict)
