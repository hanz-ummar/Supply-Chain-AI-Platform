"""
Supply Chain AI Platform - Langfuse Tracer
===========================================
Comprehensive LLM observability using Langfuse v3.

Provides:
- Tracing for all LLM calls (agents, chat, embeddings)
- Token usage and cost tracking
- Latency monitoring
- Error tracking
- Session grouping

Setup:
1. Create free account at https://cloud.langfuse.com
2. Add to .env:
   LANGFUSE_PUBLIC_KEY=pk-lf-...
   LANGFUSE_SECRET_KEY=sk-lf-...
   LANGFUSE_HOST=https://cloud.langfuse.com (or self-hosted)
"""

import os
import time
from typing import Any, Callable
from functools import wraps
from datetime import datetime
import uuid

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

from src.utils.helpers import logger

# Try to import langfuse, graceful fallback if not installed
LANGFUSE_AVAILABLE = False
langfuse_client = None

try:
    from langfuse import Langfuse, get_client, observe
    
    # Check if credentials are configured
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")
    host = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")
    
    if public_key and secret_key:
        # Initialize the global client
        langfuse_client = Langfuse(
            public_key=public_key,
            secret_key=secret_key,
            host=host,
        )
        LANGFUSE_AVAILABLE = True
        logger.info(f"✓ Langfuse observability enabled ({host})")
    else:
        logger.info(
            "Langfuse credentials not configured. "
            "Set LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY in .env to enable observability."
        )
except ImportError:
    logger.warning("Langfuse not installed. Run: uv add langfuse")
except Exception as e:
    logger.warning(f"Failed to initialize Langfuse: {e}")


class LangfuseTracer:
    """
    Langfuse tracer for LLM observability.
    
    Automatically tracks:
    - LLM calls (input, output, tokens, latency)
    - Agent executions
    - Embedding operations
    - RAG queries
    - Errors and exceptions
    """
    
    _instance = None
    
    def __new__(cls):
        """Singleton pattern for tracer."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize Langfuse client."""
        if self._initialized:
            return
            
        self._initialized = True
        self.enabled = LANGFUSE_AVAILABLE
        self.client = langfuse_client
        self._current_span = None
    
    def log_llm_call(
        self,
        name: str,
        model: str,
        input_messages: list[dict],
        output: str,
        start_time: float,
        end_time: float,
        metadata: dict[str, Any] = None,
        parent_trace = None,
    ):
        """
        Log an LLM call to Langfuse.
        
        Args:
            name: Name of the LLM call (e.g., "inventory_analysis")
            model: Model name (e.g., "llama3.1:8b")
            input_messages: List of input messages
            output: LLM output text
            start_time: Start timestamp
            end_time: End timestamp
            metadata: Additional metadata
            parent_trace: Parent trace object
        """
        if not self.enabled or not self.client:
            return
        
        try:
            latency_ms = (end_time - start_time) * 1000
            
            # Estimate tokens (rough: 4 chars per token)
            input_text = " ".join(m.get("content", "") for m in input_messages)
            input_tokens = len(input_text) // 4
            output_tokens = len(output) // 4
            
            # Use context manager to create a generation
            with self.client.start_as_current_observation(
                as_type="generation",
                name=name,
                model=model,
                input=input_messages,
                metadata={
                    **(metadata or {}),
                    "latency_ms": round(latency_ms, 2),
                },
            ) as generation:
                generation.update(
                    output=output,
                    usage_details={
                        "input_tokens": input_tokens,
                        "output_tokens": output_tokens,
                    }
                )
            
            logger.debug(
                f"Logged LLM call: {name} | "
                f"{input_tokens + output_tokens} tokens | "
                f"{latency_ms:.0f}ms"
            )
            
        except Exception as e:
            logger.debug(f"Failed to log LLM call: {e}")
    
    def log_span(
        self,
        name: str,
        start_time: float,
        end_time: float,
        input_data: Any = None,
        output_data: Any = None,
        metadata: dict[str, Any] = None,
        level: str = "DEFAULT",
    ):
        """
        Log a span (operation within a trace).
        
        Args:
            name: Span name
            start_time: Start timestamp
            end_time: End timestamp
            input_data: Input to the operation
            output_data: Output from the operation
            metadata: Additional metadata
            level: Log level (DEBUG, DEFAULT, WARNING, ERROR)
        """
        if not self.enabled or not self.client:
            return
        
        try:
            latency_ms = (end_time - start_time) * 1000
            
            with self.client.start_as_current_observation(
                as_type="span",
                name=name,
                input=input_data,
                metadata={
                    **(metadata or {}),
                    "latency_ms": round(latency_ms, 2),
                    "level": level,
                },
            ) as span:
                span.update(output=output_data)
            
        except Exception as e:
            logger.debug(f"Failed to log span: {e}")
    
    def log_error(
        self,
        name: str,
        error: Exception,
        metadata: dict[str, Any] = None,
    ):
        """
        Log an error to Langfuse.
        
        Args:
            name: Operation name where error occurred
            error: The exception
            metadata: Additional context
        """
        if not self.enabled or not self.client:
            return
        
        try:
            with self.client.start_as_current_observation(
                as_type="span",
                name=f"error_{name}",
                metadata={
                    **(metadata or {}),
                    "error_type": type(error).__name__,
                    "error_message": str(error),
                    "level": "ERROR",
                },
            ) as span:
                span.update(output={"error": str(error)})
        except Exception as e:
            logger.debug(f"Failed to log error: {e}")
    
    def flush(self):
        """Flush all pending traces to Langfuse."""
        if self.enabled and self.client:
            try:
                self.client.flush()
                logger.debug("Flushed traces to Langfuse")
            except Exception as e:
                logger.debug(f"Failed to flush traces: {e}")
    
    def shutdown(self):
        """Shutdown the Langfuse client."""
        if self.enabled and self.client:
            try:
                self.client.shutdown()
                logger.debug("Langfuse client shutdown")
            except Exception as e:
                logger.debug(f"Failed to shutdown Langfuse: {e}")

