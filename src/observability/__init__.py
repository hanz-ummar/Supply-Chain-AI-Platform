"""
Supply Chain AI Platform - Observability Module
================================================
LLMOps observability using Langfuse for tracing, monitoring, and evaluation.
"""

from src.observability.langfuse_tracer import (
    get_tracer,
    trace_llm_call,
    trace_agent,
    trace_embedding,
    trace_rag_query,
    flush_traces,
)

from src.observability.rag_evaluator import (
    get_evaluator,
    evaluate_rag,
    RAGEvaluator,
    EvaluationResult,
)

__all__ = [
    # Langfuse Tracing
    "get_tracer",
    "trace_llm_call",
    "trace_agent",
    "trace_embedding",
    "trace_rag_query",
    "flush_traces",
    # RAGAS Evaluation
    "get_evaluator",
    "evaluate_rag",
    "RAGEvaluator",
    "EvaluationResult",
]
