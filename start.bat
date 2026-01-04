@echo off
title Supply Chain AI Platform (PostgreSQL + Qdrant)
color 0B

echo.
echo  ============================================================
echo              SUPPLY CHAIN AI PLATFORM
echo              PostgreSQL Version - LOCAL MODE
echo  ============================================================
echo.

REM Check if Docker is running
echo  [STEP 1/4] Checking Docker...
docker info > nul 2>&1
if errorlevel 1 (
    echo.
    echo  [ERROR] Docker is not running!
    echo  Please start Docker Desktop and try again.
    echo.
    pause
    exit /b 1
)
echo  [OK] Docker is running
echo.

REM Start Docker services (Qdrant only for local mode)
echo  [STEP 2/4] Starting Docker services...
echo            - Qdrant (Vector Database) on port 6333
echo            - PostgreSQL (using local installation on port 5432)
echo.
docker-compose up -d qdrant
if errorlevel 1 (
    echo.
    echo  [ERROR] Failed to start Docker services!
    echo  Check the error above and try again.
    echo.
    pause
    exit /b 1
)
REM Stop Docker Ollama if running (use local Ollama with GPU instead)
docker stop supply_chain_ollama 2>nul
echo  [OK] Docker services started (using LOCAL Ollama for speed)
echo.

REM Wait for services to be ready
echo  [STEP 3/4] Waiting for services to be ready...
echo.

REM Check Qdrant
set /a count=0
:wait_qdrant
curl -s http://localhost:6333/ > nul 2>&1
if errorlevel 1 (
    set /a count+=1
    if %count% geq 30 (
        echo  [WARNING] Qdrant taking longer than expected...
    )
    timeout /t 2 /nobreak > nul
    goto wait_qdrant
)
echo  [OK] Qdrant ready at http://localhost:6333 (Dashboard available)

REM Check PostgreSQL
pg_isready -h localhost -p 5432 -U postgres > nul 2>&1
if errorlevel 1 (
    echo  [WARNING] PostgreSQL not responding - make sure it is running!
) else (
    echo  [OK] PostgreSQL ready at localhost:5432
)
echo.

REM Start Streamlit
echo  [STEP 4/4] Starting Streamlit Application...
echo.
echo  ============================================================
echo.
echo    APPLICATION READY! (PostgreSQL + Qdrant)
echo.
echo    Open in browser: http://localhost:8502
echo.
echo    Services:
echo      - App:        http://localhost:8502
echo      - Qdrant UI:  http://localhost:6333/dashboard
echo      - PostgreSQL: localhost:5432
echo.
echo    Press Ctrl+C to stop the server
echo.
echo  ============================================================
echo.

set PYTHONUNBUFFERED=1
REM Model is now read from .env file
uv run streamlit run app/main.py --server.port 8502

pause
