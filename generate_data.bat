@echo off
title Supply Chain AI - Data Generator
color 0E

echo.
echo ============================================
echo Supply Chain AI Platform - Data Generator
echo ============================================
echo.
echo Choose the number of rows to generate:
echo.
echo   [1] 5,000 rows   (Small - ~10 min embedding)
echo   [2] 10,000 rows  (Medium - ~20 min embedding)
echo   [3] 25,000 rows  (Large - ~50 min embedding)
echo   [4] 50,000 rows  (XL - ~100 min embedding)
echo   [5] Custom
echo.
set /p CHOICE="Enter choice (1-5): "

if "%CHOICE%"=="1" set ROWS=5000
if "%CHOICE%"=="2" set ROWS=10000
if "%CHOICE%"=="3" set ROWS=25000
if "%CHOICE%"=="4" set ROWS=50000
if "%CHOICE%"=="5" (
    set /p ROWS="Enter number of rows: "
)

echo.
echo Generating %ROWS% rows of supply chain data...
echo This may take a moment...
echo.

call .venv\Scripts\activate

python -c "from src.data.data_generator import generate_and_save; df, path = generate_and_save(%ROWS%); print(f'Generated {len(df):,} rows'); print(f'Saved to: {path}')"

echo.
echo ============================================
echo Data generation complete!
echo File: data\sample\supply_chain_data.csv
echo ============================================
echo.
pause
