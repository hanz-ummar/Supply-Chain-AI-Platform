"""
Supply Chain AI Platform - Summary Tab
=======================================
Executive summary providing overview of all analyses.
"""

import streamlit as st
from typing import Any

from ui.components.widgets import (
    render_section_header,
    render_kpi_row,
    render_insight_list,
    render_recommendation_list,
    render_risk_item,
    create_gauge_chart,
)


def render_summary_tab(
    overview_data: dict[str, Any] | None,
    agent_results: dict[str, Any],
):
    """
    Render the executive summary tab.
    
    Args:
        overview_data: Overview statistics from data processor
        agent_results: Results from all agents
    """
    # Header with platform description
    st.markdown("""
        <div style="
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            border: 1px solid #334155;
            border-radius: 16px;
            padding: 2rem;
            margin-bottom: 2rem;
            text-align: center;
        ">
            <h2 style="
                background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                margin: 0 0 1rem;
            ">📊 Executive Summary</h2>
            <p style="color: #94a3b8; margin: 0 0 0.5rem; font-size: 1.1rem;">
                Hybrid AI analysis combining <strong>Prophet time-series forecasting</strong>, 
                <strong>Z-score anomaly detection</strong>, and <strong>correlation analysis</strong> 
                across 7 dimensions.
            </p>
            <p style="color: #64748b; margin: 0; font-size: 0.85rem;">
                <strong>How It Works:</strong> Your data → Statistical ML analysis → Vector embeddings → 
                RAG context retrieval → 7 AI agents → Synthesized insights (100% data-backed)
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Check if analysis has been run
    if not overview_data and not agent_results:
        st.markdown("""
            <div style="
                text-align: center;
                padding: 4rem 2rem;
                background: #1e293b;
                border: 2px dashed #334155;
                border-radius: 16px;
                margin: 2rem 0;
            ">
                <span style="font-size: 4rem;">📋</span>
                <h3 style="color: #f8fafc; margin: 1rem 0 0.5rem;">No Analysis Yet</h3>
                <p style="color: #94a3b8;">
                    Upload a CSV file and click "Run Analysis" to generate your executive summary.
                </p>
            </div>
        """, unsafe_allow_html=True)
        return
    
    # Get summary data
    summary = agent_results.get("summary", {})
    
    # =========================================
    # SECTION 1: Health Score & Quick Stats
    # =========================================
    col1, col2 = st.columns([1, 2])
    
    with col1:
        # Supply Chain Health Score
        health_score = _calculate_health_score(overview_data, agent_results)
        fig = create_gauge_chart(
            value=health_score,
            title="Supply Chain Health",
            max_value=100,
            thresholds={"danger": 40, "warning": 70, "success": 100}
        )
        st.plotly_chart(fig, width='stretch')
    
    with col2:
        # Quick Stats - Custom cards with proper formatting
        if overview_data:
            total_revenue = overview_data.get("total_revenue", 0)
            total_products = overview_data.get("total_rows", 0)
            total_suppliers = overview_data.get("unique_suppliers", 0)
            defect_rate = overview_data.get("avg_defect_rate", 0)
            
            # Format values
            if total_revenue >= 1_000_000_000:
                revenue_str = f"${total_revenue/1_000_000_000:.2f}B"
            elif total_revenue >= 1_000_000:
                revenue_str = f"${total_revenue/1_000_000:.2f}M"
            else:
                revenue_str = f"${total_revenue:,.0f}"
            
            if total_products >= 1000:
                products_str = f"{total_products/1000:.1f}K"
            else:
                products_str = f"{total_products:,}"
            
            # Display as 4 columns
            metric_cols = st.columns(4)
            
            with metric_cols[0]:
                st.metric("💰 Revenue", revenue_str)
            
            with metric_cols[1]:
                st.metric("📦 Products", products_str)
            
            with metric_cols[2]:
                st.metric("🏢 Suppliers", str(total_suppliers))
            
            with metric_cols[3]:
                st.metric("⚠️ Defects", f"{defect_rate:.2f}%")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # =========================================
    # SECTION 2: Critical Alerts
    # =========================================
    render_section_header("🚨 Critical Alerts", icon="", description="Issues requiring immediate attention")
    
    alerts = _extract_critical_alerts(agent_results, overview_data)
    
    if alerts:
        cols = st.columns(min(len(alerts), 3))
        for i, alert in enumerate(alerts[:3]):
            with cols[i]:
                st.markdown(f"""
                    <div style="
                        background: rgba(239, 68, 68, 0.1);
                        border: 1px solid #ef4444;
                        border-radius: 12px;
                        padding: 1rem;
                        height: 100%;
                    ">
                        <p style="color: #ef4444; font-weight: 600; margin: 0 0 0.5rem;">
                            ⚠️ {alert['category']}
                        </p>
                        <p style="color: #f8fafc; margin: 0; font-size: 0.9rem;">
                            {alert['message']}
                        </p>
                    </div>
                """, unsafe_allow_html=True)
    else:
        st.success("✅ No critical alerts - supply chain is operating normally!")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # =========================================
    # SECTION 3: Agent Analysis Status
    # =========================================
    render_section_header("📊 Analysis Overview", icon="", description="Status of each analytical dimension")
    
    agent_status = _get_agent_status(agent_results)
    
    cols = st.columns(4)
    for i, (agent_name, status) in enumerate(agent_status.items()):
        with cols[i % 4]:
            icon = status["icon"]
            color = "#10b981" if status["complete"] else "#64748b"
            finding_count = status["findings"]
            
            st.markdown(f"""
                <div style="
                    background: #1e293b;
                    border: 1px solid #334155;
                    border-radius: 12px;
                    padding: 1rem;
                    text-align: center;
                    margin-bottom: 1rem;
                ">
                    <span style="font-size: 1.5rem;">{icon}</span>
                    <p style="color: #f8fafc; font-weight: 600; margin: 0.5rem 0 0.25rem; font-size: 0.85rem;">
                        {agent_name}
                    </p>
                    <p style="color: {color}; margin: 0; font-size: 0.75rem;">
                    {'✓ Complete' if agent_name == 'Summary' and status['complete'] else ('✓ ' + str(finding_count) + ' insights' if status['complete'] else 'Pending')}
                    </p>
                </div>
            """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # =========================================
    # SECTION 4: Key Insights & Recommendations
    # =========================================
    col1, col2 = st.columns(2)
    
    with col1:
        render_section_header("💡 Top Insights", icon="", description="Key findings across all analyses")
        
        insights = _extract_top_insights(agent_results)
        if insights:
            render_insight_list(insights[:10])
        else:
            st.info("Run analysis to generate insights")
    
    with col2:
        render_section_header("🎯 Priority Actions", icon="", description="Recommended next steps")
        
        recommendations = _extract_priority_actions(agent_results)
        if recommendations:
            render_recommendation_list(recommendations[:10])
        else:
            st.info("Run analysis to generate recommendations")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # =========================================
    # SECTION 5: Summary Narrative
    # =========================================
    if summary and summary.get("executive_summary"):
        render_section_header("📝 Executive Narrative", icon="", description="AI-generated summary of findings")
        
        # Format the narrative text nicely
        narrative_text = summary.get('executive_summary', '')
        formatted_narrative = _format_executive_narrative(narrative_text)
        
        st.markdown(f"""
            <div style="
                background: #1e293b;
                border: 1px solid #334155;
                border-radius: 12px;
                padding: 1.5rem;
            ">
                {formatted_narrative}
            </div>
        """, unsafe_allow_html=True)
    
    # =========================================
    # SECTION 6: Export Report
    # =========================================
    st.markdown("<br>", unsafe_allow_html=True)
    
    if agent_results:
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Styled container for export section
        st.markdown("""
            <div style="
                background: #1e293b;
                border: 1px solid #334155;
                border-radius: 12px;
                padding: 1.5rem;
                text-align: center;
                margin-top: 1rem;
            ">
                <h3 style="color: #f8fafc; margin: 0 0 0.5rem; font-size: 1.1rem;">📥 Export Report</h3>
                <p style="color: #94a3b8; font-size: 0.9rem; margin: 0 0 1.5rem;">
                    Download a comprehensive professional PDF report of this analysis.
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        # Center the buttons using columns
        # Use a 5-column layout to center the middle one (1-1-2-1-1) or similar
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            # If PDF is ready, show download button primarily
            if st.session_state.get('pdf_ready', False) and st.session_state.get('pdf_report'):
                from datetime import datetime
                filename = f"supply_chain_report_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
                
                # Download Button
                st.download_button(
                    label="⬇️ Download PDF Report",
                    data=st.session_state['pdf_report'],
                    file_name=filename,
                    mime="application/pdf",
                    use_container_width=True,
                    type="primary"
                )
                
                # Option to regenerate (smaller, secondary button below)
                st.markdown("<div style='height: 0.5rem'></div>", unsafe_allow_html=True)
                if st.button("🔄 Regenerate Report", use_container_width=True):
                     st.session_state['pdf_ready'] = False
                     st.rerun()
            
            else:
                # Generate Button
                if st.button("📄 Generate PDF Report", type="primary", use_container_width=True):
                    with st.spinner("Generating professional PDF report... (this takes ~5s)"):
                        try:
                            from src.reports.pdf_generator import generate_executive_report
                            
                            # Prepare analysis results for PDF
                            pdf_data = {
                                "summary": agent_results.get("summary", {}),
                                "inventory": agent_results.get("inventory", {}),
                                "supplier": agent_results.get("supplier", {}),
                                "logistics": agent_results.get("logistics", {}),
                                "manufacturing": agent_results.get("manufacturing", {}),
                                "risk": agent_results.get("risk", {}),
                                "procurement": agent_results.get("procurement", {}),
                                "forecast": agent_results.get("forecast", {}),
                            }
                            
                            # Generate PDF bytes
                            pdf_bytes = generate_executive_report(pdf_data)
                            
                            # Store in session state for download
                            st.session_state['pdf_report'] = pdf_bytes
                            st.session_state['pdf_ready'] = True
                            st.rerun()
                            
                        except Exception as e:
                            st.error(f"Error generating PDF: {str(e)}")


def _format_executive_narrative(text: str) -> str:
    """Format the executive narrative with proper sections and bullet points."""
    import re
    
    if not text:
        return '<p style="color: #e2e8f0;">Analysis summary will appear here after running the analysis.</p>'
    
    text = text.strip()
    html_parts = []
    
    # Find section boundaries
    findings_start = -1
    actions_start = -1
    risks_start = -1
    
    for marker in ["Top 5 Critical", "Critical Findings"]:
        idx = text.find(marker)
        if idx > 0 and (findings_start < 0 or idx < findings_start):
            findings_start = idx
    
    for marker in ["Top 10 Priority", "Priority Actions"]:
        idx = text.find(marker)
        if idx > 0 and (actions_start < 0 or idx < actions_start):
            actions_start = idx
    
    for marker in ["Key Risks to Monitor", "Key Risks"]:
        idx = text.find(marker)
        if idx > 0 and (risks_start < 0 or idx < risks_start):
            risks_start = idx
    
    # Extract intro (everything before sections)
    first_section = len(text)
    for start in [findings_start, actions_start, risks_start]:
        if start > 0 and start < first_section:
            first_section = start
    
    intro = text[:first_section].strip() if first_section > 0 else text[:600]
    # Clean intro text
    intro = intro.replace("**", "").replace("###", "").replace("####", "").strip()
    
    # Add intro
    if intro:
        html_parts.append(f'<p style="color: #e2e8f0; line-height: 1.8; margin: 0 0 1.5rem 0;">{intro}</p>')
    
    # Extract and format Critical Findings
    if findings_start > 0:
        end = actions_start if actions_start > findings_start else (risks_start if risks_start > findings_start else len(text))
        section_text = text[findings_start:end]
        items = _parse_numbered_list(section_text)
        if items:
            html_parts.append(_build_section_html("🔴 Critical Findings", items, "#ef4444"))
    
    # Extract and format Priority Actions
    if actions_start > 0:
        end = risks_start if risks_start > actions_start else len(text)
        section_text = text[actions_start:end]
        items = _parse_numbered_list(section_text)
        if items:
            html_parts.append(_build_section_html("🎯 Priority Actions", items, "#6366f1"))
    
    # Extract and format Key Risks
    if risks_start > 0:
        section_text = text[risks_start:]
        # Find end of risks section (usually at "By prioritizing" or similar)
        end_markers = ["By prioritizing", "These findings", "This analysis"]
        for marker in end_markers:
            idx = section_text.find(marker)
            if idx > 0:
                section_text = section_text[:idx]
                break
        items = _parse_numbered_list(section_text)
        if items:
            html_parts.append(_build_section_html("⚠️ Key Risks to Monitor", items, "#f59e0b"))
    
    # If no sections found, just return formatted paragraph
    if len(html_parts) <= 1:
        # Clean narrative text
        formatted = text.replace("**", "").replace("###", "").replace("####", "").strip()
        # Remove redundant bullets like "• *" or "• 1."
        formatted = re.sub(r'•\s+\*', '•', formatted)
        formatted = re.sub(r'•\s+\d+\.', '•', formatted)
        formatted = re.sub(r'\d+\.\s+', '• ', formatted)
        formatted = formatted.replace("\n*", "\n•")
        # Clean multiple consecutive bullets
        formatted = re.sub(r'•\s*•', '•', formatted)
        formatted = formatted.replace('\n', '<br>')
        return f'<p style="color: #e2e8f0; line-height: 1.8; font-size: 1.05rem;">{formatted}</p>'
    
    return ''.join(html_parts)


def _parse_numbered_list(text: str) -> list[str]:
    """Parse numbered list items from text."""
    import re
    items = []
    # Match patterns like "1. Item text" or "1) Item text"
    matches = re.findall(r'\d+[\.\)]\s*([^\d\n][^\n]*?)(?=\s*\d+[\.\)]|\s*$)', text, re.DOTALL)
    for match in matches:
        item = match.strip()
        # Clean up the item - strip markdown bolding and normalized whitespace
        item = item.replace("**", "").strip()
        item = re.sub(r'\s+', ' ', item)
        if len(item) > 15 and len(item) < 300:
            items.append(item)
    return items[:5]  # Max 5 items


def _build_section_html(title: str, items: list[str], color: str) -> str:
    """Build HTML for a section with title and bullet points."""
    if not items:
        return ""
    
    items_html = ""
    for item in items:
        items_html += f'<li style="margin-bottom: 0.5rem; color: #cbd5e1;">{item}</li>'
    
    return f'''<div style="margin: 1.5rem 0;">
<p style="color: {color}; font-weight: 600; font-size: 0.9rem; margin: 0 0 0.75rem 0;">{title}</p>
<ul style="margin: 0; padding-left: 1.5rem; list-style-type: disc;">{items_html}</ul>
</div>'''


def _calculate_health_score(
    overview_data: dict[str, Any] | None,
    agent_results: dict[str, Any],
) -> float:
    """Calculate overall supply chain health score (0-100)."""
    if not overview_data:
        return 50.0
    
    score = 70.0  # Base score
    
    # Adjust based on defect rate
    defect_rate = overview_data.get("avg_defect_rate", 1.0)
    if defect_rate < 0.5:
        score += 10
    elif defect_rate > 1.5:
        score -= 15
    
    # Adjust based on in-stock rate
    in_stock_rate = overview_data.get("in_stock_rate", 0.5)
    if in_stock_rate > 0.8:
        score += 10
    elif in_stock_rate < 0.5:
        score -= 15
    
    # Adjust based on number of findings (more issues = lower score)
    total_findings = sum(
        len(result.get("findings", [])) 
        for result in agent_results.values() 
        if isinstance(result, dict)
    )
    if total_findings > 20:
        score -= 5
    
    return max(0, min(100, score))


def _extract_critical_alerts(
    agent_results: dict[str, Any],
    overview_data: dict[str, Any] | None,
) -> list[dict]:
    """Extract critical alerts from all agent results."""
    alerts = []
    
    # Check for high-priority risks
    risk_result = agent_results.get("risk", {})
    if risk_result:
        high_risks = risk_result.get("risk_summary", {}).get("high", [])
        for risk in high_risks[:2]:
            # Show complete risk message (extended limit)
            if len(risk) > 150:
                # Find last complete sentence within limit
                last_period = risk.rfind('.', 0, 150)
                if last_period > 40:
                    message = risk[:last_period + 1]
                else:
                    # Find last space to avoid cutting mid-word
                    last_space = risk.rfind(' ', 0, 150)
                    message = risk[:last_space] + "..." if last_space > 50 else risk[:150] + "..."
            else:
                message = risk
            alerts.append({"category": "Risk Alert", "message": message})
    
    # Check inventory issues
    if overview_data:
        in_stock_rate = overview_data.get("in_stock_rate", 1.0)
        if in_stock_rate < 0.6:
            alerts.append({
                "category": "Inventory",
                "message": f"Only {in_stock_rate*100:.0f}% of products in stock - replenishment needed"
            })
    
    # Check supplier issues - only show actual problem alerts, not positive findings
    supplier_result = agent_results.get("supplier", {})
    if supplier_result and supplier_result.get("findings"):
        for finding in supplier_result["findings"][:5]:  # Check more findings
            finding_lower = finding.lower()
            
            # Skip if contains transitional phrases (usually comparative/context statements)
            if any(phrase in finding_lower for phrase in ["on the other hand", "in contrast", "meanwhile", "however,"]):
                continue
            
            # Only show if it's about quality issues or risks
            has_issue_word = any(word in finding_lower for word in ["issue", "problem", "risk", "defect", "high defect", "struggle", "concern"])
            # Exclude positive findings
            is_positive = any(word in finding_lower for word in [
                "top-performing", "exceptional", "excellent", "best", "success", "outperform", "excel",
                "high-quality", "reliable", "consistently delivered", "low defect", "most reliable",
                "has demonstrated", "has achieved", "has consistently"
            ])
            
            if has_issue_word and not is_positive:
                # Show complete message - find good sentence boundaries
                # Try to include 2-3 complete sentences for full context
                first_period = finding.find('. ')
                second_period = finding.find('. ', first_period + 1) if first_period > 0 else -1
                third_period = finding.find('. ', second_period + 1) if second_period > 0 else -1
                
                # Prefer to include multiple complete sentences (up to 350 chars)
                if third_period > 20 and third_period < 350:
                    message = finding[:third_period + 1]
                elif second_period > 20 and second_period < 320:
                    message = finding[:second_period + 1]
                elif first_period > 20 and first_period < 280:
                    message = finding[:first_period + 1]
                elif len(finding) > 350:
                    # Find last complete sentence within extended limit
                    last_period = finding.rfind('. ', 0, 350)
                    if last_period > 80:
                        message = finding[:last_period + 1]
                    else:
                        # Find last space to avoid mid-word cut
                        last_space = finding.rfind(' ', 0, 350)
                        if last_space > 100:
                            message = finding[:last_space] + "..."
                        else:
                            message = finding[:350] + "..."
                else:
                    # Message is short enough, show it completely
                    message = finding
                alerts.append({"category": "Supplier", "message": message})
                break  # Only one supplier alert
    
    return alerts[:3]


def _get_agent_status(agent_results: dict[str, Any]) -> dict:
    """Get status of each agent's analysis."""
    agents = {
        "Forecast": {"icon": "📈", "key": "forecast"},
        "Inventory": {"icon": "📦", "key": "inventory"},
        "Suppliers": {"icon": "🏢", "key": "supplier"},
        "Logistics": {"icon": "🚚", "key": "logistics"},
        "Manufacturing": {"icon": "🏭", "key": "manufacturing"},
        "Risk": {"icon": "⚠️", "key": "risk"},
        "Procurement": {"icon": "📋", "key": "procurement"},
        "Summary": {"icon": "📊", "key": "summary"},
    }
    
    status = {}
    for name, info in agents.items():
        result = agent_results.get(info["key"], {})
        
        if info["key"] == "summary":
            is_complete = bool(result and (
                result.get("status") == "success" or
                result.get("executive_summary") or 
                result.get("findings")
            ))
            findings_count = 0  # Not shown for summary
        else:
            # An agent is complete if it succeeded, regardless of specific finding count
            is_complete = bool(result and (
                result.get("status") == "success" or
                len(result.get("findings", [])) > 0 or 
                len(result.get("recommendations", [])) > 0 or
                result.get("analysis")
            ))
            findings_count = len(result.get("findings", []))
            # For Risk agent, also count the high risks identified
            if info["key"] == "risk":
                risk_summary = result.get("risk_summary", {})
                findings_count += len(risk_summary.get("high", [])) + len(risk_summary.get("medium", []))
        
        status[name] = {
            "icon": info["icon"],
            "complete": is_complete,
            "findings": findings_count,
        }
    
    return status


def _extract_top_insights(agent_results: dict[str, Any]) -> list[str]:
    """Extract top insights from all agents."""
    insights = []
    
    # Prioritized order of agents
    priority_agents = ["risk", "inventory", "forecast", "supplier", "logistics", "manufacturing", "procurement"]
    
    for agent_key in priority_agents:
        result = agent_results.get(agent_key, {})
        if result and result.get("findings"):
            for finding in result["findings"][:2]:
                if finding not in insights:
                    insights.append(finding)
                if len(insights) >= 10:
                    break
        if len(insights) >= 10:
            break
    
    return insights[:10]

def _extract_priority_actions(agent_results: dict[str, Any]) -> list[str]:
    """Extract priority actions from all agents."""
    import re
    actions = []
    
    # First, try summary agent's priority_actions directly
    summary = agent_results.get("summary", {})
    if summary:
        priority_actions = summary.get("priority_actions", [])
        for action in priority_actions[:5]:
            if isinstance(action, dict):
                action_text = action.get("action", str(action))
            else:
                action_text = str(action)
            if len(action_text) > 20 and action_text not in actions:
                actions.append(action_text)
    
    # If still not enough, try individual agent recommendations
    if len(actions) < 5:
        priority_agents = ["procurement", "inventory", "risk", "supplier", "logistics", "manufacturing", "forecast"]
        
        for agent_key in priority_agents:
            result = agent_results.get(agent_key, {})
            if result and result.get("recommendations"):
                for rec in result["recommendations"][:2]:
                    if rec not in actions and len(rec) > 20:
                        actions.append(rec)
                    if len(actions) >= 10:
                        break
            if len(actions) >= 10:
                break
    
    # Fallback: Extract from summary's executive_summary
    if not actions:
        exec_summary = summary.get("executive_summary", "")
        if exec_summary:
            # Find Priority Actions section
            section_start = exec_summary.lower().find("priority actions")
            if section_start > 0:
                section_text = exec_summary[section_start:section_start + 1500]
                
                # Find end of section
                end_markers = ["Key Risks", "Critical Findings", "⚠️", "By prioritizing"]
                for marker in end_markers:
                    idx = section_text.find(marker)
                    if idx > 50:  # Give some room for content
                        section_text = section_text[:idx]
                        break
                
                # Try numbered lists: "1. Action text"
                numbered_matches = re.findall(r'\d+[\.\)]\s*([A-Z][^\n]{20,150})', section_text)
                for match in numbered_matches[:5]:
                    item = match.strip()
                    if item not in actions:
                        actions.append(item)
                
                # Try labeled lists: "Label: Action text"
                if len(actions) < 3:
                    labeled_matches = re.findall(r'([A-Z][^:]{3,30}):\s*([A-Z][^\n]{15,150})', section_text)
                    for label, action_text in labeled_matches[:5]:
                        full_action = f"{label}: {action_text}".strip()
                        if full_action not in actions and len(full_action) < 200:
                            actions.append(full_action)
    
    return actions[:10]
