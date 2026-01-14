"""
Supply Chain AI Platform - Configuration Module
================================================
Centralized configuration using Pydantic Settings.
Loads from environment variables and .env file.
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class OllamaSettings(BaseSettings):
    """Ollama LLM and Embedding configuration."""
    
    model_config = SettingsConfigDict(
        env_prefix="OLLAMA_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
    
    base_url: str = Field(default="http://localhost:11434", description="Ollama server URL")
    llm_model: str = Field(default="qwen3:8b-q4_K_M", description="LLM model name")
    embedding_model: str = Field(default="bge-m3:567m", description="Embedding model name")
    request_timeout: int = Field(default=300, description="Request timeout in seconds")
    num_ctx: int = Field(default=8192, description="Context window size - expanded for complex analysis")


class PostgresSettings(BaseSettings):
    """PostgreSQL database configuration."""
    
    model_config = SettingsConfigDict(env_prefix="POSTGRES_")
    
    host: str = Field(default="localhost", description="PostgreSQL host")
    port: int = Field(default=5432, description="PostgreSQL port")
    user: str = Field(default="postgres", description="Database user")
    password: str = Field(default="Pg@3039", description="Database password")
    db: str = Field(default="supplychain", description="Database name")
    table: str = Field(default="supply_chain_data", description="Table name")
    
    @property
    def connection_string(self) -> str:
        """Get SQLAlchemy connection string with URL-encoded password."""
        from urllib.parse import quote_plus
        encoded_password = quote_plus(self.password)
        return f"postgresql://{self.user}:{encoded_password}@{self.host}:{self.port}/{self.db}"


class QdrantSettings(BaseSettings):
    """Qdrant vector database configuration."""
    
    model_config = SettingsConfigDict(env_prefix="QDRANT_")
    
    host: str = Field(default="localhost", description="Qdrant host")
    port: int = Field(default=6333, description="Qdrant port")
    collection_name: str = Field(default="supply_chain_vectors", description="Collection name")
    vector_size: int = Field(default=1024, description="Embedding vector dimensions (bge-m3)")
    
    @property
    def url(self) -> str:
        """Get the full Qdrant URL."""
        return f"http://{self.host}:{self.port}"
    
    @property
    def dashboard_url(self) -> str:
        """Get the Qdrant dashboard URL."""
        return f"http://{self.host}:{self.port}/dashboard"


class DataProcessingSettings(BaseSettings):
    """Data processing configuration."""
    
    embedding_batch_size: int = Field(default=10, description="Batch size for embeddings")
    max_concurrent_requests: int = Field(default=2, description="Max concurrent LLM requests")
    chunk_size: int = Field(default=512, description="Text chunk size for embedding")
    chunk_overlap: int = Field(default=50, description="Chunk overlap")


class AppSettings(BaseSettings):
    """Application-level settings."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
    
    # App Info
    app_name: str = Field(default="Supply Chain Intelligence Platform")
    app_version: str = Field(default="2.0.0")
    debug_mode: bool = Field(default=False)
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field(default="INFO")
    
    # Streamlit
    streamlit_port: int = Field(default=8502)
    streamlit_theme: Literal["light", "dark"] = Field(default="dark")
    
    # Sub-settings
    ollama: OllamaSettings = Field(default_factory=OllamaSettings)
    postgres: PostgresSettings = Field(default_factory=PostgresSettings)
    qdrant: QdrantSettings = Field(default_factory=QdrantSettings)
    processing: DataProcessingSettings = Field(default_factory=DataProcessingSettings)


@lru_cache()
def get_settings() -> AppSettings:
    """
    Get cached application settings.
    Uses lru_cache to ensure settings are loaded only once.
    """
    return AppSettings()


# Convenience exports
settings = get_settings()


