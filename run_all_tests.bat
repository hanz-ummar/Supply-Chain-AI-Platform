@echo off
echo.
echo  ============================================================
echo                    SUPPLY CHAIN AI - FULL TEST SUITE
echo              Export + RAGAS + DeepEval (All-in-One)
echo  ============================================================
echo.

REM Step 1: Export current analysis outputs
echo  [Step 1/3] Exporting analysis outputs...
echo  --------------------------------------------------------
python scripts/export_test_outputs.py
if %ERRORLEVEL% neq 0 (
    echo  ❌ Export failed! Make sure PostgreSQL is running.
    pause
    exit /b 1
)
echo.

REM Step 2: Run RAGAS evaluation
echo  [Step 2/3] Running RAGAS evaluation...
echo  --------------------------------------------------------
echo  (This tests Faithfulness and Answer Relevancy)
echo.
python test_ragas.py
echo.

REM Step 3: Run DeepEval evaluation
echo  [Step 3/3] Running DeepEval evaluation...
echo  --------------------------------------------------------
echo  (This tests Hallucination, Toxicity, and Bias)
echo.
python tests/evaluation/test_deepeval.py
echo.

echo  ============================================================
echo                     ALL TESTS COMPLETE!
echo  ============================================================
echo.
echo  Summary:
echo    - Analysis outputs exported to tests/test_outputs.json
echo    - RAGAS: Tests AI answer quality (Faithfulness, Relevancy)
echo    - DeepEval: Tests for Hallucination, Toxicity, Bias
echo.
echo  Run this script whenever you want to validate AI quality
echo  after making changes to the system.
echo.
pause
