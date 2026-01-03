"""
Supply Chain AI Platform - LangGraph Router
============================================
Lightweight workflow coordination using LangGraph.
"""

from typing import Any, Literal, TypedDict
from enum import Enum

from langgraph.graph import StateGraph, END

from src.orchestrator.llamaindex_tools import get_tool_registry
from src.data.data_processor import DataProcessor
from src.data.embedder import get_embedding_pipeline
from src.agents.shallow.validation_agent import ValidationAgent
from src.utils.helpers import logger

import pandas as pd


class WorkflowState(TypedDict):
    """State object passed through the workflow."""
    # Input
    dataframe: pd.DataFrame | None
    file_name: str
    
    # Validation
    is_valid: bool
    validation_errors: list[str]
    validation_warnings: list[str]
    
    # Processing
    data_processor: DataProcessor | None
    embeddings_done: bool
    embedding_stats: dict[str, Any]
    
    # Analysis
    agent_results: dict[str, dict[str, Any]]
    current_step: str
    
    # Output
    final_summary: dict[str, Any]
    status: str
    error: str | None


class WorkflowStep(str, Enum):
    """Workflow step identifiers."""
    VALIDATE = "validate"
    PROCESS = "process"
    EMBED = "embed"
    ANALYZE = "analyze"
    SUMMARIZE = "summarize"
    COMPLETE = "complete"
    ERROR = "error"


def create_initial_state(df: pd.DataFrame, file_name: str = "") -> WorkflowState:
    """Create initial workflow state."""
    return WorkflowState(
        dataframe=df,
        file_name=file_name,
        is_valid=False,
        validation_errors=[],
        validation_warnings=[],
        data_processor=None,
        embeddings_done=False,
        embedding_stats={},
        agent_results={},
        current_step=WorkflowStep.VALIDATE,
        final_summary={},
        status="initialized",
        error=None,
    )


def validate_node(state: WorkflowState) -> WorkflowState:
    """Validation node - validates the input data."""
    logger.info("LangGraph: Running validation node")
    
    state["current_step"] = WorkflowStep.VALIDATE
    
    validation_agent = ValidationAgent()
    result = validation_agent.analyze({"dataframe": state["dataframe"]})
    
    state["is_valid"] = result["is_valid"]
    state["validation_errors"] = result["errors"]
    state["validation_warnings"] = result["warnings"]
    
    if result["is_valid"] and result["cleaned_dataframe"] is not None:
        state["dataframe"] = result["cleaned_dataframe"]
        state["status"] = "validated"
    else:
        state["status"] = "validation_failed"
        state["error"] = "; ".join(result["errors"])
    
    return state


def process_node(state: WorkflowState) -> WorkflowState:
    """Process node - creates DataProcessor and prepares data for agents."""
    logger.info("LangGraph: Running process node")
    
    state["current_step"] = WorkflowStep.PROCESS
    
    try:
        processor = DataProcessor(state["dataframe"])
        state["data_processor"] = processor
        state["status"] = "processed"
        
        # Pre-compute all agent data
        tool_registry = get_tool_registry()
        all_data = processor.get_all_agent_data()
        tool_registry.set_all_data(all_data)
        
    except Exception as e:
        logger.error(f"Processing failed: {e}")
        state["status"] = "processing_failed"
        state["error"] = str(e)
    
    return state


def embed_node(state: WorkflowState) -> WorkflowState:
    """Embed node - generates embeddings and stores in ChromaDB."""
    logger.info("LangGraph: Running embed node")
    
    state["current_step"] = WorkflowStep.EMBED
    
    try:
        pipeline = get_embedding_pipeline()
        
        # Check if Qdrant is accessible
        if not pipeline.qdrant.health_check():
            logger.warning("Qdrant not available, skipping embeddings")
            state["embeddings_done"] = False
            state["embedding_stats"] = {"skipped": True, "reason": "Qdrant unavailable"}
            state["status"] = "embeddings_skipped"
            return state
        
        # Clear old data before embedding new data (Prevent cross-contamination)
        logger.info("Purging old vector data to ensure analysis isolation")
        pipeline.qdrant.clear_collection()
        
        # Generate embeddings
        result = pipeline.embed_dataframe(state["dataframe"])
        
        state["embeddings_done"] = result["success"]
        state["embedding_stats"] = result
        state["status"] = "embedded" if result["success"] else "embedding_partial"
        
    except Exception as e:
        logger.warning(f"Embedding failed (non-blocking): {e}")
        state["embeddings_done"] = False
        state["embedding_stats"] = {"error": str(e)}
        state["status"] = "embeddings_skipped"
    
    return state


