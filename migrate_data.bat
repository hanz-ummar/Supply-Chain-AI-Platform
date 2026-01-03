@echo off
title Migrate Data to Docker PostgreSQL
color 0E

echo.
echo  ============================================================
echo   Migrate Data from Local PostgreSQL to Docker PostgreSQL
echo  ============================================================
echo.

REM Set PostgreSQL bin path (PostgreSQL 18)
set PG_BIN=C:\Program Files\PostgreSQL\18\bin

REM Check if PostgreSQL tools exist
if not exist "%PG_BIN%\pg_dump.exe" (
    echo  [ERROR] PostgreSQL tools not found at %PG_BIN%
    echo  Please edit this script and set the correct PG_BIN path
    echo  Common paths:
    echo    C:\Program Files\PostgreSQL\16\bin
    echo    C:\Program Files\PostgreSQL\15\bin
    echo    C:\Program Files\PostgreSQL\14\bin
    pause
    exit /b 1
)

REM Step 1: Export from local PostgreSQL
echo  [STEP 1/2] Exporting data from LOCAL PostgreSQL (port 5432)...
set PGPASSWORD=Pg@3039
"%PG_BIN%\pg_dump.exe" -h localhost -p 5432 -U postgres -d supplychain -t supply_chain_data --data-only -f data_export.sql

if errorlevel 1 (
    echo  [ERROR] Failed to export from local PostgreSQL
    echo  Make sure local PostgreSQL is running on port 5432
    pause
    exit /b 1
)
echo  [OK] Data exported to data_export.sql
echo.

REM Step 2: Import to Docker PostgreSQL
echo  [STEP 2/2] Importing data to DOCKER PostgreSQL (port 5433)...
docker exec -i supply_chain_postgres psql -U postgres -d supplychain < data_export.sql

if errorlevel 1 (
    echo  [ERROR] Failed to import to Docker PostgreSQL
    pause
    exit /b 1
)
echo  [OK] Data imported successfully!
echo.

REM Cleanup
del data_export.sql 2>nul

echo  ============================================================
echo   Migration Complete!
echo   Your data is now in Docker PostgreSQL
echo  ============================================================
echo.
pause
