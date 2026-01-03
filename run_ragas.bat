@echo off
title RAGAS Evaluation - Supply Chain AI
color 0A

echo.
echo  ============================================================
echo                     RAGAS EVALUATION TEST
echo              RAG Quality Assessment using Ollama
echo  ============================================================
echo.
echo  Running RAGAS evaluation...
echo  (This takes 2-3 minutes as it uses your local LLM)
echo.

uv run python test_ragas.py

echo.
pause
