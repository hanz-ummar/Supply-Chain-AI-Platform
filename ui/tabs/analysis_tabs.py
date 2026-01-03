"""
Supply Chain AI Platform - Analysis Tabs
=========================================
All analytical tabs (Forecast, Inventory, Supplier, Logistics, Manufacturing, Risk, Procurement).
"""

import streamlit as st
import pandas as pd
from typing import Any

from ui.components.widgets import (
    render_section_header,
    render_insight_list,
    render_recommendation_list,
    render_risk_item,
    render_empty_state,
    create_bar_chart,
    create_pie_chart,
)


# Tab summary descriptions for end-user understanding
TAB_SUMMARIES = {
    "forecast": {
        "title": "📈 Demand Forecasting",
        "summary": "AI-powered demand prediction using Facebook Prophet time-series analysis. Prophet analyzes historical patterns to detect trends (increasing/decreasing), seasonal fluctuations, and predicts future demand with statistical confidence intervals.",
        "key_questions": ["What's the predicted demand trend?", "What seasonal patterns exist?", "Which products will sell best?"]
    },
    "inventory": {
        "title": "📦 Inventory Optimization",
        "summary": "Monitor stock levels and identify reorder needs. The system analyzes current stock vs. reorder points, calculates safety stock requirements based on lead times, and identifies overstock situations tying up capital.",
        "key_questions": ["Which items need reordering?", "What are optimal safety stock levels?", "Where is capital tied up?"]
    },
    "supplier": {
        "title": "🏢 Supplier Performance",
        "summary": "Evaluate vendor reliability using Pearson correlation analysis. The system calculates statistical relationships between metrics (e.g., cost vs. quality, lead time vs. defects) to identify which factors drive supplier performance.",
        "key_questions": ["Who are our best suppliers?", "What metrics correlate with quality?", "Which relationships are statistically significant?"]
    },
    "logistics": {
        "title": "🚚 Logistics & Shipping",
        "summary": "Optimize transportation using Z-score anomaly detection (95% confidence). The system identifies unusual shipping costs by calculating how many standard deviations each value is from the mean, flagging statistical outliers for review.",
        "key_questions": ["Which costs are statistical anomalies?", "What are the slowest routes?", "Where can we reduce costs?"]
    },
    "manufacturing": {
        "title": "🏭 Manufacturing & Quality",
        "summary": "Track production quality using Z-score anomaly detection. The system analyzes defect rates, production costs, and volumes to identify items with statistically unusual values (Z-score > 2.0), enabling targeted quality improvement.",
        "key_questions": ["Which defect rates are anomalous?", "What is our overall pass rate?", "Where should we focus improvement?"]
    },
    "risk": {
        "title": "⚠️ Risk Assessment",
        "summary": "Identify vulnerabilities using Z-score anomaly detection. The system flags unusual lead times, shipping costs, and defect rates with 95% statistical confidence, plus identifies single-source dependencies and supplier concentration risks.",
        "key_questions": ["What are our biggest statistical risks?", "Which items show anomalies?", "How diversified is our supplier base?"]
    },
    "procurement": {
        "title": "📋 Procurement Planning",
        "summary": "Plan purchases using data-driven prioritization. The system calculates urgency scores based on stock levels, sales velocity, and lead times, then identifies bulk discount opportunities based on order volumes.",
        "key_questions": ["What needs to be ordered urgently?", "Where can we get bulk discounts?", "Which suppliers offer best value?"]
    }
}



