# Claude Desktop MCP Configuration

## Setup Instructions

### 1. Install Claude Desktop
Download from: https://claude.ai/download

### 2. Configure MCP Server

Open Claude Desktop settings and add this configuration:

**Windows Path:** `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "supply-chain": {
      "command": "D:/AI Projects/Supply_Chain_Management/.venv/Scripts/python.exe",
      "args": ["D:/AI Projects/Supply_Chain_Management/mcp_server.py"],
      "env": {}
    }
  }
}
```

### 3. Restart Claude Desktop

After saving the configuration, restart Claude Desktop.

### 4. Verify Connection

In Claude Desktop, you should see the supply-chain server connected.
Try asking: "What tools do you have for supply chain?"

## Available Tools

| Tool | Description |
|------|-------------|
| `query_supply_chain` | Search supply chain data |
| `get_inventory_status` | Get inventory levels |
| `get_supplier_info` | Get supplier performance |
| `read_project_file` | Read project files |
| `list_project_files` | List directory contents |
| `get_chromadb_stats` | Get database statistics |

## Available Resources

| Resource | Description |
|----------|-------------|
| `readme://project` | Project documentation |
| `docs://architecture` | System architecture |
| `data://summary` | Data overview |

## Example Queries

- "What does this project do?" (reads README)
- "Which products are low stock?" (queries ChromaDB)
- "Show me supplier performance data"
- "What files are in the src folder?"
- "How many documents are in ChromaDB?"

## Troubleshooting

### Server Not Connecting
1. Ensure Docker is running (ChromaDB + MinIO)
2. Check MCP package is installed: `pip install mcp`
3. Verify the path in config matches your project location

### No Data Found
1. Make sure you've run the analysis in Streamlit first
2. Data must be embedded in ChromaDB before MCP can query it

## Requirements

- Docker Desktop (running)
- ChromaDB container (port 8000)
- MinIO container (port 9000)
- Python virtual environment with MCP package
