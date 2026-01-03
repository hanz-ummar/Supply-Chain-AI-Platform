"""
Supply Chain AI Platform - RAG Evaluation Module
=================================================
RAGAS-based evaluation for measuring RAG quality.

Metrics:
- Faithfulness: Is the answer grounded in context?
- Answer Relevancy: Does the answer address the question?
- Context Precision: Are retrieved docs relevant?
- Context Recall: Did we retrieve all needed info?

Setup:
- Uses Ollama for evaluation LLM (same as main app)
- Scores are logged to Langfuse for tracking
"""

import os
import math
from typing import Any
from dataclasses import dataclass
from datetime import datetime

from dotenv import load_dotenv
load_dotenv()

from src.utils.helpers import logger
from src.config import settings

# Try to import RAGAS
RAGAS_AVAILABLE = False
try:
    from ragas import evaluate
    from ragas.metrics import (
        faithfulness,
        answer_relevancy,
        context_precision,
        context_recall,
    )
    from ragas.llms import LangchainLLMWrapper
    from ragas.embeddings import LangchainEmbeddingsWrapper
    from langchain_ollama import ChatOllama, OllamaEmbeddings
    from datasets import Dataset
    
    RAGAS_AVAILABLE = True
    logger.info("✓ RAGAS evaluation available")
except ImportError as e:
    logger.warning(f"RAGAS not fully available: {e}")


@dataclass
class EvaluationResult:
    """Result from a single RAG evaluation."""
    question: str
    answer: str
    contexts: list[str]
    faithfulness_score: float = 0.0
    relevancy_score: float = 0.0
    context_precision_score: float = 0.0
    context_recall_score: float = 0.0
    overall_score: float = 0.0
    timestamp: str = ""
    
    def to_dict(self) -> dict[str, Any]:
        return {
            "question": self.question,
            "answer": self.answer,
            "contexts_count": len(self.contexts),
            "faithfulness": round(self.faithfulness_score, 3),
            "answer_relevancy": round(self.relevancy_score, 3),
            "context_precision": round(self.context_precision_score, 3),
            "context_recall": round(self.context_recall_score, 3),
            "overall_score": round(self.overall_score, 3),
            "timestamp": self.timestamp,
        }


