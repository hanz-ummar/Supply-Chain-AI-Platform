@echo off
title Supply Chain AI - Test Runner
color 0E

echo.
echo  ============================================================
echo              SUPPLY CHAIN AI - TEST RUNNER
echo  ============================================================
echo.

echo  Select test type:
echo  1. All Tests
echo  2. Unit Tests Only
echo  3. Integration Tests Only
echo  4. End-to-End Tests Only
echo  5. Run with Coverage Report
echo  6. Quality Tests Only (Linting, Structure, Docs)
echo  7. Run Ruff Linting
echo  8. Run All Quality Checks (Ruff + Black + Tests)
echo  9. Mathematical Ground Truth Only (Accuracy Check)
echo  10. Big Data Stress Test (50,000+ Rows Benchmark)
echo.

set /p choice=Enter choice (1-10): 

if "%choice%"=="1" (
    echo.
    echo  Running ALL tests...
    uv run pytest tests/ -v
)

if "%choice%"=="2" (
    echo.
    echo  Running UNIT tests...
    uv run pytest tests/unit/ -v
)

if "%choice%"=="3" (
    echo.
    echo  Running INTEGRATION tests...
    uv run pytest tests/integration/ -v
)

if "%choice%"=="4" (
    echo.
    echo  Running E2E tests...
    uv run pytest tests/e2e/ -v
)

if "%choice%"=="5" (
    echo.
    echo  Running tests with COVERAGE...
    uv run pytest tests/ -v --cov=src --cov-report=html --cov-report=term
    echo.
    echo  Coverage report saved to: htmlcov/index.html
)

if "%choice%"=="6" (
    echo.
    echo  Running QUALITY tests...
    uv run pytest tests/unit/test_quality.py -v
)

if "%choice%"=="7" (
    echo.
    echo  Running RUFF linting...
    uv run ruff check src/ app/ ui/ --fix
)

if "%choice%"=="8" (
    echo.
    echo  Running ALL quality checks...
    echo.
    echo  [1/3] Running Ruff...
    uv run ruff check src/ app/ ui/
    echo.
    echo  [2/3] Checking imports...
    uv run python -c "from src.config import settings; print('Imports OK')"
    echo.
    echo  [3/3] Running Quality Tests...
    uv run pytest tests/unit/test_quality.py -v
)

if "%choice%"=="9" (
    echo.
    echo  Running MATHEMATICAL GROUND TRUTH tests...
    uv run pytest tests/unit/test_ground_truth_accuracy.py -v
)

if "%choice%"=="10" (
    echo.
    echo  Running BIG DATA STRESS TEST (50,000+ rows)...
    uv run python tests/performance/test_load_scaling.py
)

echo.
echo  ============================================================
echo  Tests completed!
echo  ============================================================
echo.

pause
