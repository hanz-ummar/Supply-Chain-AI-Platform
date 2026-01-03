@echo off
title Supply Chain AI - Big Data Stress Test
color 0C

echo.
echo  ============================================================
echo          SUPPLY CHAIN AI - BIG DATA STRESS TEST
echo  ============================================================
echo.
echo  This test generates a massive dataset (50,000+ rows) and 
echo  benchmarks the system's performance and scalability.
echo.
echo  WARNING: This may take a few minutes depending on your CPU/RAM.
echo.

uv run python tests/performance/test_load_scaling.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo  [!] STRESS TEST FAILED!
    echo  Check system memory and logs for bottlenecks.
    goto end
)

echo.
echo  ============================================================
echo  SCALABILITY VERIFIED: System handled 50,000 rows successfully.
echo  Performance benchmarks have been recorded.
echo  ============================================================
echo.

:end
pause