def analyze_node(state: WorkflowState) -> WorkflowState:
    """Analyze node - runs all deep analytical agents."""
    logger.info("LangGraph: Running analyze node")
    
    state["current_step"] = WorkflowStep.ANALYZE
    
    try:
        tool_registry = get_tool_registry()
        results = tool_registry.run_all_agents()
        
        state["agent_results"] = results
        state["status"] = "analyzed"
        
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        state["status"] = "analysis_failed"
        state["error"] = str(e)
    
    return state


def summarize_node(state: WorkflowState) -> WorkflowState:
    """Summarize node - generates executive summary."""
    logger.info("LangGraph: Running summarize node")
    
    state["current_step"] = WorkflowStep.SUMMARIZE
    
    # Summary is already in agent_results from run_all_agents
    if "summary" in state["agent_results"]:
        state["final_summary"] = state["agent_results"]["summary"]
    
    state["status"] = "complete"
    state["current_step"] = WorkflowStep.COMPLETE
    
    return state


def should_continue_after_validation(state: WorkflowState) -> str:
    """Determine next step after validation."""
    if state["is_valid"]:
        return "process"
    return "end_error"


def should_continue_after_process(state: WorkflowState) -> str:
    """Determine next step after processing."""
    if state["status"] == "processed":
        return "embed"
    return "end_error"


def should_continue_after_embed(state: WorkflowState) -> str:
    """Determine next step after embedding."""
    # Continue to analysis even if embedding failed
    return "analyze"


def should_continue_after_analyze(state: WorkflowState) -> str:
    """Determine next step after analysis."""
    if state["status"] == "analyzed":
        return "summarize"
    return "end_error"


def end_error_node(state: WorkflowState) -> WorkflowState:
    """Error termination node."""
    state["current_step"] = WorkflowStep.ERROR
    if not state["error"]:
        state["error"] = "Workflow terminated due to errors"
    return state


def build_workflow() -> StateGraph:
    """
    Build the LangGraph workflow.
    
    Returns:
        Compiled StateGraph
    """
    # Create the graph
    workflow = StateGraph(WorkflowState)
    
    # Add nodes
    workflow.add_node("validate", validate_node)
    workflow.add_node("process", process_node)
    workflow.add_node("embed", embed_node)
    workflow.add_node("analyze", analyze_node)
    workflow.add_node("summarize", summarize_node)
    workflow.add_node("end_error", end_error_node)
    
    # Set entry point
    workflow.set_entry_point("validate")
    
    # Add conditional edges
    workflow.add_conditional_edges(
        "validate",
        should_continue_after_validation,
        {
            "process": "process",
            "end_error": "end_error",
        }
    )
    
    workflow.add_conditional_edges(
        "process",
        should_continue_after_process,
        {
            "embed": "embed",
            "end_error": "end_error",
        }
    )
    
    workflow.add_conditional_edges(
        "embed",
        should_continue_after_embed,
        {
            "analyze": "analyze",
        }
    )
    
    workflow.add_conditional_edges(
        "analyze",
        should_continue_after_analyze,
        {
            "summarize": "summarize",
            "end_error": "end_error",
        }
    )
    
    # Terminal edges
    workflow.add_edge("summarize", END)
    workflow.add_edge("end_error", END)
    
    return workflow.compile()


class WorkflowOrchestrator:
    """
    Main orchestrator for running the supply chain analysis workflow.
    """
    
    def __init__(self):
        """Initialize the orchestrator."""
        self.workflow = build_workflow()
        logger.info("WorkflowOrchestrator initialized with LangGraph")
    
    def run(
        self,
        df: pd.DataFrame,
        file_name: str = "",
        progress_callback: callable = None,
    ) -> WorkflowState:
        """
        Run the complete analysis workflow.
        
        Args:
            df: Input DataFrame
            file_name: Name of the uploaded file
            progress_callback: Optional callback for progress updates
            
        Returns:
            Final workflow state
        """
        logger.info(f"Starting workflow for {file_name or 'DataFrame'}")
        
        # Create initial state
        initial_state = create_initial_state(df, file_name)
        
        # Run workflow
        try:
            final_state = self.workflow.invoke(initial_state)
            
            if progress_callback:
                progress_callback(1.0, "Complete")
            
            return final_state
            
        except Exception as e:
            logger.error(f"Workflow failed: {e}")
            initial_state["status"] = "failed"
            initial_state["error"] = str(e)
            return initial_state
    
    def get_step_status(self, state: WorkflowState) -> dict[str, Any]:
        """Get human-readable step status."""
        return {
            "current_step": state["current_step"],
            "status": state["status"],
            "is_valid": state["is_valid"],
            "embeddings_done": state["embeddings_done"],
            "agents_complete": len(state.get("agent_results", {})),
            "error": state.get("error"),
        }


# Singleton instance
_orchestrator: WorkflowOrchestrator | None = None


def get_orchestrator() -> WorkflowOrchestrator:
    """Get or create orchestrator singleton."""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = WorkflowOrchestrator()
    return _orchestrator
