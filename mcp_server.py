"""
Supply Chain AI Platform - MCP Server
======================================
Model Context Protocol server for Claude Desktop integration.
Exposes supply chain data and project resources to Claude.
"""

import os
import sys
import json
import asyncio
import httpx
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Resource,
    Tool,
    TextContent,
    EmbeddedResource,
)

# Initialize MCP Server
server = Server("supply-chain-mcp")

# Ollama embedding helper
async def get_ollama_embedding(text: str) -> list:
    """Get embedding from Ollama bge-m3 model."""
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            "http://localhost:11434/api/embeddings",
            json={
                "model": "bge-m3:567m",
                "prompt": text
            }
        )
        if response.status_code == 200:
            return response.json().get("embedding", [])
        return []

# =============================================================================
# RESOURCES - Static content Claude can read
# =============================================================================

@server.list_resources()
async def list_resources():
    """List available resources."""
    return [
        Resource(
            uri="readme://project",
            name="Project README",
            description="Supply Chain AI Platform documentation",
            mimeType="text/markdown",
        ),
        Resource(
            uri="docs://architecture",
            name="Architecture Overview",
            description="System architecture and technical details",
            mimeType="text/plain",
        ),
        Resource(
            uri="data://summary",
            name="Data Summary",
            description="Overview of loaded supply chain data",
            mimeType="application/json",
        ),
    ]


@server.read_resource()
async def read_resource(uri: str):
    """Read a specific resource."""
    
    if uri == "readme://project":
        readme_path = PROJECT_ROOT / "README.md"
        if readme_path.exists():
            return readme_path.read_text(encoding="utf-8")
        return "README.md not found"
    
    elif uri == "docs://architecture":
        return """
Supply Chain AI Platform Architecture (PostgreSQL Edition)
===========================================================

LAYERS:
1. UI Layer (Streamlit) - Web interface with 10 tabs
2. Application Layer - Agent orchestration via LangGraph
3. AI Layer - Ollama LLM (llama3.1:8b) + Embeddings (bge-m3)
4. Storage Layer - ChromaDB (vectors) + PostgreSQL (data)

AGENTS:
- Forecast Agent: Demand prediction
- Inventory Agent: Stock optimization
- Supplier Agent: Vendor performance
- Logistics Agent: Shipping analysis
- Manufacturing Agent: Quality control
- Risk Agent: Vulnerability assessment
- Procurement Agent: Order planning
- Summary Agent: Executive summary

DATA FLOW:
PostgreSQL → Fetch Data → Validation → Processing → Embedding → Agent Analysis → Display
"""
    
    elif uri == "data://summary":
        try:
            from src.storage.qdrant_client import QdrantClient
            client = QdrantClient()
            count = client.client.count(collection_name=client.collection_name).count
            return json.dumps({
                "vectors_count": count,
                "collection": client.collection_name,
                "status": "ready" if count > 0 else "empty"
            })
        except Exception as e:
            return json.dumps({"error": str(e)})
    
    return f"Unknown resource: {uri}"


# =============================================================================
# TOOLS - Functions Claude can call
# =============================================================================

