@echo off
echo.
echo  ============================================================
echo                 DEEPEVAL STRUCTURAL TESTS
echo           Quick validation without LLM (fast)
echo  ============================================================
echo.

REM Activate virtual environment if it exists
if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
)

REM Run DeepEval pytest tests (structural validation)
python -m pytest tests/evaluation/test_deepeval.py -v --tb=short

echo.
echo  ============================================================
echo                 STRUCTURAL TESTS COMPLETE
echo  ============================================================
echo.
echo  For LLM-based scoring (like RAGAS), run: run_deepeval.bat
echo.
pause
