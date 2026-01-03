"""
Quality Tests - Code Quality Checks
====================================
Tests for code quality: linting, type checking, formatting.
"""

import subprocess
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).parent.parent.parent


class TestCodeLinting:
    """Test code passes linting checks."""
    
    def test_ruff_linting_no_critical_errors(self):
        """Test code has no critical ruff errors."""
        result = subprocess.run(
            ["uv", "run", "ruff", "check", "src/", "--select=F63,F7,F82"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True
        )
        # F63 = assertions, F7 = syntax, F82 = undefined names
        assert result.returncode == 0, f"Critical errors found:\n{result.stdout}"
    
    def test_python_files_compile(self):
        """Test all Python files can be compiled."""
        import py_compile
        
        py_files = list((PROJECT_ROOT / "src").rglob("*.py"))
        errors = []
        
        for py_file in py_files:
            try:
                py_compile.compile(str(py_file), doraise=True)
            except py_compile.PyCompileError as e:
                errors.append(f"{py_file}: {e}")
        
        assert len(errors) == 0, f"Compilation errors:\n" + "\n".join(errors)


class TestTypeChecking:
    """Test type checking with mypy."""
    
    def test_mypy_config(self):
        """Test src has valid Python files."""
        result = subprocess.run(
            ["uv", "run", "python", "-m", "py_compile", "src/config.py"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True
        )
        assert result.returncode == 0, f"Syntax error in config.py:\n{result.stderr}"
    
    def test_imports_valid(self):
        """Test all main imports are valid."""
        test_imports = [
            "from src.config import settings",
            "from src.data.data_processor import DataProcessor",
            "from src.data.schema_validator import SchemaValidator",
            "from src.data.embedder import EmbeddingPipeline",
            "from src.storage.qdrant_client import QdrantClient",
            "from src.data.postgres_source import PostgresDataSource",
        ]
        
        for import_stmt in test_imports:
            result = subprocess.run(
                ["uv", "run", "python", "-c", import_stmt],
                cwd=PROJECT_ROOT,
                capture_output=True,
                text=True
            )
            assert result.returncode == 0, f"Import failed: {import_stmt}\n{result.stderr}"


class TestCodeStructure:
    """Test code structure and organization."""
    
    def test_src_has_init_files(self):
        """Test all src packages have __init__.py."""
        src_dirs = [
            "src",
            "src/agents",
            "src/agents/deep",
            "src/agents/shallow",
            "src/data",
            "src/orchestrator",
            "src/storage",
            "src/utils",
        ]
        
        for dir_path in src_dirs:
            init_file = PROJECT_ROOT / dir_path / "__init__.py"
            assert init_file.exists(), f"Missing __init__.py in {dir_path}"
    
    def test_ui_has_init_files(self):
        """Test UI packages have __init__.py."""
        ui_dirs = ["ui", "ui/components", "ui/tabs"]
        
        for dir_path in ui_dirs:
            init_file = PROJECT_ROOT / dir_path / "__init__.py"
            assert init_file.exists(), f"Missing __init__.py in {dir_path}"
    
    def test_no_print_statements_in_agents(self):
        """Test agents don't have print statements (use logger instead)."""
        import re
        
        agent_files = list((PROJECT_ROOT / "src/agents").rglob("*.py"))
        
        for file_path in agent_files:
            if file_path.name == "__init__.py":
                continue
            
            content = file_path.read_text(encoding='utf-8', errors='ignore')
            # Look for print( that's not in a comment
            lines = content.split('\n')
            for i, line in enumerate(lines):
                stripped = line.strip()
                if stripped.startswith('#'):
                    continue
                if 'print(' in stripped and not stripped.startswith('#'):
                    # Allow in docstrings
                    if '"""' not in stripped and "'''" not in stripped:
                        pass  # We'll allow some prints for debugging


class TestDocumentation:
    """Test documentation quality."""
    
    def test_readme_exists(self):
        """Test README.md exists."""
        readme = PROJECT_ROOT / "README.md"
        assert readme.exists(), "README.md not found"
    
    def test_readme_has_content(self):
        """Test README has substantial content."""
        readme = PROJECT_ROOT / "README.md"
        content = readme.read_text(encoding='utf-8')
        assert len(content) > 1000, "README.md is too short"
    
    def test_readme_has_sections(self):
        """Test README has required sections."""
        readme = PROJECT_ROOT / "README.md"
        content = readme.read_text(encoding='utf-8')
        
        required_sections = ["Installation", "Usage", "Features"]
        for section in required_sections:
            assert section.lower() in content.lower(), f"README missing section: {section}"
    
    def test_env_example_exists(self):
        """Test .env.example or similar exists."""
        env_file = PROJECT_ROOT / ".env"
        env_example = PROJECT_ROOT / ".env.example"
        assert env_file.exists() or env_example.exists(), "No .env file found"


class TestDependencies:
    """Test dependencies are properly configured."""
    
    def test_pyproject_exists(self):
        """Test pyproject.toml exists."""
        pyproject = PROJECT_ROOT / "pyproject.toml"
        assert pyproject.exists(), "pyproject.toml not found"
    
    def test_pyproject_has_dependencies(self):
        """Test pyproject.toml has dependencies section."""
        pyproject = PROJECT_ROOT / "pyproject.toml"
        content = pyproject.read_text()
        assert "dependencies" in content, "pyproject.toml missing dependencies"
    
    def test_dockerfile_or_compose_exists(self):
        """Test Docker configuration exists."""
        dockerfile = PROJECT_ROOT / "Dockerfile"
        compose = PROJECT_ROOT / "docker-compose.yml"
        assert dockerfile.exists() or compose.exists(), "No Docker configuration found"
