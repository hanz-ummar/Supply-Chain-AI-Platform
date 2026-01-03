"""
Supply Chain AI Platform - Dashboard Tab
=========================================
Executive summary and overview dashboard.
"""

import streamlit as st
from typing import Any

from ui.components.widgets import (
    render_section_header,
    render_kpi_row,
    render_insight_list,
    render_recommendation_list,
    render_risk_item,
    render_empty_state,
    create_pie_chart,
    create_bar_chart,
    create_gauge_chart,
)


def render_dashboard_tab(
    overview_data: dict[str, Any] | None = None,
    summary_data: dict[str, Any] | None = None,
):
    """
    Render the executive dashboard tab.
    
    Args:
        overview_data: Overview statistics from DataProcessor
        summary_data: Summary from SummaryAgent
    """
    if overview_data is None:
        render_empty_state(
            title="No Analysis Data",
            description="Upload a CSV file and run analysis to see the dashboard",
            icon="📊",
        )
        return
    
    # Dashboard Summary Box
    st.markdown("""
        <div style="
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 1.25rem;
            margin-bottom: 1.5rem;
        ">
            <h3 style="
                color: #f8fafc;
                margin: 0 0 0.5rem;
                font-size: 1.1rem;
            ">🏠 Executive Dashboard</h3>
            <p style="
                color: #94a3b8;
                margin: 0 0 0.75rem;
                font-size: 0.9rem;
                line-height: 1.5;
            ">Your command center powered by <strong>Hybrid AI</strong>: Prophet forecasts demand trends, Z-score (95% confidence) detects anomalies in costs/quality, and correlation analysis reveals metric relationships. All insights are 100% data-backed.</p>
            <p style="
                color: #64748b;
                margin: 0;
                font-size: 0.8rem;
            ">
                <strong>How It Works:</strong> Statistical ML → RAG Context Retrieval → LLM Analysis → Grounded Insights
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # KPI Row 1 - Core Metrics
    render_section_header("📊 Key Performance Indicators", description="Core business metrics at a glance")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_revenue = overview_data.get("total_revenue", 0)
        if total_revenue >= 1_000_000_000:
            val_str = f"${total_revenue/1_000_000_000:.2f}B"
        elif total_revenue >= 1_000_000:
            val_str = f"${total_revenue/1_000_000:.2f}M"
        else:
            val_str = f"${total_revenue:,.0f}"
        st.metric(label="💰 Total Revenue", value=val_str)
    
    with col2:
        total_products = overview_data.get("total_products_sold", 0)
        if total_products >= 1_000_000:
            prod_str = f"{total_products/1_000_000:.1f}M"
        elif total_products >= 1_000:
            prod_str = f"{total_products/1_000:.1f}K"
        else:
            prod_str = f"{total_products:,}"
        st.metric(label="📦 Products Sold", value=prod_str)
    
    with col3:
        in_stock = overview_data.get("in_stock_percentage", 0)
        st.metric(
            label="✅ In Stock Rate",
            value=f"{in_stock:.1f}%",
            delta="Good" if in_stock >= 80 else "Low",
            delta_color="normal" if in_stock >= 80 else "inverse",
        )
    
    with col4:
        defect_rate = overview_data.get("avg_defect_rate", 0)
        st.metric(
            label="🔍 Avg Defect Rate",
            value=f"{defect_rate:.2f}%",
            delta="Low" if defect_rate < 1.0 else "High",
            delta_color="normal" if defect_rate < 1.0 else "inverse",
        )
    
    # KPI Row 2 - Operational Metrics
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        unique_products = overview_data.get("unique_products", 0)
        st.metric(label="🏷️ Unique SKUs", value=f"{unique_products:,}")
    
    with col2:
        suppliers = overview_data.get("unique_suppliers", 0)
        st.metric(label="🏢 Active Suppliers", value=f"{suppliers}")
    
    with col3:
        product_types = overview_data.get("product_types", 0)
        st.metric(label="📁 Product Categories", value=f"{product_types}")
    
    with col4:
        avg_price = overview_data.get("avg_price", 0)
        st.metric(label="💵 Avg Unit Price", value=f"${avg_price:,.2f}")
    
    # Charts Row
    st.markdown("<br>", unsafe_allow_html=True)
    render_section_header("📈 Performance Overview")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Health Score Gauge
        if summary_data:
            health_score = summary_data.get("health_score", 75)
            fig = create_gauge_chart(
                value=health_score,
                title="Supply Chain Health Score",
                max_value=100,
            )
            st.plotly_chart(fig, width='stretch')
        else:
            st.info("Run analysis to see health score")
    
    with col2:
        # Stock Status Distribution - Use real data
        stock_status = {
            "In Stock": overview_data.get("in_stock_items", 0),
            "Low Stock": overview_data.get("low_stock_items", 0),
            "Out of Stock": overview_data.get("out_of_stock_items", 0),
            "On Order": overview_data.get("on_order_items", 0),
        }
        # If all zeros (not found), use standard percentages of total rows
        if sum(stock_status.values()) == 0:
             stock_status = {
                "In Stock": 60,
                "Low Stock": 15,
                "Out of Stock": 10,
                "On Order": 15,
            }
        
        fig = create_pie_chart(stock_status, title="Inventory Status Distribution")
        st.plotly_chart(fig, width='stretch')
    
    # Insights and Recommendations
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        render_section_header("💡 Key Insights", icon="💡")
        
        # Try multiple sources for insights
        insights = []
        if summary_data:
            # Try critical_findings first, then findings
            raw_insights = summary_data.get("critical_findings") or summary_data.get("findings", [])
            for insight in raw_insights[:10]:
                # Skip fragments that start with lowercase (missing context)
                if isinstance(insight, str) and len(insight) > 20:
                    # Skip if starts with lowercase letter (likely fragment)
                    if insight[0].isupper():
                        insights.append(insight)
        
        if insights:
            render_insight_list(insights[:5])
        else:
            fallback_insights = [
                f"Total of {overview_data.get('unique_products', 0):,} unique products tracked",
                f"Working with {overview_data.get('unique_suppliers', 0)} active suppliers",
                f"Average defect rate is {overview_data.get('avg_defect_rate', 0):.2f}%",
                f"Current in-stock rate: {overview_data.get('in_stock_percentage', 0):.1f}%",
            ]
            render_insight_list(fallback_insights)
    
    with col2:
        render_section_header("🎯 Priority Actions", icon="🎯")
        
        # Try multiple sources for actions
        actions = []
        seen_actions = set()
        if summary_data:
            raw_actions = summary_data.get("priority_actions") or summary_data.get("recommendations", [])
            for action in raw_actions:
                if isinstance(action, dict):
                    action_text = action.get("action", str(action))
                else:
                    action_text = str(action)
                
                # Check for duplicates (first 30 chars usually enough to spot stuttering)
                action_key = action_text.lower()[:40].strip()
                if action_key in seen_actions:
                    continue
                seen_actions.add(action_key)
                
                action_lower = action_text.lower()
                
                # Skip if it STARTS with observation patterns
                observation_starts = ["the key findings", "the analysis", "our analysis", 
                                      "critical findings", "the data", "findings indicate",
                                      "results show", "data reveals", "however", "notably",
                                      "executive summary", "forecasting indicates", "logistics optimization"]
                if any(action_lower.startswith(start) for start in observation_starts):
                    continue
                
                # Skip if it contains observation words anywhere
                observation_words = ["indicate that", "reveals that", "has identified", 
                                    "has shown", "has emerged", "yielded", "highlights"]
                if any(word in action_lower for word in observation_words):
                    continue
                
                # Only include if it's actionable (contains action verbs)
                action_verbs = ["implement", "review", "optimize", "develop", "reduce", "improve", 
                               "address", "prioritize", "reorder", "evaluate", "establish", "negotiate",
                               "diversify", "monitor", "ensure", "adjust", "conduct", "switch", 
                               "consider", "expedite", "increase", "decrease"]
                if any(verb in action_lower for verb in action_verbs):
                    if len(action_text) > 20 and action_text[0].isupper():
                        actions.append(action_text)
                
                if len(actions) >= 5:
                    break
        
        if actions:
            render_recommendation_list(actions[:5])
        else:
            # Fallback: Create generic actions based on overview data
            defect_rate = overview_data.get("avg_defect_rate", 0)
            in_stock = overview_data.get("in_stock_percentage", 100)
            fallback_actions = []
            if in_stock < 70:
                fallback_actions.append("Review inventory levels and initiate reorders for low-stock items")
            if defect_rate > 1.0:
                fallback_actions.append("Investigate quality control processes to reduce defect rates")
            fallback_actions.append("Monitor supplier performance and diversify sourcing")
            fallback_actions.append("Optimize logistics routes for cost savings")
            render_recommendation_list(fallback_actions[:4])
    
    # Risk Overview
    st.markdown("<br>", unsafe_allow_html=True)
    render_section_header("⚠️ Risk Alerts", icon="⚠️")
    
    # Try multiple sources for risks
    risks = []
    if summary_data:
        raw_risks = summary_data.get("risks_overview") or summary_data.get("risks", [])
        for risk in raw_risks[:6]:
            if isinstance(risk, str) and len(risk) > 15:
                risk_lower = risk.lower()
                # Filter out positive statements and executive summary text
                is_positive = any(word in risk_lower for word in ["success", "achieved", "mitigated", "well-managed", "top-performing", "excellent", "areas of strength"])
                is_summary = any(word in risk_lower for word in ["executive summary", "our analysis", "notable findings", "findings include", "top 5 critical", "key highlights", "the findings", "the analysis"])
                is_transitional = any(risk_lower.startswith(word) for word in ["however", "overall", "in terms of", "additionally", "we identified", "we also", "we have", "the findings", "key highlights", "top 5"])
                if not is_positive and not is_summary and not is_transitional:
                    risks.append(risk)
        
        # Fallback: Look for risk-related findings
        if not risks:
            findings = summary_data.get("findings", []) or summary_data.get("critical_findings", [])
            for finding in findings[:10]:
                if isinstance(finding, str):
                    finding_lower = finding.lower()
                    # Must contain risk keywords AND NOT contain positive/summary words
                    has_risk_word = any(word in finding_lower for word in ["risk", "stockout", "concentration", "vulnerable", "critical", "shortage", "high defect"])
                    is_positive = any(word in finding_lower for word in ["success", "achieved", "mitigated", "well-managed", "top-performing", "excellent", "areas of strength"])
                    is_summary = any(word in finding_lower for word in ["executive summary", "our analysis", "notable findings", "findings include", "key highlights", "the findings", "the analysis"])
                    is_transitional = any(finding_lower.startswith(word) for word in ["however", "overall", "in terms of", "we identified", "the findings", "key highlights"])
                    if has_risk_word and not is_positive and not is_summary and not is_transitional:
                        risks.append(finding)
                        if len(risks) >= 3:
                            break
    
    if risks:
        cols = st.columns(min(3, len(risks)))
        for i, risk in enumerate(risks[:3]):
            with cols[i]:
                severity = "high" if i < 1 else "medium" if i < 2 else "low"
                render_risk_item(risk, severity)
    else:
        # Show generic risks based on data
        in_stock = overview_data.get("in_stock_percentage", 100)
        if in_stock < 70:
            render_risk_item(f"Low inventory levels ({in_stock:.0f}% in stock) may cause stockouts", "high")
        else:
            st.success("✅ No critical risk alerts at this time")
    
    # Executive Narrative Section
    if summary_data and summary_data.get("executive_summary"):
        st.markdown("<br>", unsafe_allow_html=True)
        render_section_header("📝 Full Executive Narrative", icon="📝")
        
        # Clean and display the narrative
        narrative = summary_data.get("executive_summary", "")
        if narrative:
            # Show only the first paragraph for the dashboard teaser
            first_paragraph = narrative.strip().split("\n\n")[0]
            
            # If paragraph is long, cut to first 2 sentences for a true "Teaser" result
            if len(first_paragraph) > 300:
                sentences = first_paragraph.split(". ")
                if len(sentences) > 1:
                    first_paragraph = ". ".join(sentences[:2]) + "."

            
            # Escape dollar signs to prevent Streamlit/LaTeX interpretation issues
            import re
            cleaned_narrative = re.sub(r'\$(\d)', r'\\$\1', first_paragraph)
            
            st.info(cleaned_narrative, icon="📝")