@server.list_tools()
async def list_tools():
    """List available tools."""
    return [
        Tool(
            name="query_supply_chain",
            description="Search supply chain data using natural language. Returns relevant inventory, supplier, and logistics information.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Natural language query about supply chain data (e.g., 'low stock items', 'supplier quality issues')"
                    },
                    "n_results": {
                        "type": "integer",
                        "description": "Number of results to return (default: 10)",
                        "default": 10
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="get_inventory_status",
            description="Get current inventory status including low stock alerts and stock levels by product type.",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_type": {
                        "type": "string",
                        "description": "Optional: Filter by product type (e.g., 'Chemicals', 'Safety Gear')"
                    }
                }
            }
        ),
        Tool(
            name="get_supplier_info",
            description="Get supplier performance information including quality metrics and lead times.",
            inputSchema={
                "type": "object",
                "properties": {
                    "supplier_name": {
                        "type": "string",
                        "description": "Optional: Specific supplier name to look up"
                    }
                }
            }
        ),
        Tool(
            name="get_sample_data",
            description="Get sample records from the supply chain data to understand the data structure.",
            inputSchema={
                "type": "object",
                "properties": {
                    "count": {
                        "type": "integer",
                        "description": "Number of sample records to return (default: 5)",
                        "default": 5
                    }
                }
            }
        ),
        Tool(
            name="read_project_file",
            description="Read a file from the project directory (code, config, docs).",
            inputSchema={
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Relative path to file (e.g., 'src/config.py', 'README.md')"
                    }
                },
                "required": ["file_path"]
            }
        ),
        Tool(
            name="list_project_files",
            description="List files in a project directory.",
            inputSchema={
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "Directory to list (e.g., 'src', 'ui', 'app'). Default is project root.",
                        "default": ""
                    }
                }
            }
        ),
        Tool(
            name="get_qdrant_stats",
            description="Get statistics about the Qdrant vector database.",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict):
    """Execute a tool."""
    
    if name == "query_supply_chain":
        query = arguments.get("query", "")
        n_results = arguments.get("n_results", 10)
        
        try:
            # Get embedding from Ollama (same model used for indexing)
            embedding = await get_ollama_embedding(query)
            
            if not embedding:
                return [TextContent(type="text", text="Error: Could not get embedding from Ollama. Is Ollama running?")]
            
            from src.storage.qdrant_client import QdrantClient
            client = QdrantClient()
            
            # Use the wrapper's query method
            results = client.query(query_embeddings=[embedding], n_results=n_results)
            
            if results and results.get("success") and results["results"]["documents"]:
                docs = results["results"]["documents"][0]
                output = f"Found {len(docs)} results for '{query}':\n\n"
                for i, doc in enumerate(docs, 1):
                    output += f"{i}. {doc[:400]}\n\n"
                return [TextContent(type="text", text=output)]
            else:
                return [TextContent(type="text", text=f"No results found for '{query}'")]
                
        except Exception as e:
            return [TextContent(type="text", text=f"Error querying Qdrant: {str(e)}")]
    
    elif name == "get_inventory_status":
        product_type = arguments.get("product_type", "")
        
        try:
            query = f"low stock inventory reorder {product_type}" if product_type else "low stock inventory alerts reorder point"
            embedding = await get_ollama_embedding(query)
            
            if not embedding:
                return [TextContent(type="text", text="Error: Could not get embedding from Ollama")]
            
            from src.storage.qdrant_client import QdrantClient
            client = QdrantClient()
            
            results = client.query(query_embeddings=[embedding], n_results=15)
            
            if results and results.get("success") and results["results"]["documents"]:
                docs = results["results"]["documents"][0]
                output = f"Inventory Status{f' for {product_type}' if product_type else ''}:\n\n"
                for i, doc in enumerate(docs, 1):
                    output += f"{i}. {doc[:350]}\n\n"
                return [TextContent(type="text", text=output)]
            else:
                return [TextContent(type="text", text="No inventory data found")]
                
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {str(e)}")]
    
    elif name == "get_supplier_info":
        supplier_name = arguments.get("supplier_name", "")
        
        try:
            query = f"supplier {supplier_name} quality defect rate performance" if supplier_name else "supplier performance quality metrics defect"
            embedding = await get_ollama_embedding(query)
            
            if not embedding:
                return [TextContent(type="text", text="Error: Could not get embedding from Ollama")]
            
            from src.storage.qdrant_client import QdrantClient
            client = QdrantClient()
            
            results = client.query(query_embeddings=[embedding], n_results=15)
            
            if results and results.get("success") and results["results"]["documents"]:
                docs = results["results"]["documents"][0]
                output = f"Supplier Information{f' for {supplier_name}' if supplier_name else ''}:\n\n"
                for i, doc in enumerate(docs, 1):
                    output += f"{i}. {doc[:350]}\n\n"
                return [TextContent(type="text", text=output)]
            else:
                return [TextContent(type="text", text="No supplier data found")]
                
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {str(e)}")]
    
    elif name == "get_sample_data":
        count = arguments.get("count", 5)
        
        try:
            from src.storage.qdrant_client import QdrantClient
            client = QdrantClient()
            
            # Use scroll to get random-ish points
            results = client.client.scroll(
                collection_name=client.collection_name, 
                limit=count,
                with_payload=True,
                with_vectors=False
            )
            
            if results and results[0]:
                points = results[0]
                output = f"Sample of {len(points)} records from supply chain data:\n\n"
                for i, point in enumerate(points, 1):
                    doc = point.payload.get("document", "No content")
                    output += f"--- Record {i} ---\n{doc[:500]}\n\n"
                return [TextContent(type="text", text=output)]
            else:
                return [TextContent(type="text", text="No data found in collection")]
                
        except Exception as e:
            return [TextContent(type="text", text=f"Error: {str(e)}")]
    
    elif name == "read_project_file":
        file_path = arguments.get("file_path", "")
        full_path = PROJECT_ROOT / file_path
        
        if not full_path.exists():
            return [TextContent(type="text", text=f"File not found: {file_path}")]
        
        if not str(full_path.resolve()).startswith(str(PROJECT_ROOT.resolve())):
            return [TextContent(type="text", text="Access denied: Path outside project")]
        
        try:
            content = full_path.read_text(encoding="utf-8")
            # Limit content size
            if len(content) > 10000:
                content = content[:10000] + "\n\n... [truncated, file too large]"
            return [TextContent(type="text", text=f"File: {file_path}\n\n{content}")]
        except Exception as e:
            return [TextContent(type="text", text=f"Error reading file: {str(e)}")]
    
    elif name == "list_project_files":
        directory = arguments.get("directory", "")
        target_dir = PROJECT_ROOT / directory if directory else PROJECT_ROOT
        
        if not target_dir.exists():
            return [TextContent(type="text", text=f"Directory not found: {directory}")]
        
        try:
            files = []
            for item in target_dir.iterdir():
                if item.name.startswith("."):
                    continue
                if item.name in ["__pycache__", ".venv", "node_modules"]:
                    continue
                    
                prefix = "📁 " if item.is_dir() else "📄 "
                files.append(f"{prefix}{item.name}")
            
            output = f"Files in {directory or 'project root'}:\n\n" + "\n".join(sorted(files))
            return [TextContent(type="text", text=output)]
        except Exception as e:
            return [TextContent(type="text", text=f"Error listing files: {str(e)}")]
    
    elif name == "get_qdrant_stats":
        try:
            from src.storage.qdrant_client import QdrantClient
            client = QdrantClient()
            collections = client.client.get_collections().collections
            
            stats = "Qdrant Statistics:\n\n"
            for col in collections:
                count = client.client.count(collection_name=col.name).count
                stats += f"• Collection: {col.name}\n"
                stats += f"  Documents: {count:,}\n\n"
            
            if not collections:
                stats += "No collections found."
            
            return [TextContent(type="text", text=stats)]
        except Exception as e:
            return [TextContent(type="text", text=f"Error connecting to Qdrant: {str(e)}")]
    
    return [TextContent(type="text", text=f"Unknown tool: {name}")]


# =============================================================================
# MAIN
# =============================================================================

async def main():
    """Run the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
