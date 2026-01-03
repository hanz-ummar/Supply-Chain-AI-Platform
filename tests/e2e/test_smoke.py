"""
Smoke Tests - Basic Application Health
=======================================
Quick tests to verify application starts and core features work.
"""

import subprocess
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

PROJECT_ROOT = Path(__file__).parent.parent.parent


class TestApplicationHealth:
    """Smoke tests for application health."""
    
    def test_streamlit_installed(self):
        """Test Streamlit is installed."""
        result = subprocess.run(
            ["uv", "run", "python", "-c", "import streamlit; print('OK')"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True
        )
        assert result.returncode == 0, "Streamlit not installed"
    
    def test_plotly_installed(self):
        """Test Plotly is installed."""
        result = subprocess.run(
            ["uv", "run", "python", "-c", "import plotly; print('OK')"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True
        )
        assert result.returncode == 0, "Plotly not installed"
    
    def test_pandas_installed(self):
        """Test Pandas is installed."""
        result = subprocess.run(
            ["uv", "run", "python", "-c", "import pandas; print('OK')"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True
        )
        assert result.returncode == 0, "Pandas not installed"
    
    def test_llama_index_installed(self):
        """Test LlamaIndex is installed."""
        result = subprocess.run(
            ["uv", "run", "python", "-c", "import llama_index; print('OK')"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True
        )
        assert result.returncode == 0, "LlamaIndex not installed"
    
    def test_langgraph_installed(self):
        """Test LangGraph is installed."""
        result = subprocess.run(
            ["uv", "run", "python", "-c", "import langgraph; print('OK')"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True
        )
        assert result.returncode == 0, "LangGraph not installed"


class TestCoreModulesLoad:
    """Test core modules can be loaded."""
    
    def test_config_loads(self):
        """Test config module loads."""
        from src.config import settings
        assert settings is not None
    
    def test_data_processor_loads(self):
        """Test DataProcessor loads."""
        from src.data.data_processor import DataProcessor
        assert DataProcessor is not None
    
    def test_schema_validator_loads(self):
        """Test SchemaValidator loads."""
        from src.data.schema_validator import SchemaValidator
        assert SchemaValidator is not None
    
    def test_embedder_loads(self):
        """Test EmbeddingPipeline loads."""
        from src.data.embedder import EmbeddingPipeline
        assert EmbeddingPipeline is not None
    
    def test_qdrant_client_loads(self):
        """Test QdrantClient loads."""
        from src.storage.qdrant_client import QdrantClient
        assert QdrantClient is not None
    
    def test_postgres_source_loads(self):
        """Test PostgresDataSource loads."""
        from src.data.postgres_source import PostgresDataSource
        assert PostgresDataSource is not None
    
    def test_sync_tracker_loads(self):
        """Test SyncTracker loads."""
        from src.data.sync_tracker import SyncTracker
        assert SyncTracker is not None


class TestUIComponentsLoad:
    """Test UI components can be loaded."""
    
    def test_theme_loads(self):
        """Test theme module loads."""
        from ui.theme import COLORS, apply_theme
        assert COLORS is not None
        assert apply_theme is not None
    
    def test_sidebar_loads(self):
        """Test sidebar component loads."""
        from ui.components.sidebar import render_sidebar
        assert render_sidebar is not None
    
    def test_widgets_load(self):
        """Test widgets module loads."""
        from ui.components.widgets import render_kpi_card
        assert render_kpi_card is not None


class TestDataFlowSmoke:
    """Smoke tests for data flow."""
    
    def test_can_create_sample_dataframe(self, sample_dataframe):
        """Test sample dataframe creation."""
        assert sample_dataframe is not None
        assert len(sample_dataframe) == 100
    
    def test_can_process_sample_data(self, sample_dataframe):
        """Test data processing works."""
        from src.data.data_processor import DataProcessor
        
        processor = DataProcessor(sample_dataframe)
        overview = processor.get_overview_stats()
        
        assert overview is not None
        assert "total_revenue" in overview
    
    def test_can_get_all_agent_data(self, sample_dataframe):
        """Test all agent data can be retrieved."""
        from src.data.data_processor import DataProcessor
        
        processor = DataProcessor(sample_dataframe)
        all_data = processor.get_all_agent_data()
        
        assert len(all_data) == 8  # 8 sections
    
    @patch('src.agents.base_agent.Ollama')
    def test_can_create_agents(self, mock_ollama):
        """Test agents can be created."""
        from src.agents.deep.forecast_agent import ForecastAgent
        from src.agents.deep.inventory_agent import InventoryAgent
        
        mock_ollama.return_value = MagicMock()
        
        forecast = ForecastAgent()
        inventory = InventoryAgent()
        
        assert forecast is not None
        assert inventory is not None


class TestStartupScripts:
    """Test startup scripts are valid."""
    
    def test_start_bat_exists(self):
        """Test start.bat exists."""
        start_bat = PROJECT_ROOT / "start.bat"
        assert start_bat.exists(), "start.bat not found"
    
    def test_start_bat_no_syntax_errors(self):
        """Test start.bat has no obvious syntax errors."""
        start_bat = PROJECT_ROOT / "start.bat"
        if not start_bat.exists():
            pytest.skip("start.bat not found")
        
        content = start_bat.read_text()
        
        # Basic checks
        assert "@echo" in content.lower() or "echo" in content.lower()
        assert "streamlit" in content.lower() or "docker" in content.lower()
    
    def test_run_tests_bat_exists(self):
        """Test run_tests.bat exists."""
        run_tests = PROJECT_ROOT / "run_tests.bat"
        assert run_tests.exists(), "run_tests.bat not found"
    
    def test_docker_compose_exists(self):
        """Test docker-compose.yml exists."""
        compose = PROJECT_ROOT / "docker-compose.yml"
        assert compose.exists(), "docker-compose.yml not found"


class TestProjectStructure:
    """Test project has proper structure."""
    
    def test_app_directory_exists(self):
        """Test app directory exists."""
        assert (PROJECT_ROOT / "app").is_dir()
    
    def test_src_directory_exists(self):
        """Test src directory exists."""
        assert (PROJECT_ROOT / "src").is_dir()
    
    def test_ui_directory_exists(self):
        """Test ui directory exists."""
        assert (PROJECT_ROOT / "ui").is_dir()
    
    def test_tests_directory_exists(self):
        """Test tests directory exists."""
        assert (PROJECT_ROOT / "tests").is_dir()
    
    def test_main_py_exists(self):
        """Test main app file exists."""
        assert (PROJECT_ROOT / "app/main.py").exists()
    
    def test_requirements_or_pyproject_exists(self):
        """Test dependency file exists."""
        has_deps = (
            (PROJECT_ROOT / "pyproject.toml").exists() or
            (PROJECT_ROOT / "requirements.txt").exists()
        )
        assert has_deps, "No dependency file found"
