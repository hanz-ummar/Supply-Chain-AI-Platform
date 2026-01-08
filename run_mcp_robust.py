
import sys
import os
import traceback
import logging

# Configure logging to stdout immediately
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    stream=sys.stdout
)

print("--- Starting Robust MCP Server Launcher ---")
print(f"Python: {sys.executable}")
print(f"CWD: {os.getcwd()}")

try:
    print("1. Importing dependencies...")
    import httpx
    import mcp
    import qdrant_client
    print("   Dependencies OK.")
    
    print("2. Importing local modules...")
    sys.path.insert(0, os.getcwd())
    try:
        from src.config import settings
        print(f"   Settings loaded. Qdrant URL: {settings.qdrant.url}")
    except Exception as e:
        print(f"   WARNING: Could not load settings: {e}")

    print("3. Launching mcp_server.py...")
    import mcp_server
    import asyncio
    
    # Run the main function directly
    if hasattr(mcp_server, 'main'):
        print("   Starting server loop...")
        asyncio.run(mcp_server.main())
    else:
        print("   ERROR: mcp_server.py has no main() function?")

except ImportError as e:
    print(f"\nCRITICAL IMPORT ERROR: {e}")
    print("Your virtual environment might be missing packages.")
except Exception as e:
    print(f"\nCRITICAL RUNTIME ERROR: {e}")
    traceback.print_exc()

print("--- Server Exited ---")
