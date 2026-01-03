"""
Supply Chain AI Platform - Chat Panel Component
================================================
ChatGPT-style chat interface with thinking indicator.
"""

import streamlit as st
from typing import Any


def render_chat_panel(
    data_context: dict[str, Any] | None = None,
    agent_results: dict[str, Any] | None = None,
):
    """
    Render ChatGPT-style AI chat panel.
    
    Args:
        data_context: Overview stats from data processor
        agent_results: Results from all agents
    """
    # Initialize chat history in session state
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    
    # Chat panel header
    st.markdown("""
        <div style="
            background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
            border-radius: 12px 12px 0 0;
            padding: 1rem;
            text-align: center;
            margin-bottom: 1rem;
        ">
            <span style="font-size: 1.5rem;">🤖</span>
            <h3 style="color: white; margin: 0.5rem 0 0; font-size: 1rem;">
                AI Assistant
            </h3>
            <p style="color: rgba(255,255,255,0.8); margin: 0; font-size: 0.75rem;">
                Ask me about your supply chain data
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Chat messages container
    chat_container = st.container(height=400)
    
    with chat_container:
        # Display chat history using Streamlit's native chat message
        if not st.session_state.chat_history:
            st.markdown("""
                <div style="
                    text-align: center;
                    padding: 3rem;
                    color: #94a3b8;
                ">
                    <p style="font-size: 2rem; margin-bottom: 0.5rem;">💬</p>
                    <p style="margin: 0;">How can I help you with your supply chain analysis?</p>
                    <p style="font-size: 0.75rem; margin-top: 0.5rem;">
                        Try: "What are the top selling products?" or "Show me low stock items"
                    </p>
                </div>
            """, unsafe_allow_html=True)
        else:
            for message in st.session_state.chat_history:
                with st.chat_message(message["role"]):
                    st.write(message["content"])
    
    # Quick action buttons
    st.markdown("**Quick Questions:**")
    cols = st.columns(4)
    quick_questions = [
        ("📊", "Top selling products?"),
        ("⚠️", "Low stock alerts?"),
        ("🏢", "Supplier issues?"),
        ("📋", "What to reorder?"),
    ]
    
    for i, (emoji, question) in enumerate(quick_questions):
        with cols[i]:
            if st.button(f"{emoji}", key=f"quick_{i}", help=question, use_container_width=True):
                _process_question(question, data_context, agent_results)
    
    # Chat input at the bottom
    user_input = st.chat_input("Ask about your supply chain data...")
    
    if user_input:
        _process_question(user_input, data_context, agent_results)
    
    # Clear chat button
    if st.session_state.chat_history:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()


def _process_question(
    question: str,
    data_context: dict[str, Any] | None,
    agent_results: dict[str, Any] | None,
):
    """Process a user question and get AI response."""
    import re
    
    # Add user message to history
    st.session_state.chat_history.append({
        "role": "user",
        "content": question
    })
    
    # Display user message immediately
    with st.chat_message("user"):
        st.write(question)
    
    # Display thinking indicator and get response
    with st.chat_message("assistant"):
        thinking_placeholder = st.empty()
        thinking_placeholder.markdown("⏳ *Thinking...*")
        
        try:
            from src.agents.chat_agent import get_chat_agent
            
            chat_agent = get_chat_agent()
            response = chat_agent.chat(
                user_message=question,
                data_context=data_context,
                agent_results=agent_results,
                conversation_history=st.session_state.chat_history[:-1],
            )
            
            # Clean markdown formatting - removed to allow rich text
            # response = re.sub(r'\*\*([^*]+)\*\*', r'\1', response)
            # response = re.sub(r'\*([^*]+)\*', r'\1', response)
            
            # Replace thinking with actual response
            thinking_placeholder.write(response)
            
            # Add to history
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": response
            })
            
        except Exception as e:
            error_msg = f"Sorry, I encountered an error: {str(e)}"
            thinking_placeholder.write(error_msg)
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": error_msg
            })
    
    # Rerun to update the chat container
    st.rerun()
