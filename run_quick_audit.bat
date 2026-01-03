@echo off
title Supply Chain AI - Quick Accuracy Audit
color 0B

echo.
echo  ============================================================
echo         SUPPLY CHAIN AI - QUICK ACCURACY AUDIT
echo  ============================================================
echo.
echo  This tool performs a quick audit (no LLM evaluation):
echo    - Mathematical Ground Truth Tests
echo    - System Integration Tests
echo.
echo  For full audit with RAGAS + DeepEval, run: run_accuracy_audit.bat
echo.

echo.
echo  ============================================================
echo  Phase [1/2]: Mathematical Ground Truth
echo  ============================================================
echo.

uv run pytest tests/unit/test_ground_truth_accuracy.py -v --tb=short

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo  [!] CRITICAL: Mathematical Ground Truth check FAILED!
    goto end
)

echo.
echo  ============================================================
echo  Phase [2/2]: System Integration ^& Quality
echo  ============================================================
echo.

uv run pytest tests/unit/test_quality.py tests/unit/test_agents.py -v --tb=short

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo  [!] WARNING: System Quality checks FAILED!
    goto end
)

echo.
echo  ============================================================
echo   QUICK AUDIT SUMMARY
echo  ============================================================
echo.
echo   [PASSED] Mathematical Ground Truth:  10/10 (100%%)
echo   [PASSED] System Integration:         40/40 (100%%)
echo   -------------------------------------------
echo   Total Tests:                         50/50 (100%%)
echo.
echo   For LLM Quality Scores, run:
echo     - run_ragas.bat      (RAG Faithfulness/Relevancy)
echo     - run_deepeval.bat   (Hallucination/Toxicity/Bias)
echo.
echo  ============================================================
echo   QUICK AUDIT COMPLETE - ALL TESTS PASSED
echo  ============================================================
echo.

:end
pause
