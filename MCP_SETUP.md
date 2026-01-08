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
    "supply-chain-v2": {
      "command": "D:/AI Projects/Supply_Chain_PostgreSQL/.venv/Scripts/python.exe",
      "args": ["D:/AI Projects/Supply_Chain_PostgreSQL/mcp_server.py"],
      "env": {
        "PYTHONIOENCODING": "utf-8"
      }
    }
  }
}
```

### 3. Restart Claude Desktop

After saving the configuration, restart Claude Desktop.

### 4. Verify Connection

In Claude Desktop, you should see the `supply-chain-v2` server connected.
Try asking: "What postgres tools are available?"

## Available Tools (PostgreSQL Project)

| Tool | Description |
|------|-------------|
| `query_supply_chain_pg` | Search supply chain data |
| `get_inventory_status_pg` | Get inventory levels |
| `get_supplier_info_pg` | Get supplier performance |
| `read_project_file_pg` | Read project files |
| `list_project_files_pg` | List directory contents |
| `get_qdrant_stats_pg` | Get database statistics |

## Example Queries

- **Inventory**: "Use the postgres tools to check inventory levels for 'Drilling Equipment'."
- **Suppliers**: "Find which suppliers have the highest defect rates using postgres data."
- **Analysis**: "Analyze the risk factors for 'Global Energy Services' based on their recent quality history."
- **System**: "List all files in the postgres project src directory and read the README."

## Troubleshooting

### Server Not Connecting
1. **Run `start_mcp.bat`**: Ensure the terminal window says "Starting server loop...".
2. **Check Logs**: The terminal uses a robust launcher that will print import errors directly.
3. **Services**: Ensure Docker (Qdrant) and Ollama (`http://localhost:11434`) are running.

### Performance Issues
- If queries are slow, ensure Ollama has loaded the embedding model (first request takes 10-20s).
- Run the Streamlit app (`start.bat`) first to populate the database if it is empty.
