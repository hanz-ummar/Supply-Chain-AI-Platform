"""
Supply Chain AI Platform - Main Application
============================================
Streamlit entry point for the Supply Chain Intelligence Platform.
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import streamlit as st
import pandas as pd

from ui.theme import CUSTOM_CSS, PAGE_CONFIG
from ui.components.sidebar import render_sidebar
from ui.components.widgets import (
    render_header,
    render_empty_state,
    render_success_message,
    render_error_message,
    render_loading_spinner,
)
from ui.tabs.dashboard_tab import render_dashboard_tab
from ui.tabs.summary_tab import render_summary_tab
from ui.tabs.analysis_tabs import render_analysis_tab

from src.config import settings
from src.data.data_generator import generate_supply_chain_data
from src.data.schema_validator import validate_csv
from src.data.data_processor import DataProcessor
from src.utils.helpers import logger
from src.auth.authenticator import check_authentication, render_user_info_sidebar, get_current_user

# Path to demo video
DEMO_VIDEO_PATH = Path(__file__).parent.parent / "media" / "Supply_Chain_Intelligence.mp4"


# Page configuration
st.set_page_config(**PAGE_CONFIG)

# Apply custom CSS
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Startup log message (visible in terminal)
logger.info("=" * 60)
logger.info("SUPPLY CHAIN AI PLATFORM - Application Started")
logger.info(f"Version: {settings.app_version}")
logger.info("=" * 60)


def initialize_session_state():
    """Initialize session state variables."""
    defaults = {
        "dataframe": None,
        "file_name": "",
        "file_content": None,
        "file_hash": None,
        "is_validated": False,
        "validation_errors": [],
        "data_processor": None,
        "agent_results": {},
        "analysis_complete": False,
        "analysis_status": {},
        "use_sample_data": False,
        "skip_embedding": False,
        "file_from_storage": False,
        "llm_warmed_up": False,  # Track if LLM has been warmed up
    }
    
    for key, default in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default


def warmup_llm():
    """
    Warm up the LLM by sending a small request.
    This loads the model into GPU/RAM memory for faster subsequent calls.
    """
    if st.session_state.get("llm_warmed_up"):
        return  # Already warmed up
    
    try:
        import threading
        
        def _warmup_task():
            try:
                from llama_index.llms.ollama import Ollama
                from src.config import settings
                
                llm = Ollama(
                    model=settings.ollama.llm_model,
                    base_url=settings.ollama.base_url,
                    request_timeout=30.0,
                )
                # Small warmup request
                _ = llm.complete("Say 'ready' in one word.")
                st.session_state["llm_warmed_up"] = True
                logger.info("LLM warmup completed - model loaded into memory")
            except Exception as e:
                logger.warning(f"LLM warmup failed (non-critical): {e}")
        
        # Run warmup in background thread so it doesn't block UI
        warmup_thread = threading.Thread(target=_warmup_task, daemon=True)
        warmup_thread.start()
        
        # Show brief warmup message
        st.toast("🔥 Warming up AI model for faster analysis...", icon="⚡")
        
    except Exception as e:
        logger.warning(f"LLM warmup skipped: {e}")


def render_demo_video():
    """Render the project demo video section on the landing page."""
    if DEMO_VIDEO_PATH.exists():
        st.markdown("---")
        
        with st.expander("🎬 Watch the Project Demo", expanded=False):
            st.markdown("""
            <div style="background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); 
                        padding: 1.5rem; border-radius: 12px; margin-bottom: 1rem;
                        border: 1px solid rgba(99, 102, 241, 0.3);">
                <h3 style="color: #818cf8; margin: 0 0 0.5rem 0;">
                    📽️ Supply Chain Intelligence Platform - Demo
                </h3>
                <p style="color: #a5b4fc; margin: 0; font-size: 0.95rem;">
                    Learn how this AI-powered platform transforms your supply chain data into actionable insights.
                    This 6-minute video covers all features, from data upload to AI-driven recommendations.
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            # Video player
            st.video(str(DEMO_VIDEO_PATH))
            
            st.markdown("""
            <div style="margin-top: 1rem; padding: 1rem; background: rgba(99, 102, 241, 0.1); 
                        border-radius: 8px; border-left: 4px solid #6366f1;">
                <p style="color: #c7d2fe; margin: 0; font-size: 0.9rem;">
                    <strong>💡 Tip:</strong> You can watch this demo while your data analysis is being processed.
                </p>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")


def load_sample_data():
    """Load sample data for demonstration."""
    with st.spinner("Generating sample data (5000 rows)..."):
        df = generate_supply_chain_data(5000)
        st.session_state["dataframe"] = df
        st.session_state["file_name"] = "sample_data.csv"
        st.session_state["use_sample_data"] = False
        st.session_state["skip_embedding"] = False
        
        # Create file content for tracking
        import io
        buffer = io.BytesIO()
        df.to_csv(buffer, index=False)
        st.session_state["file_content"] = buffer.getvalue()
        
        return df


def handle_file_upload(df: pd.DataFrame, file_name: str):
    """Handle uploaded file, only resetting if it's actually a new file."""
    # 🔒 PERMANENT FIX: prevent vanishing results during chat
    current_file = st.session_state.get("file_name")
    
    # If analysis is already complete and file hasn't changed, DO NOT TOUCH session state.
    if st.session_state.get("analysis_complete") and current_file == file_name:
        return
        
    # Only reset if we transition from no-file to file, or if file name actually changed
    if current_file != file_name:
        st.session_state["dataframe"] = df
        st.session_state["file_name"] = file_name
        st.session_state["is_validated"] = False
        st.session_state["analysis_complete"] = False
        
        # Clear previous results ONLY for a brand new file
        st.session_state["agent_results"] = {}
        st.session_state["data_processor"] = None
        st.session_state["validation_errors"] = []
    

def run_analysis():
    """Run the complete analysis pipeline."""
    import time
    start_time = time.time()  # Start timing
    
    # Explicit log to verify logging works
    logger.info("=" * 50)
    logger.info("ANALYSIS STARTED")
    logger.info("=" * 50)
    
    df = st.session_state.get("dataframe")
    file_name = st.session_state.get("file_name", "data.csv")
    file_content = st.session_state.get("file_content")
    skip_embedding = st.session_state.get("skip_embedding", False)
    
    if df is None:
        render_error_message("No data loaded. Please upload a CSV file first.")
        return
    
    # Update status
    st.session_state["analysis_status"] = {"validation": "running"}
    
    # Step 1: Validation
    with st.spinner("Validating data schema..."):
        is_valid, errors, cleaned_df = validate_csv(df)
        
        if not is_valid:
            st.session_state["validation_errors"] = errors
            st.session_state["analysis_status"]["validation"] = "error"
            render_error_message(f"Validation failed: {', '.join(errors)}")
            return
        
        st.session_state["dataframe"] = cleaned_df
        st.session_state["is_validated"] = True
        st.session_state["analysis_status"]["validation"] = "complete"
    
    # Step 2: Data Processing
    st.session_state["analysis_status"]["processing"] = "running"
    
    with st.spinner("Processing data..."):
        processor = DataProcessor(cleaned_df)
        st.session_state["data_processor"] = processor
        st.session_state["analysis_status"]["processing"] = "complete"
    
    # Step 3: Embedding (using incremental embedder for PostgreSQL)
    # Check if Qdrant already has embeddings
    if not skip_embedding:
        try:
            from src.storage.qdrant_client import get_qdrant_client
            qdrant = get_qdrant_client()
            existing_count = qdrant.get_count()
            if existing_count >= len(cleaned_df) * 0.9:  # 90% threshold
                logger.info(f"Qdrant already has {existing_count} embeddings - skipping")
                skip_embedding = True
        except:
            pass
    
    if skip_embedding:
        st.session_state["analysis_status"]["embedding"] = "skipped"
        logger.info("Skipping embedding - using cached vectors")
    else:
        st.session_state["analysis_status"]["embedding"] = "running"
        
        try:
            with st.spinner(f"Generating embeddings (this takes ~2-3 mins per 1000 rows for {len(cleaned_df):,} rows)..."):
                from src.data.incremental_embedder import get_incremental_embedder
                
                embedder = get_incremental_embedder()
                
                # Use incremental embedding (only embeds new rows)
                result = embedder.embed_all()
                
                if result["success"]:
                    st.session_state["analysis_status"]["embedding"] = "complete"
                    logger.info(f"Embedding complete: {result.get('message', 'Success')}")
                else:
                    st.session_state["analysis_status"]["embedding"] = "partial"
                    logger.warning("Embedding was not fully successful")
                    
        except Exception as e:
            logger.warning(f"Embedding skipped: {e}")
            st.session_state["analysis_status"]["embedding"] = "skipped"

    
    # Step 4: Run Agents
    st.session_state["analysis_status"]["analysis"] = "running"
    
    with st.spinner("Running AI analysis (this may take a few minutes)..."):
        try:
            from src.orchestrator.llamaindex_tools import get_tool_registry
            
            # Set data for all agents
            tool_registry = get_tool_registry()
            all_data = processor.get_all_agent_data()
            tool_registry.set_all_data(all_data)
            
            # Run all agents
            results = tool_registry.run_all_agents()
            st.session_state["agent_results"] = results
            st.session_state["analysis_status"]["analysis"] = "complete"
            st.session_state["analysis_complete"] = True
            
            # Calculate elapsed time
            elapsed_time = time.time() - start_time
            minutes = int(elapsed_time // 60)
            seconds = int(elapsed_time % 60)
            
            # Store success message in session state for display after rerun
            st.session_state["last_success_message"] = f"Analysis completed in {minutes} minutes {seconds} secs. Navigate through tabs to view results."
            
        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            st.session_state["analysis_status"]["analysis"] = "error"
            st.session_state["last_error_message"] = f"Analysis failed: {str(e)}"
    
    # Force UI refresh to display results
    st.rerun()


def main():
    """Main application entry point."""
    initialize_session_state()
    
    # 🔐 AUTHENTICATION CHECK - Must login before accessing app
    if not check_authentication():
        return  # Login page is rendered by check_authentication()
    
    # Render user info and logout button in sidebar
    render_user_info_sidebar()
    
    # Get current user for role-based access
    current_user = get_current_user()
    
    # Warmup disabled - uncomment below if you have enough RAM (16GB+)
    # warmup_llm()
    
    # Check for sample data request
    if st.session_state.get("use_sample_data"):
        load_sample_data()
    
    # Side-effect based render (sidebar) is moved to AFTER tab definitions 
    # to ensure UI stability during blocking chat calls.
    
    # Header
    render_header()
    
    # Show demo video section if analysis not yet complete
    if not st.session_state.get("analysis_complete", False):
        render_demo_video()
    
    # Display stored messages (after analysis rerun)
    if st.session_state.get("last_success_message"):
        render_success_message(st.session_state["last_success_message"])
        del st.session_state["last_success_message"]
    if st.session_state.get("last_error_message"):
        render_error_message(st.session_state["last_error_message"])
        del st.session_state["last_error_message"]
    
    # Get data for tabs
    processor = st.session_state.get("data_processor")
    agent_results = st.session_state.get("agent_results", {})
    
    # Overview data for dashboard
    overview_data = None
    if processor:
        overview_data = processor.get_overview_stats()
    
    # Main content area with tabs (FULL WIDTH)
    tabs = st.tabs([
        "📊 Summary",
        "🏠 Dashboard",
        "📈 Forecasting",
        "📦 Inventory",
        "🏢 Suppliers",
        "🚚 Logistics",
        "🏭 Manufacturing",
        "⚠️ Risk",
        "📋 Procurement",
    ])

    # Summary Tab (NEW - First tab)
    with tabs[0]:
        render_summary_tab(overview_data, agent_results)
    
    # Dashboard Tab
    with tabs[1]:
        summary_data = agent_results.get("summary", {})
        render_dashboard_tab(overview_data, summary_data)
    
    # Forecasting Tab
    with tabs[2]:
        forecast_data = processor.get_forecast_data() if processor else None
        forecast_result = agent_results.get("forecast")
        render_analysis_tab("forecast", forecast_result, forecast_data)
    
    # Inventory Tab
    with tabs[3]:
        inventory_data = processor.get_inventory_data() if processor else None
        inventory_result = agent_results.get("inventory")
        render_analysis_tab("inventory", inventory_result, inventory_data)
    
    # Suppliers Tab
    with tabs[4]:
        supplier_data = processor.get_supplier_data() if processor else None
        supplier_result = agent_results.get("supplier")
        render_analysis_tab("supplier", supplier_result, supplier_data)
    
    # Logistics Tab
    with tabs[5]:
        logistics_data = processor.get_logistics_data() if processor else None
        logistics_result = agent_results.get("logistics")
        render_analysis_tab("logistics", logistics_result, logistics_data)
    
    # Manufacturing Tab
    with tabs[6]:
        manufacturing_data = processor.get_manufacturing_data() if processor else None
        manufacturing_result = agent_results.get("manufacturing")
        render_analysis_tab("manufacturing", manufacturing_result, manufacturing_data)
    
    # Risk Tab
    with tabs[7]:
        risk_data = processor.get_risk_data() if processor else None
        risk_result = agent_results.get("risk")
        render_analysis_tab("risk", risk_result, risk_data)
    
    # Procurement Tab
    with tabs[8]:
        procurement_data = processor.get_procurement_data() if processor else None
        procurement_result = agent_results.get("procurement")
        render_analysis_tab("procurement", procurement_result, procurement_data)

    # 🔄 SIDEBAR RENDER (Moved to end to prevent blocking main UI)
    uploaded_df, analyze_clicked = render_sidebar(
        on_file_upload=handle_file_upload,
    )

    # Handle analyze button (if triggered in this rerun)
    if analyze_clicked:
        run_analysis()


if __name__ == "__main__":
    main()
