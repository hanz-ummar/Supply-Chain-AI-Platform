@echo off
title Supply Chain AI Platform - Full Docker Mode
color 0B

echo.
echo  ============================================================
echo              SUPPLY CHAIN AI PLATFORM
echo              Full Docker Deployment
echo  ============================================================
echo.

REM Check if Docker is running
echo  [STEP 1/6] Checking Docker...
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

REM Build and start all Docker services
echo  [STEP 2/6] Starting Docker services...
echo            - Qdrant (Vector Database)
echo            - PostgreSQL (Database)
echo            - Ollama (LLM Server)
echo.
echo  This may take a few minutes on first run...
echo.
docker-compose up -d
if errorlevel 1 (
    echo.
    echo  [ERROR] Failed to start Docker services!
    echo  Check the error above and try again.
    echo.
    pause
    exit /b 1
)
echo  [OK] Docker services started
echo.

REM Wait for services to be healthy
echo  [STEP 3/6] Waiting for Qdrant...
set /a count=0
:wait_qdrant
curl -s http://localhost:6333/collections > nul 2>&1
if errorlevel 1 (
    set /a count+=1
    if %count% geq 30 (
        echo  [WARNING] Qdrant taking longer than expected...
    )
    timeout /t 2 /nobreak > nul
    goto wait_qdrant
)
echo  [OK] Qdrant ready at http://localhost:6333
echo.

echo  [STEP 4/6] Waiting for PostgreSQL...
set /a count=0
:wait_postgres
docker exec supply_chain_postgres pg_isready -U postgres > nul 2>&1
if errorlevel 1 (
    set /a count+=1
    if %count% geq 30 (
        echo  [WARNING] PostgreSQL taking longer than expected...
    )
    timeout /t 2 /nobreak > nul
    goto wait_postgres
)
echo  [OK] PostgreSQL ready at localhost:5432
echo.

echo  [STEP 5/6] Waiting for Ollama...
set /a count=0
:wait_ollama
curl -s http://localhost:11434/api/tags > nul 2>&1
if errorlevel 1 (
    set /a count+=1
    if %count% geq 30 (
        echo  [WARNING] Ollama taking longer than expected...
    )
    timeout /t 2 /nobreak > nul
    goto wait_ollama
)
echo  [OK] Ollama ready at http://localhost:11434
echo.

REM Pull models if needed (safe to run even if already present)
echo  Checking and pulling Ollama models...
echo  (This may take a few minutes on first run)
echo.
docker exec supply_chain_ollama ollama pull qwen3:8b-q4_K_M
docker exec supply_chain_ollama ollama pull bge-m3:567m
echo.
echo  [OK] All models ready
echo.

REM All ready
echo  [STEP 6/6] All services healthy!
echo.
echo  ============================================================
echo.
echo    SUPPLY CHAIN AI PLATFORM IS READY!
echo    (Full Docker Edition)
echo.
echo    App URL:          http://localhost:8502
echo    Qdrant UI:        http://localhost:6333/dashboard
echo    PostgreSQL:       localhost:5433 (Docker)
echo    Ollama API:       http://localhost:11434
echo.
echo    Commands:
echo      View logs:      docker-compose logs -f
echo      Stop all:       docker-compose down
echo      Remove data:    docker-compose down -v
echo.
echo  ============================================================
echo.

REM Start Streamlit locally (connects to Docker services)
echo Starting Streamlit application...
set PYTHONUNBUFFERED=1
set POSTGRES_PORT=5433
set OLLAMA_LLM_MODEL=qwen3:8b-q4_K_M
uv run streamlit run app/main.py --server.port 8502

pause
