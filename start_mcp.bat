@echo off
title Supply Chain (PostgreSQL) - MCP Server
color 0B

echo.
echo  ============================================================
echo   SUPPLY CHAIN AI - MCP SERVER
echo   Model Context Protocol for Claude Desktop
echo  ============================================================
echo.

REM Check if Docker is running
echo  [1/3] Checking Docker services...
docker info > nul 2>&1
if errorlevel 1 (
    echo  [ERROR] Docker is not running!
    echo  Please start Docker Desktop first.
    pause
    exit /b 1
)

REM Check Qdrant
curl -s http://localhost:6333/readyz > nul 2>&1
if errorlevel 1 (
    echo  [WARNING] Qdrant not running. Starting Docker services...
    docker-compose up -d
    timeout /t 5 /nobreak > nul
)
echo  [OK] Docker services ready
echo.

REM Check MCP package
echo  [2/3] Checking MCP package...
.venv\Scripts\python.exe -c "import mcp" > nul 2>&1
if errorlevel 1 (
    echo  [INFO] Installing MCP package...
    .venv\Scripts\pip.exe install mcp
)
echo  [OK] MCP package ready
echo.

echo  [3/3] Starting MCP Server...
echo.
echo  ============================================================
echo.
echo    MCP Server is running!
echo.
echo    To use with Claude Desktop:
echo    1. Open Claude Desktop settings
echo    2. Add this server configuration
echo    3. Restart Claude Desktop
echo.
echo    Press Ctrl+C to stop
echo.
echo  ============================================================
echo.

.venv\Scripts\python.exe run_mcp_robust.py

pause
