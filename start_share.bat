@echo off
title Share Supply Chain App (Ngrok)
color 0E

echo.
echo  ============================================================
echo   Start Public Access Tunnel (Ngrok)
echo  ============================================================
echo.
echo  This script creates a secure tunnel to your local app (port 8502).
echo  You must have the main application running in another window.
echo.

REM Check if uv is installed
where uv > nul 2>&1
if errorlevel 1 (
    echo  [ERROR] 'uv' tool not found. Please install uv or run python directly.
    pause
    exit /b 1
)

echo  [STEP 1/2] Checking dependencies...
call uv pip install pyngrok > nul 2>&1
if errorlevel 1 (
    echo  [WARNING] Could not install pyngrok via uv. Trying direct execution...
)

echo.
echo  [STEP 2/2] Launching tunnel...
echo.
uv run python share_app.py

pause
