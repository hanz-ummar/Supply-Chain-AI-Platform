@echo off
echo.
echo  ============================================================
echo                    DEEPEVAL EVALUATION TEST
echo           LLM-Based Quality Assessment using Ollama
echo  ============================================================
echo.
echo  Running DeepEval evaluation with LLM scoring...
echo  (Tests hallucination, faithfulness, toxicity, and bias)
echo  (This takes 2-3 minutes as it uses your local LLM)
echo.

REM Activate virtual environment if it exists
if exist ".venv\Scripts\activate.bat" (
    call .venv\Scripts\activate.bat
)

REM Run DeepEval LLM-based evaluation
python -m src.observability.deepeval_evaluator

echo.
pause
