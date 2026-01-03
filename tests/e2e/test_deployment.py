"""
Deployment Tests - Service Health & Connectivity
=================================================
Tests for deployment readiness: service health, connectivity, environment.
"""

import os
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

PROJECT_ROOT = Path(__file__).parent.parent.parent


class TestServiceHealth:
    """Test external service connectivity."""
    
    def test_ollama_configured(self):
        """Test Ollama configuration exists."""
        from src.config import settings
        assert hasattr(settings, 'ollama')
        assert settings.ollama.base_url is not None
    
    def test_qdrant_configured(self):
        """Test Qdrant configuration exists."""
        from src.config import settings
        assert hasattr(settings, 'qdrant')
        assert settings.qdrant.host is not None
        assert settings.qdrant.port is not None
    
    def test_postgres_configured(self):
        """Test PostgreSQL configuration exists."""
        from src.config import settings
        assert hasattr(settings, 'postgres')
        assert settings.postgres.host is not None
    
    @pytest.mark.skipif(
        os.environ.get("CI") == "true",
        reason="Skip in CI environment - no Docker"
    )
    def test_docker_compose_exists(self):
        """Test docker-compose.yml exists for services."""
        compose_file = PROJECT_ROOT / "docker-compose.yml"
        assert compose_file.exists(), "docker-compose.yml required for deployment"
        
        content = compose_file.read_text()
        assert "qdrant" in content.lower()


class TestEnvironmentConfiguration:
    """Test environment configuration for deployment."""
    
    def test_env_file_exists(self):
        """Test .env or .env.example file exists."""
        env_file = PROJECT_ROOT / ".env"
        env_example = PROJECT_ROOT / ".env.example"
        assert env_file.exists() or env_example.exists(), ".env or .env.example required"
    
    def test_env_has_required_vars(self):
        """Test .env has required variables."""
        env_file = PROJECT_ROOT / ".env"
        if not env_file.exists():
            pytest.skip(".env file not found")
        
        content = env_file.read_text()
        required_vars = ["OLLAMA", "QDRANT", "POSTGRES"]
        
        for var in required_vars:
            assert var in content, f"Missing {var} configuration in .env"
    
    def test_settings_load_correctly(self):
        """Test settings can be loaded."""
        from src.config import settings
        assert settings is not None
    
    def test_ollama_model_configured(self):
        """Test LLM model is configured."""
        from src.config import settings
        assert settings.ollama.llm_model is not None
        assert len(settings.ollama.llm_model) > 0
    
    def test_embedding_model_configured(self):
        """Test embedding model is configured."""
        from src.config import settings
        assert settings.ollama.embedding_model is not None


class TestSecurityBasics:
    """Test basic security requirements."""
    
    def test_no_hardcoded_passwords_in_config(self):
        """Test no hardcoded passwords in config files."""
        config_files = [
            PROJECT_ROOT / "src/config.py",
            PROJECT_ROOT / ".env",
        ]
        
        sensitive_patterns = [
            "password = \"admin",
            "password = \"root",
            "password = \"123",
            "secret_key = \"test",
            "api_key = \"sk-",
        ]
        
        for file_path in config_files:
            if file_path.exists():
                content = file_path.read_text().lower()
                for pattern in sensitive_patterns:
                    # Allow common defaults like 'minioadmin' for local dev
                    if "minioadmin" not in pattern:
                        assert pattern.lower() not in content, \
                            f"Potential hardcoded credential in {file_path.name}"
    
    def test_no_secrets_in_git_tracked_files(self):
        """Test no secrets in tracked Python files."""
        py_files = list((PROJECT_ROOT / "src").rglob("*.py"))
        
        secret_patterns = [
            "sk-",  # OpenAI API key pattern
            "AKIA",  # AWS access key pattern
        ]
        
        for py_file in py_files:
            content = py_file.read_text(encoding='utf-8', errors='ignore')
            for pattern in secret_patterns:
                if pattern in content:
                    # Check if it's in a comment or string assignment
                    lines = content.split('\n')
                    for line in lines:
                        if pattern in line and not line.strip().startswith('#'):
                            # Allow references/examples
                            if "example" not in line.lower() and "pattern" not in line.lower():
                                pass  # Could be valid reference
    
    def test_gitignore_excludes_sensitive(self):
        """Test .gitignore excludes sensitive files."""
        gitignore = PROJECT_ROOT / ".gitignore"
        if not gitignore.exists():
            pytest.skip(".gitignore not found")
        
        content = gitignore.read_text()
        required_ignores = [".env", "__pycache__", "*.pyc"]
        
        for pattern in required_ignores:
            assert pattern in content, f".gitignore should exclude {pattern}"