# CSV Schema Definition
CSV_SCHEMA = {
    "required_columns": [
        "order_date",
        "shipping_date",
        "arrival_date",
        "product_type",
        "sku",
        "price",
        "availability",
        "number_of_products_sold",
        "revenue_generated",
        "customer_demographics",
        "stock_levels",
        "lead_times",
        "order_quantities",
        "shipping_times",
        "shipping_carriers",
        "shipping_costs",
        "supplier_name",
        "location",
        "production_volumes",
        "manufacturing_lead_time",
        "manufacturing_costs",
        "inspection_results",
        "defect_rates",
        "transportation_modes",
        "routes",
        "costs",
    ],
    "column_types": {
        "order_date": "date",
        "shipping_date": "date",
        "arrival_date": "date",
        "product_type": "string",
        "sku": "string",
        "price": "float",
        "availability": "string",
        "number_of_products_sold": "int",
        "revenue_generated": "float",
        "customer_demographics": "string",
        "stock_levels": "int",
        "lead_times": "int",
        "order_quantities": "int",
        "shipping_times": "int",
        "shipping_carriers": "string",
        "shipping_costs": "float",
        "supplier_name": "string",
        "location": "string",
        "production_volumes": "int",
        "manufacturing_lead_time": "int",
        "manufacturing_costs": "float",
        "inspection_results": "string",
        "defect_rates": "float",
        "transportation_modes": "string",
        "routes": "string",
        "costs": "float",
    },
}

# Product Types and their characteristics
PRODUCT_TYPES = {
    "Drilling Equipment": {
        "prefix": "DRL",
        "price_range": (5000, 50000),
        "lead_time_range": (30, 90),
        "defect_rate_range": (0.5, 2.0),
    },
    "Chemicals": {
        "prefix": "CHM",
        "price_range": (100, 2000),
        "lead_time_range": (7, 21),
        "defect_rate_range": (0.1, 1.0),
    },
    "Raw Material": {
        "prefix": "RAW",
        "price_range": (50, 500),
        "lead_time_range": (14, 45),
        "defect_rate_range": (0.2, 1.5),
    },
    "Safety Gear": {
        "prefix": "SAF",
        "price_range": (20, 500),
        "lead_time_range": (5, 14),
        "defect_rate_range": (0.1, 0.5),
    },
    "Pipes & Tubular": {
        "prefix": "PIP",
        "price_range": (200, 5000),
        "lead_time_range": (21, 60),
        "defect_rate_range": (0.3, 1.5),
    },
    "Valves & Fittings": {
        "prefix": "VAL",
        "price_range": (100, 3000),
        "lead_time_range": (14, 45),
        "defect_rate_range": (0.2, 1.0),
    },
    "Electrical Components": {
        "prefix": "ELC",
        "price_range": (50, 2000),
        "lead_time_range": (10, 30),
        "defect_rate_range": (0.3, 1.2),
    },
    "Lubricants": {
        "prefix": "LUB",
        "price_range": (30, 300),
        "lead_time_range": (3, 14),
        "defect_rate_range": (0.1, 0.5),
    },
}

# Suppliers and locations
SUPPLIERS = {
    "Global Energy Services": "Aberdeen, UK",
    "Alberta Field Services": "Calgary, Canada",
    "Nordic Offshore Supply": "Stavanger, Norway",
    "Texas Oilfield Supplies": "Houston, USA",
    "Middle East Procurement": "Dubai, UAE",
    "Asia Pacific Drilling": "Singapore",
    "Gulf Coast Equipment": "New Orleans, USA",
    "North Sea Logistics": "Rotterdam, Netherlands",
    "Brazilian Energy Partners": "Rio de Janeiro, Brazil",
    "Australian Mining Supply": "Perth, Australia",
}

# Shipping carriers
SHIPPING_CARRIERS = [
    "Maersk Energy",
    "Knight Transport",
    "DHL Industrial",
    "Halliburton Logistics",
    "Baker Hughes Transport",
    "Schlumberger Shipping",
    "FedEx Freight",
    "DB Schenker",
]

# Transportation modes
TRANSPORTATION_MODES = ["Sea", "Road", "Air", "Rail"]

# Routes
ROUTES = [
    "Houston -> Aberdeen",
    "Rio -> Houston",
    "Dammam -> Shanghai",
    "Rotterdam -> Singapore",
    "Dubai -> Mumbai",
    "Calgary -> Houston",
    "Stavanger -> Aberdeen",
    "Singapore -> Perth",
    "Aberdeen -> Rotterdam",
    "Houston -> Dubai",
    "Shanghai -> Singapore",
    "Mumbai -> Perth",
]

# Customer demographics
CUSTOMER_DEMOGRAPHICS = [
    "State Oil Co",
    "Refineries",
    "Independent Drillers",
    "Offshore Operators",
    "Pipeline Companies",
    "Petrochemical Plants",
    "Drilling Contractors",
    "Service Companies",
]

# Availability statuses
AVAILABILITY_STATUSES = ["In Stock", "Out of Stock", "Low Stock", "On Order"]

# Inspection results
INSPECTION_RESULTS = ["Pass", "Fail", "Conditional Pass"]
