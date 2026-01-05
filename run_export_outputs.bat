@echo off
title Supply Chain AI - Export Test Outputs
color 0B

echo.
echo  ============================================================
echo       EXPORT ANALYSIS OUTPUTS FOR RAGAS/DEEPEVAL TESTING
echo  ============================================================
echo.
echo  This script captures current analysis outputs to JSON
echo  for use by RAGAS and DeepEval evaluation tests.
echo.

uv run python scripts/export_test_outputs.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo  [!] EXPORT FAILED! Check PostgreSQL connection.
    goto end
)

echo.
echo  ============================================================
echo  EXPORT COMPLETE!
echo  
echo  Now run:
echo    run_ragas.bat      - Tests AI answer quality
echo    run_deepeval.bat   - Tests hallucination/bias
echo  ============================================================
echo.

:end
pause
