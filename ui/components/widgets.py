"""
Supply Chain AI Platform - UI Components
=========================================
Reusable Streamlit components for the dashboard.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from typing import Any

from ui.theme import CHART_COLORS, PLOTLY_TEMPLATE


def render_header():
    """Render the main application header."""
    st.markdown("""
        <div style="text-align: center; padding: 1rem 0;">
            <h1 style="margin-bottom: 0.5rem;">🏭 Supply Chain Intelligence Platform</h1>
            <p style="color: #94a3b8; font-size: 1.1rem;">
                RAG + Agentic AI + Statistical ML for Supply Chain Intelligence
            </p>
        </div>
    """, unsafe_allow_html=True)


def render_kpi_card(
    title: str,
    value: str | float | int,
    delta: str | float | None = None,
    delta_color: str = "normal",
    icon: str = "📊",
):
    """
    Render a KPI metric card.
    
    Args:
        title: Metric title
        value: Metric value
        delta: Optional change value
        delta_color: Color for delta (normal, inverse, off)
        icon: Emoji icon
    """
    # Format value if numeric
    if isinstance(value, float):
        if value >= 1000000:
            display_value = f"${value/1000000:.1f}M"
        elif value >= 1000:
            display_value = f"${value/1000:.1f}K"
        else:
            display_value = f"${value:.2f}"
    elif isinstance(value, int):
        if value >= 1000000:
            display_value = f"{value/1000000:.1f}M"
        elif value >= 1000:
            display_value = f"{value/1000:.1f}K"
        else:
            display_value = f"{value:,}"
    else:
        display_value = str(value)
    
    st.metric(
        label=f"{icon} {title}",
        value=display_value,
        delta=delta,
        delta_color=delta_color,
    )


def render_kpi_row(metrics: list[dict[str, Any]]):
    """
    Render a row of KPI cards.
    
    Args:
        metrics: List of metric dicts with title, value, delta, icon
    """
    cols = st.columns(len(metrics))
    
    for i, metric in enumerate(metrics):
        with cols[i]:
            render_kpi_card(
                title=metric.get("title", "Metric"),
                value=metric.get("value", 0),
                delta=metric.get("delta"),
                delta_color=metric.get("delta_color", "normal"),
                icon=metric.get("icon", "📊"),
            )


def render_info_card(title: str, content: str, icon: str = "💡"):
    """Render an information card."""
    st.markdown(f"""
        <div class="custom-card">
            <div class="custom-card-header">
                <span class="custom-card-icon">{icon}</span>
                <h3 class="custom-card-title">{title}</h3>
            </div>
            <p style="color: #94a3b8; margin: 0;">{content}</p>
        </div>
    """, unsafe_allow_html=True)


def render_status_badge(status: str, text: str | None = None) -> str:
    """
    Generate HTML for a status badge.
    
    Args:
        status: Status type (success, warning, danger)
        text: Optional custom text
        
    Returns:
        HTML string
    """
    status_map = {
        "success": ("status-success", text or "Success"),
        "warning": ("status-warning", text or "Warning"),
        "danger": ("status-danger", text or "Error"),
        "pass": ("status-success", text or "Pass"),
        "fail": ("status-danger", text or "Fail"),
        "in stock": ("status-success", text or "In Stock"),
        "out of stock": ("status-danger", text or "Out of Stock"),
        "low stock": ("status-warning", text or "Low Stock"),
    }
    
    css_class, display_text = status_map.get(
        status.lower(), 
        ("status-warning", text or status)
    )
    
    return f'<span class="status-badge {css_class}">{display_text}</span>'


def render_insight_list(insights: list[str], icon: str = "💡"):
    """Render a list of insights."""
    import re
    for insight in insights:
        # Skip empty or malformed entries
        if not insight or not isinstance(insight, str):
            continue
        # Skip markdown table separator lines
        if re.match(r'^\s*\|[\s\-\|]+\|\s*$', insight):
            continue
        # Skip just numbers
        if re.match(r'^\s*\d+\s*$', insight.strip()):
            continue
        
        # Clean the text - remove markdown artifacts and redundant symbols
        clean_insight = insight.strip()
        # Remove common bullet emojis and leading punctuation
        clean_insight = re.sub(r'^[\s\#\;\-\*•\d\.\)\:\!⏳💡⚠️🎯🔴🟢🟡📝📊🤝📈📦🏭🚚🏢📋]+', '', clean_insight)
        # Remove bold markers and internal asterisks
        clean_insight = clean_insight.replace("**", "").replace("*", "").strip()
        # Remove trailing colons/punctuation
        clean_insight = re.sub(r'[:\s]+$', '', clean_insight)
        
        if len(clean_insight) < 3:
            continue
            
        st.markdown(f"""
            <div class="insight-item">
                <span class="insight-icon">{icon}</span>
                <div class="insight-content">
                    <p style="margin: 0; color: #f8fafc;">{clean_insight}</p>
                </div>
            </div>
        """, unsafe_allow_html=True)


def render_recommendation_list(recommendations: list[str]):
    """Render a list of recommendations with smart filtering and header detection."""
    import re
    display_index = 1
    
    # List of known supplier/company name patterns (ending words)
    company_indicators = ['Supply', 'Services', 'Equipment', 'Logistics', 'Supplies', 
                          'Procurement', 'Partners', 'Mining', 'Drilling', 'Offshore']
    
    # Section header patterns (short phrases that introduce sections)
    header_patterns = [
        'Quantified Financial Impact',
        'Total Procurement Value',
        'Mitigation Strategies',
        'Financial Impact',
        'Cost Savings',
        'Implementation Steps',
    ]
    
    # Closing statement patterns (should be skipped entirely)
    closing_patterns = [
        r'^By (implementing|executing|following|adopting)',
        r'^These recommendations',
        r'^This (recommendation|approach|strategy)',
        r'^Following these',
        r'^With these changes',
    ]
    
    for rec in recommendations:
        # Skip empty or malformed entries
        if not rec or not isinstance(rec, str):
            continue
        # Skip markdown table separator lines
        if re.match(r'^\s*\|[\s\-\|]+\|\s*$', rec):
            continue
        # Skip just numbers
        if re.match(r'^\s*\d+\s*$', rec.strip()):
            continue
        
        # Clean the text - remove markdown artifacts and redundant symbols
        clean_rec = rec.strip()
        # Remove common bullet emojis and leading punctuation (including numbers)
        clean_rec = re.sub(r'^[\s\#\;\-\*•\d\.\)\:\!⏳💡⚠️🎯🔴🟢🟡📝📊🤝📈📦🏭🚚🏢📋]+', '', clean_rec)
        # Remove bold markers and internal asterisks
        clean_rec = clean_rec.replace("**", "").replace("*", "").strip()
        # Remove trailing colons/punctuation
        clean_rec = re.sub(r'[:\s]+$', '', clean_rec)
        
        if len(clean_rec) < 3:
            continue
        
        # Skip closing/summary statements entirely
        is_closing = any(re.match(pattern, clean_rec, re.IGNORECASE) for pattern in closing_patterns)
        if is_closing:
            continue
        
        # Skip financial calculation lines (pattern: contains "= $" or "\ $" or "x $")
        if re.search(r'[\=\\\*x]\s*\$[\d,\.]+[MBK]?', clean_rec):
            continue
        
        # Detect if this is a section header (must be SHORT and match known patterns)
        words = clean_rec.split()
        is_section_header = False
        if len(words) <= 5:  # Only short phrases can be headers
            is_section_header = any(pattern.lower() in clean_rec.lower() for pattern in header_patterns)
        
        # Detect if this is a company/supplier header (short name, no action verb)
        is_company_header = False
        if len(words) <= 5:  # Short text (likely a company name)
            # Check if it ends with a company indicator or contains known supplier patterns
            if any(word in clean_rec for word in company_indicators):
                is_company_header = True
            # Also check for patterns like "Company Name" without action verbs
            action_verbs = ['Implement', 'Develop', 'Conduct', 'Invest', 'Enhance', 
                           'Optimize', 'Reduce', 'Increase', 'Monitor', 'Review',
                           'Create', 'Establish', 'Build', 'Streamline', 'Prioritize',
                           'Switch', 'Use', 'Renegotiate', 'Bulk', 'Allocate', 'Engage']
            if not any(clean_rec.startswith(verb) for verb in action_verbs):
                if len(words) <= 4 and clean_rec[0].isupper():
                    is_company_header = True
        
        if is_section_header:
            # Render as a section header (different style from company)
            st.markdown(f"""
                <div style="
                    margin: 1.5rem 0 0.75rem;
                    padding: 0.5rem 0;
                    border-bottom: 2px solid #6366f1;
                ">
                    <p style="
                        margin: 0; 
                        color: #f8fafc; 
                        font-weight: 700;
                        font-size: 1rem;
                    ">📊 {clean_rec}</p>
                </div>
            """, unsafe_allow_html=True)
        elif is_company_header:
            # Render as a bold supplier header
            st.markdown(f"""
                <div style="
                    margin: 1rem 0 0.5rem;
                    padding: 0.5rem 0;
                    border-bottom: 1px solid #334155;
                ">
                    <p style="
                        margin: 0; 
                        color: #8b5cf6; 
                        font-weight: 700;
                        font-size: 0.95rem;
                    ">🏢 {clean_rec}</p>
                </div>
            """, unsafe_allow_html=True)
        else:
            # Render as a numbered recommendation
            st.markdown(f"""
                <div class="insight-item">
                    <span class="insight-icon" style="
                        background: linear-gradient(135deg, #6366f1, #8b5cf6);
                        color: white;
                        width: 28px;
                        height: 28px;
                        border-radius: 50%;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        font-size: 0.875rem;
                        font-weight: 600;
                    ">{display_index}</span>
                    <div class="insight-content">
                        <p style="margin: 0; color: #f8fafc;">{clean_rec}</p>
                    </div>
                </div>
            """, unsafe_allow_html=True)
            display_index += 1


def render_risk_item(risk: str, severity: str = "medium"):
    """Render a risk item with severity indicator."""
    colors = {
        "high": "#ef4444",
        "medium": "#f59e0b",
        "low": "#10b981",
    }
    color = colors.get(severity.lower(), colors["medium"])
    
    st.markdown(f"""
        <div class="insight-item" style="border-left: 4px solid {color};">
            <span class="insight-icon">⚠️</span>
            <div class="insight-content">
                <p style="margin: 0; color: #f8fafc;">{risk}</p>
                <span class="status-badge" style="
                    background: rgba({','.join(str(int(color.lstrip('#')[i:i+2], 16)) for i in (0, 2, 4))}, 0.15);
                    color: {color};
                    margin-top: 0.5rem;
                ">{severity.upper()} RISK</span>
            </div>
        </div>
    """, unsafe_allow_html=True)


def create_bar_chart(
    data: dict[str, float],
    title: str = "",
    x_label: str = "",
    y_label: str = "",
    horizontal: bool = False,
) -> go.Figure:
    """Create a styled bar chart."""
    fig = go.Figure()
    
    x_vals = list(data.keys())
    y_vals = list(data.values())
    
    if horizontal:
        fig.add_trace(go.Bar(
            y=x_vals,
            x=y_vals,
            orientation='h',
            marker_color=CHART_COLORS[0],
        ))
    else:
        fig.add_trace(go.Bar(
            x=x_vals,
            y=y_vals,
            marker_color=CHART_COLORS[0],
        ))
    
    # Filter out conflicting keys from template
    layout_config = {k: v for k, v in PLOTLY_TEMPLATE["layout"].items() 
                     if k not in ["title", "xaxis_title", "yaxis_title"]}
    
    fig.update_layout(
        title=title,
        xaxis_title=x_label if not horizontal else y_label,
        yaxis_title=y_label if not horizontal else x_label,
        **layout_config,
    )
    
    return fig


def create_pie_chart(
    data: dict[str, float],
    title: str = "",
) -> go.Figure:
    """Create a styled pie chart with optimized legend for many segments."""
    fig = go.Figure(data=[go.Pie(
        labels=list(data.keys()),
        values=list(data.values()),
        hole=0.4,
        marker_colors=CHART_COLORS,
        textinfo='percent',
        hoverinfo='label+value+percent',
    )])
    
    # Filter out conflicting keys from template
    layout_config = {k: v for k, v in PLOTLY_TEMPLATE["layout"].items() 
                     if k not in ["xaxis", "yaxis", "title", "legend"]}
    
    fig.update_layout(
        title=title,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.3,
            xanchor="center",
            x=0.5,
            font=dict(size=10)
        ),
        margin=dict(t=40, b=80, l=10, r=10),
        **layout_config,
    )
    
    return fig


def create_line_chart(
    data: dict[str, list[float]],
    x_values: list[Any],
    title: str = "",
    x_label: str = "",
    y_label: str = "",
) -> go.Figure:
    """Create a styled line chart."""
    fig = go.Figure()
    
    for i, (name, values) in enumerate(data.items()):
        fig.add_trace(go.Scatter(
            x=x_values,
            y=values,
            mode='lines+markers',
            name=name,
            line=dict(color=CHART_COLORS[i % len(CHART_COLORS)], width=2),
            marker=dict(size=6),
        ))
    
    # Filter out conflicting keys from template
    layout_config = {k: v for k, v in PLOTLY_TEMPLATE["layout"].items() 
                     if k not in ["title", "xaxis_title", "yaxis_title"]}
    
    fig.update_layout(
        title=title,
        xaxis_title=x_label,
        yaxis_title=y_label,
        **layout_config,
    )
    
    return fig


def create_gauge_chart(
    value: float,
    title: str = "",
    max_value: float = 100,
    thresholds: dict[str, float] | None = None,
) -> go.Figure:
    """Create a gauge chart for scores."""
    if thresholds is None:
        thresholds = {"danger": 40, "warning": 70, "success": 100}
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={'text': title, 'font': {'size': 16, 'color': '#f8fafc'}},
        number={'font': {'size': 40, 'color': '#f8fafc'}},
        gauge={
            'axis': {'range': [0, max_value], 'tickcolor': '#94a3b8'},
            'bar': {'color': CHART_COLORS[0]},
            'bgcolor': '#334155',
            'borderwidth': 0,
            'steps': [
                {'range': [0, thresholds["danger"]], 'color': 'rgba(239, 68, 68, 0.3)'},
                {'range': [thresholds["danger"], thresholds["warning"]], 'color': 'rgba(245, 158, 11, 0.3)'},
                {'range': [thresholds["warning"], max_value], 'color': 'rgba(16, 185, 129, 0.3)'},
            ],
        }
    ))
    
    fig.update_layout(
        paper_bgcolor='#1e293b',
        font={'color': '#f8fafc'},
        height=250,
        margin=dict(l=20, r=20, t=40, b=20),
    )
    
    return fig


def render_loading_spinner(message: str = "Processing..."):
    """Render a loading spinner."""
    st.markdown(f"""
        <div class="loading-spinner">
            <div style="text-align: center;">
                <div class="spinner"></div>
                <p style="color: #94a3b8; margin-top: 1rem;">{message}</p>
            </div>
        </div>
    """, unsafe_allow_html=True)


def render_empty_state(
    title: str = "No Data",
    description: str = "Upload a CSV file to get started",
    icon: str = "📂",
):
    """Render an empty state message."""
    st.markdown(f"""
        <div style="
            text-align: center;
            padding: 4rem 2rem;
            background: #1e293b;
            border: 2px dashed #334155;
            border-radius: 16px;
            margin: 2rem 0;
        ">
            <span style="font-size: 4rem;">{icon}</span>
            <h3 style="color: #f8fafc; margin: 1rem 0 0.5rem;">{title}</h3>
            <p style="color: #94a3b8;">{description}</p>
        </div>
    """, unsafe_allow_html=True)


def render_success_message(message: str):
    """Render a success message."""
    st.success(f"✅ {message}")


def render_error_message(message: str):
    """Render an error message."""
    st.error(f"❌ {message}")


def render_warning_message(message: str):
    """Render a warning message."""
    st.warning(f"⚠️ {message}")


def render_section_header(title: str, icon: str = "📊", description: str = ""):
    """Render a section header."""
    st.markdown(f"""
        <div style="margin-bottom: 1.5rem;">
            <h2 style="
                display: flex;
                align-items: center;
                gap: 0.5rem;
                color: #f8fafc;
                margin-bottom: 0.25rem;
            ">
                <span>{icon}</span>
                <span>{title}</span>
            </h2>
            {f'<p style="color: #94a3b8; margin: 0;">{description}</p>' if description else ''}
        </div>
    """, unsafe_allow_html=True)
