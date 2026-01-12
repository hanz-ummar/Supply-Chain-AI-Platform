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
echo  [STEP 1/5] Checking Docker...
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
echo  [STEP 2/5] Starting Docker services...
echo            - Qdrant (Vector Database)
echo            - PostgreSQL (Database)
echo            - Ollama (LLM Server)
echo            - Streamlit (Web App)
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

REM Wait for services to initialize
echo  [STEP 3/5] Waiting for services to initialize...
timeout /t 10 /nobreak > nul
echo  [OK] Services initialized
echo.

REM Check if Ollama models are available
echo  [STEP 4/5] Checking Ollama models...
docker exec supply_chain_ollama ollama list > nul 2>&1
if errorlevel 1 (
    echo  [INFO] Pulling Ollama models (first time setup)...
    docker exec supply_chain_ollama ollama pull llama3.1:8b
    docker exec supply_chain_ollama ollama pull bge-m3:567m
) else (
    echo  [OK] Ollama models already available
)
echo.

REM All ready
echo  [STEP 5/5] All services ready!
echo.
echo  ============================================================
echo.
echo    SUPPLY CHAIN AI PLATFORM IS READY!
echo    (Full Docker Edition)
echo.
echo    App URL:          http://localhost:8501
echo    Qdrant UI:        http://localhost:6333/dashboard
echo    PostgreSQL:       localhost:5433
echo    Ollama API:       http://localhost:11434
echo.
echo    Commands:
echo      View logs:      docker-compose logs -f
echo      Stop all:       docker-compose down
echo      Remove data:    docker-compose down -v
echo.
echo  ============================================================
echo.

REM Open app in browser
echo  Opening app in browser...
start http://localhost:8501

pause