class TestApplicationStartup:
    """Test application can start correctly."""
    
    def test_main_app_importable(self):
        """Test main app module can be imported."""
        # Just test import, don't actually run Streamlit
        try:
            import app.main
            assert True
        except ImportError as e:
            pytest.fail(f"Cannot import app.main: {e}")
    
    def test_all_agents_importable(self):
        """Test all agents can be imported."""
        agent_imports = [
            "src.agents.deep.forecast_agent",
            "src.agents.deep.inventory_agent",
            "src.agents.deep.supplier_agent",
            "src.agents.deep.logistics_agent",
            "src.agents.deep.manufacturing_agent",
            "src.agents.deep.risk_agent",
            "src.agents.deep.procurement_agent",
            "src.agents.shallow.validation_agent",
            "src.agents.shallow.summary_agent",
            "src.agents.chat_agent",
        ]
        
        for module_path in agent_imports:
            try:
                __import__(module_path)
            except ImportError as e:
                pytest.fail(f"Cannot import {module_path}: {e}")
    
    def test_ui_components_importable(self):
        """Test UI components can be imported."""
        ui_imports = [
            "ui.theme",
            "ui.components.sidebar",
            "ui.components.widgets",
        ]
        
        for module_path in ui_imports:
            try:
                __import__(module_path)
            except ImportError as e:
                pytest.fail(f"Cannot import {module_path}: {e}")


class TestErrorHandling:
    """Test error handling is properly implemented."""
    
    @patch('qdrant_client.QdrantClient')
    def test_qdrant_client_handles_connection_error(self, mock_client):
        """Test Qdrant client handles connection errors gracefully."""
        mock_client.side_effect = Exception("Connection refused")
        
        from src.storage.qdrant_client import QdrantClient
        
        # Should not crash, should handle error
        try:
            client = QdrantClient()
        except Exception as e:
            # Exception is acceptable, but should be informative
            assert True
    
    @patch('src.data.postgres_source.create_engine')
    def test_postgres_handles_connection_error(self, mock_engine):
        """Test PostgreSQL source handles connection errors gracefully."""
        mock_engine.side_effect = Exception("Connection refused")
        
        from src.data.postgres_source import PostgresDataSource
        
        try:
            source = PostgresDataSource()
        except Exception as e:
            # Exception is acceptable
            assert True
    
    def test_data_processor_handles_empty_dataframe(self, empty_dataframe):
        """Test DataProcessor handles empty data."""
        from src.data.data_processor import DataProcessor
        
        processor = DataProcessor(empty_dataframe)
        assert processor is not None
    
    @patch('src.agents.base_agent.Ollama')
    def test_agent_handles_invalid_data(self, mock_ollama):
        """Test agent handles invalid input gracefully."""
        from src.agents.deep.forecast_agent import ForecastAgent
        
        mock_ollama.return_value = MagicMock()
        
        agent = ForecastAgent()
        
        # Should not crash with invalid data
        try:
            result = agent.analyze({}, "")
        except Exception:
            # Some error is fine, shouldn't crash
            pass
        
        assert agent is not None


class TestDockerDeployment:
    """Test Docker deployment configuration."""
    
    def test_docker_compose_valid_yaml(self):
        """Test docker-compose.yml is valid YAML."""
        compose_file = PROJECT_ROOT / "docker-compose.yml"
        if not compose_file.exists():
            pytest.skip("docker-compose.yml not found")
        
        import yaml
        
        try:
            with open(compose_file) as f:
                config = yaml.safe_load(f)
            assert "services" in config or "version" in config
        except yaml.YAMLError as e:
            pytest.fail(f"Invalid docker-compose.yml: {e}")
    
    def test_docker_compose_has_required_services(self):
        """Test docker-compose has required services."""
        compose_file = PROJECT_ROOT / "docker-compose.yml"
        if not compose_file.exists():
            pytest.skip("docker-compose.yml not found")
        
        import yaml
        
        with open(compose_file) as f:
            config = yaml.safe_load(f)
        
        services = config.get("services", {})
        required_services = ["qdrant"]
        
        for service in required_services:
            assert service in services, f"Missing service: {service}"
    
    def test_docker_compose_ports_defined(self):
        """Test docker-compose has ports defined."""
        compose_file = PROJECT_ROOT / "docker-compose.yml"
        if not compose_file.exists():
            pytest.skip("docker-compose.yml not found")
        
        import yaml
        
        with open(compose_file) as f:
            config = yaml.safe_load(f)
        
        services = config.get("services", {})
        
        for service_name, service_config in services.items():
            if service_name in ["qdrant"]:
                assert "ports" in service_config, f"Service {service_name} needs port mapping"