def format_analysis_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Format dataframe for professional display in analysis tabs."""
    if df.empty:
        return df
    
    # Create a copy
    df = df.copy()
    
    # Rename columns to Title Case with spaces
    rename_map = {}
    for col in df.columns:
        # Special cases
        if col.lower() == "sku":
            rename_map[col] = "SKU"
        else:
            # Add spaces before capitals and replace underscores
            formatted = col.replace("_", " ")
            # Capitalize each word
            rename_map[col] = formatted.title()
    
    df = df.rename(columns=rename_map)
    
    # Format specific column types if they exist
    for col in df.columns:
        col_lower = col.lower()
        if any(word in col_lower for word in ["price", "cost", "revenue", "value"]):
            df[col] = df[col].apply(lambda x: f"${x:,.2f}" if isinstance(x, (int, float)) else x)
        elif any(word in col_lower for word in ["rate", "percentage", "probability"]):
            df[col] = df[col].apply(lambda x: f"{x:.2f}%" if isinstance(x, (int, float)) else x)
        elif any(word in col_lower for word in ["lead time", "ship time"]):
            df[col] = df[col].apply(lambda x: f"{x:.1f} days" if isinstance(x, (int, float)) else x)
        elif any(word in col_lower for word in ["quantity", "stock", "volume", "units", "sold"]):
            df[col] = df[col].apply(lambda x: f"{x:,.0f}" if isinstance(x, (int, float)) else x)
            
    return df


def render_tab_summary(tab_type: str):
    """Render the summary box for a tab."""
    if tab_type not in TAB_SUMMARIES:
        return
    
    info = TAB_SUMMARIES[tab_type]
    
    st.markdown(f"""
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
            ">{info['title']}</h3>
            <p style="
                color: #94a3b8;
                margin: 0 0 0.75rem;
                font-size: 0.9rem;
                line-height: 1.5;
            ">{info['summary']}</p>
            <p style="
                color: #64748b;
                margin: 0;
                font-size: 0.8rem;
            ">
                <strong>Key Questions:</strong> {' • '.join(info['key_questions'])}
            </p>
        </div>
    """, unsafe_allow_html=True)


def render_analysis_tab(
    tab_type: str,
    agent_result: dict[str, Any] | None = None,
    data: dict[str, Any] | None = None,
):
    """
    Generic renderer for analysis tabs.
    
    Args:
        tab_type: Type of analysis (forecast, inventory, etc.)
        agent_result: Result from the corresponding agent
        data: Processed data for this analysis type
    """
    if agent_result is None and data is None:
        render_empty_state(
            title="Analysis Not Run",
            description="Upload data and run analysis to see results",
            icon="🔍",
        )
        return
    
    # Render tab summary first
    render_tab_summary(tab_type)
    
    # Tab-specific rendering
    renderers = {
        "forecast": render_forecast_content,
        "inventory": render_inventory_content,
        "supplier": render_supplier_content,
        "logistics": render_logistics_content,
        "manufacturing": render_manufacturing_content,
        "risk": render_risk_content,
        "procurement": render_procurement_content,
    }
    
    renderer = renderers.get(tab_type, render_generic_content)
    renderer(agent_result, data)


def format_metric_value(value: Any, key: str = "") -> str:
    """Format a metric value for display with proper scaling.
    
    Args:
        value: The value to format
        key: The metric key name (used to determine if it's currency)
    """
    # Handle lists - show count instead of full list
    if isinstance(value, list):
        return f"{len(value)} items"
    
    # Handle long strings - allow up to 100 characters for dashboard readability
    if isinstance(value, str):
        if len(value) > 100:
            return value[:97] + "..."
        return value
    
    # Handle numbers
    if isinstance(value, (int, float)):
        # Determine if this is a currency value based on key name
        key_lower = key.lower()
        is_currency = any(word in key_lower for word in [
            "cost", "revenue", "price", "value", "procurement", "shipping", 
            "manufacturing", "inventory"
        ])
        is_percentage = any(word in key_lower for word in ["rate", "percentage", "pass"])
        is_count = any(word in key_lower for word in [
            "count", "production", "volume", "quantity", "sold", "items", "sku"
        ])
        
        prefix = "$" if is_currency and not is_count else ""
        suffix = "%" if is_percentage else ""
        
        if abs(value) >= 1_000_000_000:
            return f"{prefix}{value/1_000_000_000:.2f}B{suffix}"
        elif abs(value) >= 1_000_000:
            return f"{prefix}{value/1_000_000:.2f}M{suffix}"
        elif abs(value) >= 1_000:
            return f"{value/1_000:.1f}K{suffix}"
        elif isinstance(value, float):
            return f"{value:.2f}{suffix}"
        else:
            return f"{value:,}{suffix}"
    
    return str(value)[:100]  # Safety limit - allow longer display strings


def render_generic_content(agent_result: dict[str, Any], data: dict[str, Any]):
    """Generic content renderer for any analysis type."""
    # Metrics
    if agent_result and agent_result.get("data_summary"):
        render_section_header("📊 Key Metrics")
        metrics = agent_result["data_summary"]
        
        cols = st.columns(min(4, len(metrics)))
        for i, (key, value) in enumerate(list(metrics.items())[:4]):
            with cols[i]:
                display_key = key.replace("_", " ").title()
                formatted_value = format_metric_value(value, key)
                # Use custom HTML instead of st.metric to prevent truncation
                st.markdown(f"""
                    <div style="
                        background: #1e293b;
                        border: 1px solid #334155;
                        border-radius: 8px;
                        padding: 0.75rem;
                        text-align: center;
                    ">
                        <p style="color: #94a3b8; font-size: 0.75rem; margin: 0 0 0.25rem;">{display_key}</p>
                        <p style="color: #f8fafc; font-size: 1.1rem; font-weight: 600; margin: 0; word-wrap: break-word;">{formatted_value}</p>
                    </div>
                """, unsafe_allow_html=True)
    
    # Analysis
    render_section_header("📝 Analysis")
    
    if agent_result and agent_result.get("analysis"):
        # Clean the analysis text - remove raw markdown table separators that don't render
        analysis_text = agent_result["analysis"]
        
        # Remove standalone markdown table separator lines like "| --- | --- |"
        import re
        # Remove lines that are just table separators
        cleaned_lines = []
        for line in analysis_text.split('\n'):
            # Skip lines that are just table separator patterns
            if re.match(r'^\s*\|[\s\-\|]+\|\s*$', line):
                continue
            # Skip lines that are just numbers followed by table separators
            if re.match(r'^\s*\d+\s*$', line.strip()) and len(line.strip()) <= 2:
                continue
            cleaned_lines.append(line)
        
        cleaned_text = '\n'.join(cleaned_lines)
        
        # Escape dollar signs to prevent LaTeX rendering
        # $500 should become \$500 (displayed as $500)
        cleaned_text = re.sub(r'\$(\d)', r'\\$\1', cleaned_text)
        
        st.markdown(cleaned_text)
    else:
        st.info("No analysis available")
    
    # Findings
    col1, col2 = st.columns(2)
    
    with col1:
        render_section_header("💡 Key Findings")
        if agent_result and agent_result.get("findings"):
            render_insight_list(agent_result["findings"])
        else:
            st.info("No findings available")
    
    with col2:
        render_section_header("🎯 Recommendations")
        if agent_result and agent_result.get("recommendations"):
            render_recommendation_list(agent_result["recommendations"])
        else:
            st.info("No recommendations available")


def render_styled_dataframe(df: pd.DataFrame):
    """Render a dataframe with explicit dark theme styling using Pandas Styler."""
    if df.empty:
        st.info("No data available")
        return

    # Apply formatting first
    formatted_df = format_analysis_dataframe(df)
    
    # Reset index to start from 1 instead of 0
    formatted_df.index = range(1, len(formatted_df) + 1)
    
    # helper for styling
    def style_dark_theme(s):
        return ['background-color: #1e293b; color: #ffffff'] * len(s)

    # Apply style row-wise
    styled_df = formatted_df.style.apply(style_dark_theme, axis=1)
    
    # Use st.table instead of st.dataframe
    # st.table renders standard HTML which guarantees our CSS styling (colors/fonts) is respected.
    # st.dataframe (Glide Data Grid) can be stubborn with CSS overrides.
    st.table(styled_df)


def render_forecast_content(agent_result: dict[str, Any], data: dict[str, Any]):
    """Render forecast tab content."""
    render_section_header("📈 Demand Forecasting Analysis", description="Sales patterns and demand predictions")
    
    # Metrics
    if data:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            total_rev = data.get('total_revenue', 0)
            st.metric("💰 Total Revenue", f"${total_rev/1_000_000_000:.2f}B")
        with col2:
            st.metric("📦 Units Sold", f"{data.get('total_units_sold', 0):,}")
        with col3:
            st.metric("🏷️ Product Types", f"{len(data.get('sales_by_product_type', {}))}")
        with col4:
            st.metric("👥 Customer Segments", f"{len(data.get('sales_by_customer', {}))}")
    
    # Charts
    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    
    with col1:
        if data and data.get("sales_by_product_type"):
            sales_data = {k: v.get("revenue_generated", 0) 
                         for k, v in data["sales_by_product_type"].items()}
            fig = create_bar_chart(sales_data, title="Revenue by Product Type")
            st.plotly_chart(fig, width='stretch')
    
    with col2:
        if data and data.get("sales_by_customer"):
            customer_data = {k: v.get("revenue_generated", 0) 
                           for k, v in data["sales_by_customer"].items()}
            fig = create_pie_chart(customer_data, title="Revenue by Customer Segment")
            st.plotly_chart(fig, width='stretch')
    
    # Top SKUs
    if data and data.get("top_selling_skus"):
        render_section_header("🏆 Top Selling Products")
        df = pd.DataFrame(data["top_selling_skus"])
        render_styled_dataframe(df)
    
    # AI Analysis
    render_generic_content(agent_result, data)


def render_inventory_content(agent_result: dict[str, Any], data: dict[str, Any]):
    """Render inventory tab content."""
    render_section_header("📦 Inventory Optimization", description="Stock levels and reorder recommendations")
    
    # Metrics
    if data:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            inv_value = data.get('total_inventory_value', 0)
            st.metric("💵 Inventory Value", f"${inv_value/1_000_000_000:.2f}B")
        with col2:
            st.metric("⏱️ Avg Lead Time", f"{data.get('avg_lead_time', 0):.1f} days")
        with col3:
            # Use count instead of len(list) which is truncated
            st.metric("⚠️ Low Stock Items", f"{data.get('low_stock_items_count', len(data.get('low_stock_items', []))):,}")
        with col4:
            # Use count instead of len(list) which is truncated
            st.metric("📈 Overstock Items", f"{data.get('overstock_items_count', len(data.get('overstock_items', []))):,}")
    
    # Stock Status Distribution
    if data and data.get("stock_status"):
        col1, col2 = st.columns(2)
        with col1:
            fig = create_pie_chart(data["stock_status"], title="Stock Status")
            st.plotly_chart(fig, width='stretch')
        
        with col2:
            if data.get("low_stock_items"):
                render_section_header("🔴 Low Stock Alerts")
                df = pd.DataFrame(data["low_stock_items"])
                render_styled_dataframe(df)
    
    # Reorder Recommendations
    if data and data.get("items_needing_reorder"):
        render_section_header("🔄 Reorder Recommendations")
        df = pd.DataFrame(data["items_needing_reorder"])
        render_styled_dataframe(df)
    
    # AI Analysis
    render_generic_content(agent_result, data)


def render_supplier_content(agent_result: dict[str, Any], data: dict[str, Any]):
    """Render supplier tab content."""
    render_section_header("🏢 Supplier Performance", description="Vendor reliability and quality analysis")
    
    # Metrics
    if data:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("🏢 Total Suppliers", f"{data.get('total_suppliers', 0)}")
        with col2:
            st.metric("⏱️ Avg Lead Time", f"{data.get('avg_supplier_lead_time', 0):.1f} days")
        with col3:
            st.metric("⚠️ Quality Issues", f"{len(data.get('suppliers_with_quality_issues', []))}")
        with col4:
            st.metric("🏆 Top Performers", f"{min(5, data.get('total_suppliers', 0))}")
    
    # Top Suppliers Chart
    if data and data.get("top_suppliers_by_volume"):
        fig = create_bar_chart(
            data["top_suppliers_by_volume"], 
            title="Top Suppliers by Volume",
            horizontal=True
        )
        st.plotly_chart(fig, width='stretch')
    
    # Supplier Metrics Table
    if data and data.get("supplier_metrics"):
        render_section_header("📊 Supplier Scorecard")
        metrics_list = []
        for supplier, metrics in data["supplier_metrics"].items():
            metrics_list.append({
                "Supplier": supplier,
                "Lead Time": f"{metrics.get('lead_times', 0):.1f} days",
                "Defect Rate": f"{metrics.get('defect_rates', 0):.2f}%",
                "Quality Score": f"{metrics.get('quality_score', 0):.1f}",
                "Overall Score": f"{metrics.get('overall_score', 0):.1f}",
            })
        df = pd.DataFrame(metrics_list)
        render_styled_dataframe(df)
    
    # Quality Issues
    if data and data.get("suppliers_with_quality_issues"):
        render_section_header("⚠️ Suppliers with Quality Concerns")
        for issue in data["suppliers_with_quality_issues"]:
            render_risk_item(
                f"{issue.get('supplier', 'Unknown')}: {issue.get('defect_rate', 0):.2f}% defect rate",
                "high" if issue.get('defect_rate', 0) > 2 else "medium"
            )
    
    # Correlation Analysis Section (NEW)
    if agent_result and agent_result.get("correlation_analysis"):
        corr_data = agent_result["correlation_analysis"]
        
        # Show insights
        if corr_data.get("insights"):
            render_section_header("📈 Statistical Insights", description="Correlation analysis between metrics")
            for insight in corr_data["insights"]:
                st.info(f"🔗 {insight}")
        
        # Show correlation table
        if corr_data.get("correlations"):
            st.markdown("**Metric Correlations:**")
            for corr in corr_data["correlations"][:5]:
                col1 = corr.get("column1", "").replace("_", " ").title()
                col2 = corr.get("column2", "").replace("_", " ").title()
                value = corr.get("correlation", 0)
                rel = corr.get("relationship", "")
                
                if value > 0:
                    st.success(f"📊 **{col1}** ↔ **{col2}**: {value:.3f} ({rel})")
                else:
                    st.warning(f"📊 **{col1}** ↔ **{col2}**: {value:.3f} ({rel})")
    
    render_generic_content(agent_result, data)


def render_logistics_content(agent_result: dict[str, Any], data: dict[str, Any]):
    """Render logistics tab content."""
    render_section_header("🚚 Logistics & Shipping", description="Transportation and route optimization")
    
    # Metrics
    if data:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("💵 Shipping Costs", f"${data.get('total_shipping_costs', 0)/1000000:.2f}M")
        with col2:
            st.metric("⏱️ Avg Ship Time", f"{data.get('avg_shipping_time', 0):.1f} days")
        with col3:
            st.metric("🚛 Carriers", f"{len(data.get('carrier_metrics', {}))}")
        with col4:
            st.metric("🛤️ Routes", f"{len(data.get('route_metrics', {}))}")
    
    col1, col2 = st.columns(2)
    
    # Transportation Modes
    with col1:
        if data and data.get("transportation_mode_metrics"):
            mode_costs = {k: v.get("shipping_costs", 0) 
                         for k, v in data["transportation_mode_metrics"].items()}
            fig = create_pie_chart(mode_costs, title="Costs by Transport Mode")
            st.plotly_chart(fig, width='stretch')
    
    # Most Expensive Carriers
    with col2:
        if data and data.get("most_expensive_carriers"):
            fig = create_bar_chart(
                data["most_expensive_carriers"],
                title="Avg Cost by Carrier",
                horizontal=True
            )
            st.plotly_chart(fig, width='stretch')
    
    # Slowest Routes
    if data and data.get("slowest_routes"):
        render_section_header("🐢 Slowest Routes")
        for route, time in data["slowest_routes"].items():
            st.warning(f"🛤️ **{route}**: {time:.1f} days average")
    
    # Statistical Analysis Section (NEW)
    if agent_result and agent_result.get("statistical_analysis"):
        stats = agent_result["statistical_analysis"]
        
        if stats.get("summary") or stats.get("anomaly_detection"):
            render_section_header("📊 Statistical Analysis", description="Shipping cost and time anomaly detection")
            
            if stats.get("anomaly_detection"):
                cols = st.columns(len(stats["anomaly_detection"]))
                for i, (col_name, result) in enumerate(stats["anomaly_detection"].items()):
                    with cols[i]:
                        display_name = col_name.replace("_", " ").title()
                        anomaly_count = result.get("anomalies_found", 0)
                        pct = result.get("anomaly_percentage", 0)
                        
                        if anomaly_count > 10:
                            st.metric(
                                label=f"🔴 {display_name}",
                                value=f"{anomaly_count} anomalies",
                                delta=f"{pct}% of data"
                            )
                        elif anomaly_count > 0:
                            st.metric(
                                label=f"🟡 {display_name}",
                                value=f"{anomaly_count} anomalies",
                                delta=f"{pct}% of data"
                            )
                        else:
                            st.metric(
                                label=f"🟢 {display_name}",
                                value="No anomalies",
                                delta="Normal"
                            )
            
            if stats.get("summary"):
                for finding in stats["summary"]:
                    st.info(f"📈 {finding}")
    
    render_generic_content(agent_result, data)


def render_manufacturing_content(agent_result: dict[str, Any], data: dict[str, Any]):
    """Render manufacturing tab content."""
    render_section_header("🏭 Manufacturing & Quality", description="Production efficiency and quality control")
    
    # Metrics
    if data:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📦 Total Production", f"{data.get('total_production_volume', 0)/1000000:.2f}M units")
        with col2:
            st.metric("💵 Mfg Costs", f"${data.get('total_manufacturing_costs', 0)/1000000:.2f}M")
        with col3:
            st.metric("✅ Pass Rate", f"{data.get('overall_pass_rate', 0):.1f}%")
        with col4:
            # Use total anomalies from statistical analysis if available, otherwise fall back to list length
            stats = agent_result.get("statistical_analysis", {})
            anomalies = stats.get("anomaly_detection", {}).get("defect_rates", {}).get("anomalies_found", len(data.get("high_defect_items", [])))
            st.metric("⚠️ Quality Anomalies", f"{anomalies:,}")
    
    col1, col2 = st.columns(2)
    
    # Inspection Results
    with col1:
        if data and data.get("inspection_results_distribution"):
            fig = create_pie_chart(
                data["inspection_results_distribution"],
                title="Inspection Results"
            )
            st.plotly_chart(fig, width='stretch')
    
    # Pass Rate by Product
    with col2:
        if data and data.get("pass_rate_by_product_type"):
            fig = create_bar_chart(
                data["pass_rate_by_product_type"],
                title="Pass Rate by Product Type"
            )
            st.plotly_chart(fig, width='stretch')
    
    # High Defect Items
    if data and data.get("high_defect_items"):
        render_section_header("⚠️ High Defect Items")
        df = pd.DataFrame(data["high_defect_items"])
        render_styled_dataframe(df)
    
    # Statistical Analysis Section (NEW)
    if agent_result and agent_result.get("statistical_analysis"):
        stats = agent_result["statistical_analysis"]
        
        if stats.get("summary") or stats.get("anomaly_detection"):
            render_section_header("📊 Statistical Analysis", description="Manufacturing quality anomaly detection")
            
            if stats.get("anomaly_detection"):
                cols = st.columns(len(stats["anomaly_detection"]))
                for i, (col_name, result) in enumerate(stats["anomaly_detection"].items()):
                    with cols[i]:
                        display_name = col_name.replace("_", " ").title()
                        anomaly_count = result.get("anomalies_found", 0)
                        pct = result.get("anomaly_percentage", 0)
                        
                        if anomaly_count > 10:
                            st.metric(
                                label=f"🔴 {display_name}",
                                value=f"{anomaly_count} anomalies",
                                delta=f"{pct}% of data"
                            )
                        elif anomaly_count > 0:
                            st.metric(
                                label=f"🟡 {display_name}",
                                value=f"{anomaly_count} anomalies",
                                delta=f"{pct}% of data"
                            )
                        else:
                            st.metric(
                                label=f"🟢 {display_name}",
                                value="No anomalies",
                                delta="Normal"
                            )
            
            if stats.get("summary"):
                for finding in stats["summary"]:
                    st.info(f"📈 {finding}")
    
    render_generic_content(agent_result, data)


def render_risk_content(agent_result: dict[str, Any], data: dict[str, Any]):
    """Render risk assessment tab content."""
    render_section_header("⚠️ Risk Assessment", description="Supply chain vulnerabilities and mitigation")
    
    # Metrics
    if data:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("🔗 Single Source Items", f"{data.get('single_source_count', 0):,}")
        with col2:
            st.metric("❌ Out of Stock", f"{data.get('out_of_stock_count', 0):,}")
        with col3:
            st.metric("⏱️ High Lead Time", f"{data.get('high_lead_time_count', len(data.get('high_lead_time_items', []))):,}")
        with col4:
            st.metric("📉 Stockout Risk", f"{data.get('high_stockout_risk_count', len(data.get('high_stockout_risk_items', []))):,}")
    
    # Risk Categories
    col1, col2 = st.columns(2)
    
    with col1:
        render_section_header("🔴 High Priority Risks")
        
        if agent_result and agent_result.get("risk_summary", {}).get("high"):
            for risk in agent_result["risk_summary"]["high"]:
                render_risk_item(risk, "high")
        
        if data and data.get("high_stockout_risk_items"):
            for item in data["high_stockout_risk_items"]:
                render_risk_item(
                    f"Stockout risk: {item.get('sku')} - Stock: {item.get('stock_levels', 0)}",
                    "high"
                )
    
    with col2:
        render_section_header("🟡 Medium Priority Risks")
        
        has_medium_risks = False
        if agent_result and agent_result.get("risk_summary", {}).get("medium"):
            for risk in agent_result["risk_summary"]["medium"]:
                render_risk_item(risk, "medium")
                has_medium_risks = True
        
        # Show from data if agent didn't provide
        if not has_medium_risks and data:
            # Check for medium risk items from data
            if data.get("single_source_items"):
                for item in data["single_source_items"][:5]:
                    render_risk_item(
                        f"Single supplier: {item.get('sku')} - {item.get('supplier_name')}",
                        "medium"
                    )
                    has_medium_risks = True
        
        if not has_medium_risks:
            st.info("✅ No medium priority risks identified")
    
    # Supplier Concentration
    if data and data.get("supplier_concentration"):
        render_section_header("📊 Supplier Concentration")
        fig = create_pie_chart(data["supplier_concentration"], title="Revenue by Supplier")
        st.plotly_chart(fig, width='stretch')
    
    # Statistical Analysis Section (NEW)
    if agent_result and agent_result.get("statistical_analysis"):
        stats = agent_result["statistical_analysis"]
        
        # Only show if we have actual results
        if stats.get("summary") or stats.get("anomaly_detection"):
            render_section_header("📊 Statistical Analysis", description="Z-score anomaly detection results")
            
            # Show anomaly detection results
            if stats.get("anomaly_detection"):
                cols = st.columns(len(stats["anomaly_detection"]))
                for i, (col_name, result) in enumerate(stats["anomaly_detection"].items()):
                    with cols[i]:
                        display_name = col_name.replace("_", " ").title()
                        anomaly_count = result.get("anomalies_found", 0)
                        pct = result.get("anomaly_percentage", 0)
                        
                        # Color based on anomaly count
                        if anomaly_count > 10:
                            st.metric(
                                label=f"🔴 {display_name}",
                                value=f"{anomaly_count} anomalies",
                                delta=f"{pct}% of data"
                            )
                        elif anomaly_count > 0:
                            st.metric(
                                label=f"🟡 {display_name}",
                                value=f"{anomaly_count} anomalies",
                                delta=f"{pct}% of data"
                            )
                        else:
                            st.metric(
                                label=f"🟢 {display_name}",
                                value="No anomalies",
                                delta="Normal"
                            )
            
            # Show summary findings
            if stats.get("summary"):
                for finding in stats["summary"]:
                    st.info(f"📈 {finding}")
    
    render_generic_content(agent_result, data)


def render_procurement_content(agent_result: dict[str, Any], data: dict[str, Any]):
    """Render procurement planning tab content."""
    render_section_header("📋 Procurement Planning", description="Order recommendations and optimization")
    
    # Metrics
    if data:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            proc_value = data.get('total_procurement_value', 0)
            st.metric("💵 Procurement Value", f"${proc_value/1_000_000_000:.2f}B")
        with col2:
            st.metric("📦 Avg Order Qty", f"{data.get('avg_order_quantity', 0):.0f}")
        with col3:
            st.metric("🚨 Urgent Items", f"{data.get('urgent_procurement_count', len(data.get('urgent_procurement_items', []))):,}")
        with col4:
            st.metric("💰 Cost Savings Opps", f"{data.get('overpriced_count', len(data.get('overpriced_items', []))):,}")
    
    # Urgent Procurement
    if data and data.get("urgent_procurement_items"):
        render_section_header("🚨 Urgent Procurement Needs")
        df = pd.DataFrame(data["urgent_procurement_items"])
        render_styled_dataframe(df)
    
    # Procurement Plan
    if agent_result and agent_result.get("procurement_plan"):
        plan = agent_result["procurement_plan"]
        
        col1, col2 = st.columns(2)
        
        with col1:
            render_section_header("📦 Recommended Orders")
            if plan.get("urgent_orders"):
                for order in plan["urgent_orders"]:
                    st.markdown(f"""
                        <div style="
                            background: #1e293b;
                            border: 1px solid #334155;
                            border-radius: 8px;
                            padding: 0.75rem;
                            margin-bottom: 0.5rem;
                        ">
                            <p style="color: #f8fafc; font-weight: 600; margin: 0 0 0.25rem;">
                                {order.get('sku')} - {order.get('product_type')}
                            </p>
                            <p style="color: #94a3b8; margin: 0; font-size: 0.85rem;">
                                Qty: {order.get('quantity')} | ${order.get('unit_price', 0):.2f}/unit
                            </p>
                            <p style="color: #94a3b8; margin: 0; font-size: 0.85rem;">
                                Lead Time: {order.get('lead_time')} days | Priority: <span style="color: #ef4444;">{order.get('priority')}</span>
                            </p>
                        </div>
                    """, unsafe_allow_html=True)
        
        with col2:
            render_section_header("💰 Bulk Purchase Opportunities")
            if plan.get("bulk_opportunities"):
                for opp in plan["bulk_opportunities"]:
                    st.markdown(f"""
                        <div style="
                            background: #1e293b;
                            border: 1px solid #334155;
                            border-radius: 8px;
                            padding: 0.75rem;
                            margin-bottom: 0.5rem;
                        ">
                            <p style="color: #f8fafc; font-weight: 600; margin: 0 0 0.25rem;">
                                {opp.get('sku')} - {opp.get('product_type')}
                            </p>
                            <p style="color: #94a3b8; margin: 0; font-size: 0.85rem;">
                                Monthly Volume: {opp.get('monthly_sales', 0):,}
                            </p>
                            <p style="color: #94a3b8; margin: 0; font-size: 0.85rem;">
                                Potential Discount: <span style="color: #10b981;">{opp.get('potential_discount')}</span>
                            </p>
                        </div>
                    """, unsafe_allow_html=True)
    
    render_generic_content(agent_result, data)
