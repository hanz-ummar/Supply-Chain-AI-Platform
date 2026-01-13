"""
Supply Chain AI Platform - Sidebar Component (PostgreSQL Version)
==================================================================
Sidebar with PostgreSQL connection status, data fetch, and navigation.
"""

import streamlit as st
import pandas as pd
from typing import Callable

from src.config import settings
from src.auth.authenticator import get_current_user


def render_sidebar(
    on_file_upload: Callable[[pd.DataFrame, str], None] | None = None,
    on_analyze: Callable[[], None] | None = None,
) -> tuple[pd.DataFrame | None, bool]:
    """
    Render the application sidebar with PostgreSQL integration.
    
    Args:
        on_file_upload: Callback when data is loaded (kept for compatibility)
        on_analyze: Callback when analyze button is clicked
        
    Returns:
        Tuple of (dataframe, analyze_clicked)
    """
    with st.sidebar:
        # Logo and Title - Premium styled
        st.markdown("""
            <div style="
                text-align: center; 
                padding: 1.5rem 1rem;
                background: linear-gradient(180deg, #1e293b 0%, transparent 100%);
                border-bottom: 1px solid #334155; 
                margin-bottom: 1.5rem;
            ">
                <div style="
                    width: 60px;
                    height: 60px;
                    background: linear-gradient(135deg, #10b981 0%, #22d3ee 100%);
                    border-radius: 16px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    margin: 0 auto 0.75rem;
                    font-size: 1.75rem;
                ">🐘</div>
                <h1 style="
                    font-size: 1.25rem;
                    margin: 0 0 0.25rem;
                    background: linear-gradient(135deg, #10b981 0%, #22d3ee 100%);
                    -webkit-background-clip: text;
                    -webkit-text-fill-color: transparent;
                ">Supply Chain AI</h1>
                <p style="color: #10b981; font-size: 0.7rem; margin: 0; font-weight: 600;">
                    PostgreSQL Edition
                </p>
                <p style="color: #475569; font-size: 0.65rem; margin: 0.25rem 0 0;">
                    v{version}
                </p>
            </div>
        """.format(version=settings.app_version), unsafe_allow_html=True)
        
        # =============================================
        # DATABASE CONNECTION STATUS
        # =============================================
        st.markdown("""
            <div style="
                background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(34, 211, 238, 0.1) 100%);
                border: 1px solid rgba(16, 185, 129, 0.2);
                border-radius: 12px;
                padding: 0.75rem 1rem;
                margin-bottom: 1rem;
            ">
                <p style="
                    color: #e2e8f0; 
                    font-weight: 600; 
                    font-size: 0.85rem;
                    margin: 0;
                    display: flex;
                    align-items: center;
                    gap: 0.5rem;
                ">🗄️ Database Connection</p>
            </div>
        """, unsafe_allow_html=True)
        
        # Check PostgreSQL connection and show status
        db_status = "disconnected"
        row_count = 0
        
        try:
            from src.data.postgres_source import get_postgres_source
            pg_source = get_postgres_source()
            
            if pg_source.health_check():
                db_status = "connected"
                row_count = pg_source.get_row_count()
        except Exception as e:
            db_status = "error"
            st.error(f"DB Error: {str(e)[:50]}")
        
        # Connection status display
        if db_status == "connected":
            st.markdown(f"""
                <div style="
                    background: #1e293b;
                    border: 1px solid #10b981;
                    border-radius: 8px;
                    padding: 0.75rem;
                    margin: 0.5rem 0;
                    font-size: 0.8rem;
                ">
                    <p style="color: #10b981; margin: 0 0 0.25rem; font-weight: 600;">
                        ✅ Connected to PostgreSQL
                    </p>
                    <p style="color: #94a3b8; margin: 0;">
                        Host: {settings.postgres.host}:{settings.postgres.port}<br>
                        Database: {settings.postgres.db}<br>
                        Table: {settings.postgres.table}<br>
                        Rows: <strong style="color: #22d3ee;">{row_count:,}</strong>
                    </p>
                </div>
            """, unsafe_allow_html=True)
            
            # Show embedding sync status
            try:
                from src.data.incremental_embedder import get_incremental_embedder
                embedder = get_incremental_embedder()
                sync_status = embedder.get_sync_status()
                
                embedded = sync_status["total_embedded"]
                pending = sync_status["pending_rows"]
                is_synced = sync_status["is_synced"]
                
                if is_synced:
                    sync_color = "#10b981"  # Green
                    sync_icon = "✅"
                    sync_text = "Fully Synced"
                elif embedded > 0:
                    sync_color = "#f59e0b"  # Orange
                    sync_icon = "⚠️"
                    sync_text = f"{pending:,} new rows pending"
                else:
                    sync_color = "#ef4444"  # Red
                    sync_icon = "🔄"
                    sync_text = "Not embedded yet"
                
                st.markdown(f"""
                    <div style="
                        background: #1e293b;
                        border: 1px solid {sync_color};
                        border-radius: 8px;
                        padding: 0.5rem 0.75rem;
                        margin: 0.5rem 0;
                        font-size: 0.75rem;
                    ">
                        <p style="color: {sync_color}; margin: 0; font-weight: 600;">
                            {sync_icon} Embeddings: {sync_text}
                        </p>
                        <p style="color: #64748b; margin: 0.25rem 0 0; font-size: 0.7rem;">
                            Embedded: {embedded:,} | Pending: {pending:,}
                        </p>
                    </div>
                """, unsafe_allow_html=True)
            except Exception:
                pass  # Don't show sync status if error
        else:
            st.markdown("""
                <div style="
                    background: #1e293b;
                    border: 1px solid #ef4444;
                    border-radius: 8px;
                    padding: 0.75rem;
                    margin: 0.5rem 0;
                ">
                    <p style="color: #ef4444; margin: 0; font-weight: 600;">
                        ❌ Database Not Connected
                    </p>
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # =============================================
        # FETCH DATA SECTION
        # =============================================
        st.markdown("""
            <div style="
                background: linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(139, 92, 246, 0.1) 100%);
                border: 1px solid rgba(99, 102, 241, 0.2);
                border-radius: 12px;
                padding: 0.75rem 1rem;
                margin-bottom: 1rem;
            ">
                <p style="
                    color: #e2e8f0; 
                    font-weight: 600; 
                    font-size: 0.85rem;
                    margin: 0;
                ">📥 Load Data</p>
            </div>
        """, unsafe_allow_html=True)
        
        df = None
        
        # Check if data is already loaded in session state
        if "dataframe" in st.session_state and st.session_state["dataframe"] is not None:
            df = st.session_state["dataframe"]
            st.markdown(f"""
                <div style="
                    background: #1e293b;
                    border: 1px solid #22d3ee;
                    border-radius: 8px;
                    padding: 0.75rem;
                    margin: 0.5rem 0;
                ">
                    <p style="color: #22d3ee; margin: 0 0 0.25rem; font-weight: 600;">
                        📊 Data Loaded
                    </p>
                    <p style="color: #94a3b8; margin: 0; font-size: 0.8rem;">
                        Rows: {len(df):,}<br>
                        Columns: {len(df.columns)}
                    </p>
                </div>
            """, unsafe_allow_html=True)
        
        # Fetch from Database button
        if db_status == "connected":
            if st.button("🐘 Fetch from PostgreSQL", key="sidebar_fetch_db", use_container_width=True, type="secondary"):
                with st.spinner("Fetching data from database..."):
                    try:
                        pg_source = get_postgres_source()
                        df = pg_source.get_all_data()
                        
                        # Store in session state
                        st.session_state["dataframe"] = df
                        st.session_state["file_name"] = f"PostgreSQL: {settings.postgres.table}"
                        st.session_state["file_from_storage"] = False
                        st.session_state["skip_embedding"] = False
                        
                        if on_file_upload:
                            on_file_upload(df, settings.postgres.table)
                        
                        st.success(f"✅ Loaded {len(df):,} rows from PostgreSQL!")
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"Failed to fetch data: {e}")
        
        # =============================================
        # ANALYZE BUTTON
        # =============================================
        analyze_clicked = False
        if df is not None or st.session_state.get("dataframe") is not None:
            st.markdown("---")
            
            # Check user permissions
            current_user = get_current_user()
            can_analyze = current_user and current_user.can_run_analysis()
            
            # Analysis controls in a styled box
            st.markdown("""
                <div style="
                    background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
                    border: 1px solid #334155;
                    border-radius: 12px;
                    padding: 1rem;
                    margin-bottom: 1rem;
                ">
                    <p style="color: #f8fafc; font-weight: 600; margin: 0 0 0.5rem; font-size: 0.9rem;">
                        🎯 Ready to Analyze
                    </p>
                    <p style="color: #94a3b8; margin: 0; font-size: 0.75rem;">
                        Run AI agents to generate insights
                    </p>
                </div>
            """, unsafe_allow_html=True)
            
            skip_info = ""
            if st.session_state.get("skip_embedding"):
                skip_info = " ⚡"
                st.markdown("""
                    <p style="color: #22d3ee; font-size: 0.75rem; margin: 0 0 0.5rem;">
                        ⚡ Using cached embeddings (faster!)
                    </p>
                """, unsafe_allow_html=True)
            
            # Only Admin/Manager can run analysis
            if can_analyze:
                analyze_clicked = st.button(
                    f"🚀 Run Analysis{skip_info}",
                    type="primary",
                    key="sidebar_run_analysis_btn",
                    use_container_width=True,
                    help="Run all AI agents to analyze the data",
                )
                
                if analyze_clicked and on_analyze:
                    on_analyze()
            else:
                st.markdown("""
                    <div style="
                        background: #1e293b;
                        border: 1px solid #f59e0b;
                        border-radius: 8px;
                        padding: 0.75rem;
                        margin: 0.5rem 0;
                    ">
                        <p style="color: #f59e0b; margin: 0; font-size: 0.8rem;">
                            🔒 Viewer Role: Analysis requires Manager or Admin access
                        </p>
                    </div>
                """, unsafe_allow_html=True)
            
            # Clear Screen Button
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🔄 Clear Screen", key="sidebar_clear_screen_btn", use_container_width=True, help="Clear output results to start fresh"):
                # Clear only the output-related session state, not the file/embedding data
                keys_to_clear = [
                    "agent_results",
                    "analysis_complete",
                    "analysis_status",
                    "data_processor",
                ]
                for key in keys_to_clear:
                    if key in st.session_state:
                        del st.session_state[key]
                st.success("Screen cleared! Ready for new analysis.")
                st.rerun()
        
        
        # =============================================
        # AI CHAT SECTION
        # =============================================
        st.markdown("---")
        st.markdown("""
            <div style="
                background: linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(139, 92, 246, 0.1) 100%);
                border: 1px solid rgba(99, 102, 241, 0.2);
                border-radius: 12px;
                padding: 0.75rem 1rem;
                margin-bottom: 0.5rem;
            ">
                <p style="
                    color: #e2e8f0; 
                    font-weight: 600; 
                    font-size: 0.85rem;
                    margin: 0;
                    display: flex;
                    align-items: center;
                    gap: 0.5rem;
                ">🤖 AI Assistant</p>
            </div>
        """, unsafe_allow_html=True)
        
        # Check if user can use chat
        current_user = get_current_user()
        can_use_chat = current_user and current_user.can_use_chat()
        
        if not can_use_chat:
            st.markdown("""
                <div style="
                    background: #1e293b;
                    border: 1px solid #f59e0b;
                    border-radius: 8px;
                    padding: 0.75rem;
                    margin: 0.5rem 0;
                ">
                    <p style="color: #f59e0b; margin: 0; font-size: 0.8rem;">
                        🔒 Viewer Role: AI Chat requires Manager or Admin access
                    </p>
                </div>
            """, unsafe_allow_html=True)
        else:
            # Initialize chat history
            if "sidebar_chat_history" not in st.session_state:
                st.session_state.sidebar_chat_history = []
            
            # Chat container with scrollable height
            chat_container = st.container(height=250)
            
            with chat_container:
                if not st.session_state.sidebar_chat_history:
                    st.markdown("""
                        <div style="text-align: center; color: #94a3b8; padding: 1rem; font-size: 0.8rem;">
                            💬 Ask me about your data!
                        </div>
                    """, unsafe_allow_html=True)
                else:
                    # Use native Streamlit chat messages for full display
                    for msg in st.session_state.sidebar_chat_history:
                        with st.chat_message(msg["role"]):
                            # Escape $ to prevent LaTeX rendering
                            content = msg["content"].replace('$', '\\$')
                            st.markdown(content, unsafe_allow_html=False)
            
            # Create a placeholder for the latest response
            response_placeholder = st.empty()
            
            # Chat input - process synchronously to avoid tab reset
            chat_input = st.chat_input("Ask about your data...", key="sidebar_chat_input")
            
            if chat_input:
                # Add user message to history
                st.session_state.sidebar_chat_history.append({
                    "role": "user",
                    "content": chat_input
                })
                
                # Show the user message in the response placeholder immediately
                with response_placeholder.container():
                    with st.chat_message("user"):
                        st.markdown(chat_input)
                    with st.chat_message("assistant"):
                        with st.spinner("🤔 Thinking..."):
                            try:
                                from src.agents.chat_agent import get_chat_agent
                                import re
                                
                                # Get context from session state
                                processor = st.session_state.get("data_processor")
                                agent_results = st.session_state.get("agent_results", {})
                                data_context = {}
                                if processor:
                                    # Merge overview and logistics to give ChatAgent full visibility
                                    data_context.update(processor.get_overview_stats())
                                    data_context.update(processor.get_logistics_data())
                                
                                chat_agent = get_chat_agent()
                                response = chat_agent.chat(
                                    user_message=chat_input,
                                    data_context=data_context,
                                    agent_results=agent_results,
                                    conversation_history=st.session_state.sidebar_chat_history[:-1],
                                )
                                
                                # Escape $ signs to prevent LaTeX rendering in Streamlit
                                response = response.replace('$', '\\$')
                                
                            except Exception as e:
                                response = f"Error: {str(e)}"
                        
                        # Display the response (replaces spinner)
                        st.markdown(response)
                
                # Add assistant response to history for persistence
                st.session_state.sidebar_chat_history.append({
                    "role": "assistant",
                    "content": response
                })
                
                # Store last Q&A for feedback
                st.session_state["last_chat_question"] = chat_input
                st.session_state["last_chat_response"] = response
                st.session_state["show_feedback_buttons"] = True
                # Note: No st.rerun() - tabs stay in place!
            
            # Show feedback buttons for last response
            if st.session_state.get("show_feedback_buttons") and st.session_state.sidebar_chat_history:
                st.markdown("""
                    <p style="color: #94a3b8; font-size: 0.75rem; margin: 0.5rem 0 0.25rem;">
                        Was this response helpful?
                    </p>
                """, unsafe_allow_html=True)
                
                col_up, col_down = st.columns(2)
                
                with col_up:
                    if st.button("👍", key="feedback_positive", use_container_width=True, help="Good answer"):
                        try:
                            from src.feedback.feedback_manager import save_feedback
                            current_user = get_current_user()
                            user_role = current_user.role.value if current_user else "unknown"
                            
                            save_feedback(
                                user_question=st.session_state.get("last_chat_question", ""),
                                ai_response=st.session_state.get("last_chat_response", ""),
                                feedback_type="positive",
                                user_role=user_role
                            )
                            st.session_state["show_feedback_buttons"] = False
                            st.toast("👍 Thanks for your feedback!", icon="✅")
                        except Exception as e:
                            st.error(f"Failed to save feedback: {e}")
                
                with col_down:
                    if st.button("👎", key="feedback_negative", use_container_width=True, help="Bad answer"):
                        try:
                            from src.feedback.feedback_manager import save_feedback
                            current_user = get_current_user()
                            user_role = current_user.role.value if current_user else "unknown"
                            
                            save_feedback(
                                user_question=st.session_state.get("last_chat_question", ""),
                                ai_response=st.session_state.get("last_chat_response", ""),
                                feedback_type="negative",
                                user_role=user_role
                            )
                            st.session_state["show_feedback_buttons"] = False
                            st.toast("👎 Thanks! We'll improve this.", icon="📝")
                        except Exception as e:
                            st.error(f"Failed to save feedback: {e}")
            
            # Clear chat button
            if st.session_state.sidebar_chat_history:
                if st.button("🗑️ Clear Chat", key="sidebar_clear_chat", use_container_width=True):
                    st.session_state.sidebar_chat_history = []
                    st.session_state["show_feedback_buttons"] = False
                    st.rerun()
        
        # =============================================
        # FOOTER - Clean and Professional
        # =============================================
        st.markdown("""
            <div style="
                margin-top: 1rem;
                padding: 1rem;
                background: linear-gradient(180deg, transparent 0%, #1e293b 100%);
                border-top: 1px solid #334155;
                text-align: center;
            ">
                <p style="
                    color: #10b981; 
                    font-size: 0.7rem; 
                    margin: 0 0 0.25rem;
                    font-weight: 600;
                ">
                    🐘 PostgreSQL Edition
                </p>
                <p style="color: #475569; font-size: 0.65rem; margin: 0;">
                    LlamaIndex • LangGraph • Ollama
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        return df, analyze_clicked