# Prevent Ragas Telemetry Crash
os.environ["RAGAS_DO_NOT_TRACK"] = "true"

import atexit
def _cleanup_tracer():
    """Ensure tracer is flushed on exit to prevent threading crashes."""
    try:
        if LangfuseTracer._instance:
            LangfuseTracer._instance.shutdown()
    except:
        pass

atexit.register(_cleanup_tracer)


# Singleton getter
def get_tracer() -> LangfuseTracer:
    """Get the Langfuse tracer singleton."""
    return LangfuseTracer()


# ============================================================================
# Decorator Functions for Easy Tracing
# ============================================================================

def trace_llm_call(name: str = None, model: str = None):
    """
    Decorator to trace LLM calls.
    
    Usage:
        @trace_llm_call(name="my_agent")
        def call_llm(self, system_prompt, user_prompt):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            tracer = get_tracer()
            call_name = name or func.__name__
            
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                end_time = time.time()
                
                # Try to extract prompts from args
                if len(args) >= 3:
                    system_prompt = args[1] if len(args) > 1 else ""
                    user_prompt = args[2] if len(args) > 2 else ""
                    
                    tracer.log_llm_call(
                        name=call_name,
                        model=model or "ollama",
                        input_messages=[
                            {"role": "system", "content": str(system_prompt)[:500]},
                            {"role": "user", "content": str(user_prompt)[:500]},
                        ],
                        output=str(result)[:500] if result else "",
                        start_time=start_time,
                        end_time=end_time,
                    )
                
                return result
                
            except Exception as e:
                end_time = time.time()
                tracer.log_error(call_name, e)
                raise
        
        return wrapper
    return decorator


def trace_agent(name: str = None):
    """
    Decorator to trace agent analysis.
    
    Usage:
        @trace_agent(name="inventory_agent")
        def analyze(self, data, context):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            tracer = get_tracer()
            agent_name = name or func.__name__
            
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                end_time = time.time()
                
                # Log as span
                output_summary = None
                if isinstance(result, dict):
                    output_summary = {
                        "status": result.get("status"),
                        "findings_count": len(result.get("findings", [])),
                        "recommendations_count": len(result.get("recommendations", [])),
                    }
                
                tracer.log_span(
                    name=f"agent_{agent_name}",
                    start_time=start_time,
                    end_time=end_time,
                    input_data={"data_keys": list(kwargs.get("data", {}).keys()) if "data" in kwargs else None},
                    output_data=output_summary,
                    metadata={"agent_type": agent_name},
                )
                
                return result
                
            except Exception as e:
                tracer.log_error(agent_name, e)
                raise
        
        return wrapper
    return decorator


def trace_embedding(name: str = None):
    """
    Decorator to trace embedding operations.
    
    Usage:
        @trace_embedding(name="embed_dataframe")
        def embed(self, df):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            tracer = get_tracer()
            op_name = name or func.__name__
            
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                end_time = time.time()
                
                # Log embedding stats
                metadata = {}
                if isinstance(result, dict):
                    metadata = {
                        "total_rows": result.get("total_rows"),
                        "processed": result.get("processed"),
                        "failed": result.get("failed"),
                    }
                
                tracer.log_span(
                    name=f"embedding_{op_name}",
                    start_time=start_time,
                    end_time=end_time,
                    metadata=metadata,
                )
                
                return result
                
            except Exception as e:
                tracer.log_error(op_name, e)
                raise
        
        return wrapper
    return decorator


def trace_rag_query(name: str = None):
    """
    Decorator to trace RAG queries.
    
    Usage:
        @trace_rag_query(name="chat_search")
        def search(self, query, n_results):
            ...
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            tracer = get_tracer()
            query_name = name or func.__name__
            
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                end_time = time.time()
                
                # Extract query from args
                query = args[1] if len(args) > 1 else kwargs.get("query", "")
                n_results = len(result) if isinstance(result, list) else 0
                
                tracer.log_span(
                    name=f"rag_{query_name}",
                    start_time=start_time,
                    end_time=end_time,
                    input_data={"query": str(query)[:200]},
                    output_data={"results_count": n_results},
                )
                
                return result
                
            except Exception as e:
                tracer.log_error(query_name, e)
                raise
        
        return wrapper
    return decorator


def flush_traces():
    """Convenience function to flush all pending traces."""
    get_tracer().flush()