class RAGEvaluator:
    """
    RAGAS-based evaluator for RAG quality assessment.
    
    Uses Ollama for evaluation to avoid external API costs.
    """
    
    _instance = None
    
    def __new__(cls):
        """Singleton pattern."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize the evaluator with Ollama LLM."""
        if self._initialized:
            return
            
        self._initialized = True
        self.enabled = False
        self.llm = None
        self.embeddings = None
        self.evaluation_history: list[EvaluationResult] = []
        
        if not RAGAS_AVAILABLE:
            logger.info("RAGAS not available - evaluation disabled")
            return
        
        try:
            # Setup Ollama LLM for RAGAS
            ollama_llm = ChatOllama(
                model=settings.ollama.llm_model,
                base_url=settings.ollama.base_url,
                temperature=0,  # Deterministic for evaluation
            )
            self.llm = LangchainLLMWrapper(ollama_llm)
            
            # Setup Ollama Embeddings for RAGAS
            ollama_embeddings = OllamaEmbeddings(
                model=settings.ollama.embedding_model,
                base_url=settings.ollama.base_url,
            )
            self.embeddings = LangchainEmbeddingsWrapper(ollama_embeddings)
            
            self.enabled = True
            logger.info("✓ RAG Evaluator initialized with Ollama")
            
        except Exception as e:
            logger.warning(f"Failed to initialize RAG Evaluator: {e}")
    
    def evaluate_single(
        self,
        question: str,
        answer: str,
        contexts: list[str],
        ground_truth: str = None,
    ) -> EvaluationResult:
        """
        Evaluate a single RAG interaction.
        
        Args:
            question: The user's question
            answer: The LLM-generated answer
            contexts: List of retrieved context strings
            ground_truth: Optional expected answer for recall calculation
            
        Returns:
            EvaluationResult with scores
        """
        result = EvaluationResult(
            question=question,
            answer=answer,
            contexts=contexts,
            timestamp=datetime.now().isoformat(),
        )
        
        if not self.enabled:
            logger.debug("Evaluation skipped - RAGAS not enabled")
            return result
        
        try:
            # Prepare dataset for RAGAS
            data = {
                "question": [question],
                "answer": [answer],
                "contexts": [contexts],
            }
            
            # Add ground truth if provided (needed for recall)
            if ground_truth:
                data["ground_truth"] = [ground_truth]
            
            dataset = Dataset.from_dict(data)
            
            # Select metrics based on available data
            # Note: context_precision and context_recall require 'reference' (ground_truth)
            # Only faithfulness and answer_relevancy work without ground_truth
            if ground_truth:
                metrics = [faithfulness, answer_relevancy, context_precision, context_recall]
            else:
                metrics = [faithfulness, answer_relevancy]
            
            # Run evaluation
            logger.debug(f"Running RAGAS evaluation for: {question[:50]}...")
            
            eval_result = evaluate(
                dataset=dataset,
                metrics=metrics,
                llm=self.llm,
                embeddings=self.embeddings,
            )
            
            # Extract scores with NaN handling
            # Ollama models sometimes produce invalid JSON causing NaN in RAGAS
            scores = eval_result.to_pandas().iloc[0].to_dict()
            
            def safe_score(value, default=0.0) -> float:
                """Safely extract score, handling NaN and None values."""
                if value is None:
                    return default
                try:
                    float_val = float(value)
                    if math.isnan(float_val):
                        return default
                    return float_val
                except (ValueError, TypeError):
                    return default
            
            result.faithfulness_score = safe_score(scores.get("faithfulness"))
            result.relevancy_score = safe_score(scores.get("answer_relevancy"))
            result.context_precision_score = safe_score(scores.get("context_precision"))
            result.context_recall_score = safe_score(scores.get("context_recall"))
            
            # Calculate overall score (average of available valid metrics)
            available_scores = [
                result.faithfulness_score,
                result.relevancy_score,
            ]
            if ground_truth:
                available_scores.extend([
                    result.context_precision_score,
                    result.context_recall_score,
                ])
            
            # Only count scores > 0 for averaging
            valid_scores = [s for s in available_scores if s > 0]
            result.overall_score = sum(valid_scores) / len(valid_scores) if valid_scores else 0.0
            
            # Store in history
            self.evaluation_history.append(result)
            
            # Format display values (show "N/A" for failed metrics in log)
            faith_str = f"{result.faithfulness_score:.2f}" if result.faithfulness_score > 0 else "N/A"
            rel_str = f"{result.relevancy_score:.2f}" if result.relevancy_score > 0 else "N/A"
            prec_str = f"{result.context_precision_score:.2f}" if result.context_precision_score > 0 else "N/A"
            
            logger.info(
                f"RAG Evaluation: Faithfulness={faith_str}, "
                f"Relevancy={rel_str}, "
                f"Precision={prec_str}, "
                f"Overall={result.overall_score:.2f}"
            )
            
            # Log to Langfuse if available
            self._log_to_langfuse(result)
            
            return result
            
        except Exception as e:
            logger.error(f"RAGAS evaluation failed: {e}")
            return result
    
    def evaluate_batch(
        self,
        evaluations: list[dict[str, Any]],
    ) -> list[EvaluationResult]:
        """
        Evaluate multiple RAG interactions.
        
        Args:
            evaluations: List of dicts with 'question', 'answer', 'contexts', and optional 'ground_truth'
            
        Returns:
            List of EvaluationResult objects
        """
        results = []
        for eval_data in evaluations:
            result = self.evaluate_single(
                question=eval_data.get("question", ""),
                answer=eval_data.get("answer", ""),
                contexts=eval_data.get("contexts", []),
                ground_truth=eval_data.get("ground_truth"),
            )
            results.append(result)
        return results
    
    def get_average_scores(self) -> dict[str, float]:
        """Get average scores from evaluation history."""
        if not self.evaluation_history:
            return {
                "avg_faithfulness": 0.0,
                "avg_relevancy": 0.0,
                "avg_context_precision": 0.0,
                "avg_overall": 0.0,
                "total_evaluations": 0,
            }
        
        n = len(self.evaluation_history)
        return {
            "avg_faithfulness": sum(r.faithfulness_score for r in self.evaluation_history) / n,
            "avg_relevancy": sum(r.relevancy_score for r in self.evaluation_history) / n,
            "avg_context_precision": sum(r.context_precision_score for r in self.evaluation_history) / n,
            "avg_overall": sum(r.overall_score for r in self.evaluation_history) / n,
            "total_evaluations": n,
        }
    
    def _log_to_langfuse(self, result: EvaluationResult):
        """Log evaluation scores to Langfuse."""
        try:
            from src.observability import get_tracer
            tracer = get_tracer()
            if tracer.enabled:
                tracer.log_span(
                    name="rag_evaluation",
                    start_time=0,
                    end_time=0,
                    input_data={"question": result.question[:200]},
                    output_data=result.to_dict(),
                    metadata={
                        "evaluation_type": "ragas",
                        "overall_score": result.overall_score,
                    },
                )
        except Exception as e:
            logger.debug(f"Failed to log evaluation to Langfuse: {e}")
    
    def clear_history(self):
        """Clear evaluation history."""
        self.evaluation_history = []


# Singleton getter
def get_evaluator() -> RAGEvaluator:
    """Get the RAG evaluator singleton."""
    return RAGEvaluator()


# Convenience function for quick evaluation
def evaluate_rag(
    question: str,
    answer: str,
    contexts: list[str],
    ground_truth: str = None,
) -> dict[str, Any]:
    """
    Quick evaluation of a RAG interaction.
    
    Args:
        question: User's question
        answer: LLM's answer
        contexts: Retrieved context documents
        ground_truth: Optional expected answer
        
    Returns:
        Dict with evaluation scores
    """
    evaluator = get_evaluator()
    result = evaluator.evaluate_single(question, answer, contexts, ground_truth)
    return result.to_dict()
