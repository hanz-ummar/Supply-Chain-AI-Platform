"""
Pytest Configuration
====================
Shared fixtures and configuration for all tests.
"""

import pytest
import pandas as pd
import numpy as np
from pathlib import Path
from unittest.mock import MagicMock, patch
import sys

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


# =============================================================================
# SAMPLE DATA FIXTURES
# =============================================================================

@pytest.fixture
def sample_dataframe():
    """Create a sample supply chain dataframe for testing."""
    np.random.seed(42)
    n_rows = 100
    
    product_types = ["Chemicals", "Safety Gear", "Drilling Equipment", "Pipes & Tubular", "Electrical Components"]
    availability_status = ["In Stock", "Low Stock", "Out Of Stock", "On Order"]
    inspection_results = ["Pass", "Fail", "Pending"]
    customer_segments = ["Refineries", "Pipeline Companies", "Offshore Operators", "Independent Drillers"]
    shipping_methods = ["Air", "Sea", "Rail", "Road"]
    carriers = ["Maersk Energy", "Schlumberger Logistics", "Halliburton", "Baker Hughes"]
    routes = ["Route-A", "Route-B", "Route-C", "Route-D"]
    locations = ["USA", "Germany", "China", "Brazil", "Norway"]
    
    data = {
        # Core fields (lowercase as expected by DataProcessor)
        "sku": [f"SKU-{i:04d}" for i in range(n_rows)],
        "product_type": np.random.choice(product_types, n_rows),
        "price": np.random.uniform(50, 5000, n_rows).round(2),
        "availability": np.random.choice(availability_status, n_rows),
        "stock_levels": np.random.randint(0, 500, n_rows),
        "order_quantities": np.random.randint(10, 100, n_rows),
        "lead_times": np.random.randint(5, 45, n_rows),
        "supplier_name": [f"Supplier-{i % 10}" for i in range(n_rows)],
        "location": np.random.choice(locations, n_rows),
        "defect_rates": np.random.uniform(0, 5, n_rows).round(2),
        "inspection_results": np.random.choice(inspection_results, n_rows, p=[0.85, 0.1, 0.05]),
        "customer_demographics": np.random.choice(customer_segments, n_rows),
        "number_of_products_sold": np.random.randint(10, 1000, n_rows),
        "revenue_generated": np.random.uniform(1000, 100000, n_rows).round(2),
        "shipping_carriers": np.random.choice(carriers, n_rows),
        "transportation_modes": np.random.choice(shipping_methods, n_rows),
        "routes": np.random.choice(routes, n_rows),
        "shipping_times": np.random.randint(1, 30, n_rows),
        "shipping_costs": np.random.uniform(50, 500, n_rows).round(2),
        "production_volumes": np.random.randint(100, 5000, n_rows),
        "manufacturing_lead_time": np.random.randint(5, 30, n_rows),
        "manufacturing_costs": np.random.uniform(100, 2000, n_rows).round(2),
        "costs": np.random.uniform(50, 1000, n_rows).round(2),
    }
    
    return pd.DataFrame(data)


@pytest.fixture
def sample_csv_path(sample_dataframe, tmp_path):
    """Create a temporary CSV file for testing."""
    csv_path = tmp_path / "test_supply_chain.csv"
    sample_dataframe.to_csv(csv_path, index=False)
    return csv_path


@pytest.fixture
def small_dataframe():
    """Create a small dataframe for quick tests."""
    return pd.DataFrame({
        "sku": ["SKU-001", "SKU-002", "SKU-003"],
        "product_type": ["Chemicals", "Safety Gear", "Drilling Equipment"],
        "price": [100.0, 250.0, 5000.0],
        "stock_levels": [50, 5, 0],
        "order_quantities": [20, 10, 15],
        "lead_times": [10, 15, 20],
        "supplier_name": ["Supplier-A", "Supplier-B", "Supplier-C"],
        "defect_rates": [0.5, 1.2, 0.3],
        "availability": ["In Stock", "Low Stock", "Out Of Stock"],
        "number_of_products_sold": [100, 50, 200],
        "revenue_generated": [10000.0, 12500.0, 100000.0],
    })


@pytest.fixture
def empty_dataframe():
    """Create an empty dataframe."""
    return pd.DataFrame()


@pytest.fixture
def invalid_dataframe():
    """Create a dataframe with invalid/missing columns."""
    return pd.DataFrame({
        "InvalidColumn1": [1, 2, 3],
        "InvalidColumn2": ["a", "b", "c"],
    })


# =============================================================================
# MOCK FIXTURES
# =============================================================================

@pytest.fixture
def mock_qdrant_client():
    """Mock Qdrant client."""
    mock_client = MagicMock()
    mock_client.get_collections.return_value = MagicMock(collections=[])
    mock_client.count.return_value = MagicMock(count=5000)
    mock_points = [
        MagicMock(id="1", payload={"document": "doc1"}, score=0.9),
        MagicMock(id="2", payload={"document": "doc2"}, score=0.8),
    ]
    mock_client.query_points.return_value = MagicMock(points=mock_points)
    mock_client.search.return_value = mock_points
    return mock_client


@pytest.fixture
def mock_postgres_connection():
    """Mock PostgreSQL connection."""
    mock_conn = MagicMock()
    mock_conn.execute.return_value = MagicMock(scalar=lambda: 25000)
    return mock_conn


@pytest.fixture
def mock_ollama_response():
    """Mock Ollama LLM response."""
    return """
## Key Findings
- Finding 1: Test finding
- Finding 2: Another finding

## Analysis
This is the analysis section with detailed insights.

## Recommendations
1. Recommendation 1
2. Recommendation 2

## Risks
- Risk 1: Potential issue
"""


@pytest.fixture
def mock_llm(mock_ollama_response):
    """Mock LLM for testing agents."""
    mock = MagicMock()
    mock.chat.return_value = MagicMock(message=MagicMock(content=mock_ollama_response))
    return mock


# =============================================================================
# CONFIG FIXTURES
# =============================================================================

@pytest.fixture
def test_config():
    """Test configuration settings."""
    return {
        "ollama_base_url": "http://localhost:11434",
        "ollama_llm_model": "llama3.1:8b",
        "ollama_embedding_model": "bge-m3:567m",
        "qdrant_host": "localhost",
        "qdrant_port": 6333,
        "postgres_host": "localhost",
        "postgres_port": 5432,
        "postgres_user": "postgres",
        "postgres_db": "supplychain",
        "postgres_table": "supply_chain_data",
    }


# =============================================================================
# AGENT RESULT FIXTURES
# =============================================================================

@pytest.fixture
def sample_agent_result():
    """Sample agent result for testing UI components."""
    return {
        "findings": [
            "Top selling product: Drilling Equipment with $1.5M revenue",
            "Safety Gear shows 15% growth trend",
            "Chemicals category has highest volume",
        ],
        "analysis": "The supply chain analysis reveals strong performance in drilling equipment...",
        "recommendations": [
            "Increase safety gear inventory by 20%",
            "Negotiate bulk pricing with Supplier-A",
            "Optimize shipping routes for faster delivery",
        ],
        "risks": [
            "Single-source dependency on Supplier-B",
            "High defect rate in electrical components",
        ],
    }


@pytest.fixture
def sample_overview_data():
    """Sample overview data for dashboard."""
    return {
        "total_revenue": 3829000000,
        "total_products_sold": 485000,
        "unique_products": 5000,
        "unique_suppliers": 450,
        "product_types": 8,
        "avg_price": 2500.50,
        "avg_defect_rate": 1.25,
        "in_stock_percentage": 82.5,
    }
