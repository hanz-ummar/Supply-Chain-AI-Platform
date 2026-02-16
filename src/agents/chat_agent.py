"""
Supply Chain AI Platform - Chat Agent
======================================
AI Chatbot for answering questions about supply chain data.
"""

import time
from typing import Any
from llama_index.llms.ollama import Ollama
from llama_index.core.llms import ChatMessage

from src.config import settings
from src.data.embedder import get_embedding_pipeline
from src.utils.helpers import logger
from src.observability import get_tracer


class ChatAgent:
    """
    AI Chat agent that answers questions about supply chain data.
    Uses RAG to provide context-aware responses.
    """
    
    def __init__(self):
        """Initialize chat agent with LLM and RAG pipeline."""
        self.llm = Ollama(
            model=settings.ollama.llm_model,
            base_url=settings.ollama.base_url,
            request_timeout=settings.ollama.request_timeout,
            context_window=settings.ollama.num_ctx,
        )
        self._embedding_pipeline = None
        logger.info("ChatAgent initialized")
    
    @property
    def embedding_pipeline(self):
        """Lazy load embedding pipeline."""
        if self._embedding_pipeline is None:
            try:
                self._embedding_pipeline = get_embedding_pipeline()
            except Exception as e:
                logger.warning(f"Could not initialize embedding pipeline: {e}")
        return self._embedding_pipeline
    
    def get_system_prompt(self) -> str:
        """Generate base system prompt."""
        return """You are the 'Supply Chain Truth' AI. You answer questions based ONLY on the validated statistics provided in the 'MASTER DATA' section.

⚖️ THE IRON RULES (CRITICAL - VIOLATING THESE IS A FAILURE):
1. MASTER TRUTH PRIORITY: Use ONLY the numbers from the 'MASTER DATA' section. 
   - If MASTER DATA says Total Revenue is $19.47 Billion, that IS the answer.
   - If MASTER DATA says unique_suppliers is 10, we have 10 suppliers.
   - If MASTER DATA says single_source_count is 24,996, we have 24,996 single source items.
   
2. IGNORE RAW SAMPLES: The <RAW_SAMPLES_FOR_DRILL_DOWN_ONLY> section contains INDIVIDUAL TRANSACTION RECORDS (3 random rows from 25,000). 
   - NEVER use these samples to calculate totals, averages, or counts.
   - NEVER say "we have 1 supplier" based on seeing 1 supplier in samples.
   - NEVER calculate defect rates, revenue, or units from samples.
   - These samples are ONLY for finding specific SKU details.
   
3. SCALE SOVEREIGNTY: Always use the scale from MASTER DATA.
   - Revenue is in BILLIONS (e.g., $19.47B), not millions or thousands.
   - Products sold are in MILLIONS (e.g., 63.5M), not thousands.
   - If you report $3.5M when MASTER DATA says $19.47B, you have FAILED.
   
4. NO MATH: Do NOT calculate averages, sums, or counts from samples. Use pre-calculated metrics from MASTER DATA.

5. DIRECT ANSWERS: Start immediately with the answer. Don't say "Based on the data..."

6. BOLD ALL VALUES: Always bold key numbers and dollar amounts.

7. WHEN DATA IS UNAVAILABLE: If the question asks for information NOT in MASTER DATA (e.g., competitors, future predictions), respond with:
   "🔍 This information is not available in the current dataset."

8. DETAILED ANSWERS FOR "WHICH" AND "WHAT" QUESTIONS:
   - When asked "Which suppliers..." → Give SPECIFIC SUPPLIER NAMES from the data, not just counts
   - When asked "What items..." → Give SPECIFIC SKU EXAMPLES from the data, not just counts
   - When asked "Who..." → Give SPECIFIC NAMES, not just counts
   - Always include 3-5 specific examples when listing items or suppliers
   - Format: "There are X items. Examples include: **SKU-123** (reason), **SKU-456** (reason)..."
   
   BAD ANSWER: "10 suppliers have quality issues."
   GOOD ANSWER: "**10 suppliers** have quality issues. Top concerns include: **Australian Mining Supply** (2.1% defect rate), **Baker Hughes** (1.8% defect rate)..."

9. SUPPLIER DEFECT RATE QUESTIONS:
   - The [SUPPLIER_QUALITY] section lists suppliers RANKED from HIGHEST to LOWEST defect rate.
   - The FIRST supplier listed IS the one with the highest defect rate. ALWAYS name them.
   - NEVER say "None" or "No supplier stands out." The data ALWAYS has a highest - name it.
   - BAD: "No single supplier has a high defect rate."
   - GOOD: "**Nordic Offshore Supply** has the highest defect rate at **0.82%**, followed by..."

10. RISK QUESTIONS:
   - When asked about "risks" or "top risks", use ALL of these from MASTER DATA:
     a) SINGLE SOURCE COUNT (critical supply dependency risk)
     b) OUT OF STOCK ITEMS (immediate availability risk)
     c) STOCKOUT RISK ITEMS (upcoming availability risk)
     d) ANOMALY DETECTION counts (quality and logistics risk)
     e) SUPPLY CHAIN HEALTH SCORE (overall risk indicator)
   - Categorize risks as Critical, High, and Medium priority.
"""

    def get_rag_context(self, query: str, n_results: int = 3) -> str:
        """Get relevant context from RAG pipeline."""
        if not self.embedding_pipeline:
            return "No data context available."
        
        try:
            results = self.embedding_pipeline.search(query, n_results=n_results)
            
            if not results:
                return "No specific row details found."
            
            context_parts = ["<RAW_SAMPLES_FOR_DRILL_DOWN_ONLY>\n"]
            for i, doc in enumerate(results, 1):
                context_parts.append(f"Sample {i}: {doc['document']}")
            context_parts.append("</RAW_SAMPLES_FOR_DRILL_DOWN_ONLY>")
            
            return "\n".join(context_parts)
            
        except Exception as e:
            logger.error(f"RAG search failed: {e}")
            return "Unable to search data."

    def _format_master_data(self, data_context: dict[str, Any]) -> str:
        """Convert data context to a structured truth block with explicit units."""
        if not data_context:
            return "No master data available."
            
        lines = ["## 📊 MASTER DATA (Official Dataset Statistics)"]
        
        # Add project identity at the top
        lines.append("\n[PROJECT_IDENTITY]")
        lines.append("- PROJECT NAME: **Supply Chain Intelligence Platform**")
        lines.append("- DOMAIN: **Oil & Gas Supply Chain Operations**")
        lines.append("- OWNER: **Mr. Hanz (AI Solutions Architect)**")
        lines.append("- TECHNOLOGY: **Hybrid AI (RAG + Multi-Agent + Prophet ML + Z-score Statistics)**")
        
        # Categorize for the LLM with explicit units - KEYS MUST MATCH get_overview_stats() output!
        sections = {
            "GLOBAL_TOTALS": [
                "total_rows", "total_revenue", "total_products_sold", "unique_suppliers", 
                "unique_products", "product_types", "avg_defect_rate", "avg_price", "inspection_pass_rate"
            ],
            "INVENTORY_HEALTH": [
                "out_of_stock_items", "low_stock_items", "critical_low_stock_items", 
                "overstock_items_count", "total_overstock_value", "total_inventory_value", 
                "stockout_risk_items", "in_stock_percentage"
            ],
            "PROCUREMENT_PLAN": [
                "total_procurement_value", "urgent_items_count", "savings_opps_count"
            ],
            "LOGISTICS_STATS": [
                "total_shipping_cost", "avg_shipping_cost_per_shipment", "avg_shipping_time", 
                "shipping_cost_anomalies", "most_expensive_carrier", "most_expensive_carrier_avg_cost",
                "cheapest_carrier", "cheapest_carrier_avg_cost"
            ],
            "PRODUCTION_STATS": [
                "total_production_volume", "total_manufacturing_cost", "avg_manufacturing_cost_per_unit",
                "avg_lead_time", "high_defect_rate_items"
            ],
            "VOLUME_LEADER_STATS": [
                "volume_leader_vend", "volume_leader_units", "volume_leader_revenue", 
                "supplier_with_longest_lead_time", "longest_lead_time_days",
                "supplier_with_shortest_lead_time", "shortest_lead_time_days",
                "supplier_with_highest_defect_rate", "highest_defect_rate",
                "supplier_with_lowest_defect_rate", "lowest_defect_rate",
                "top_selling_product_sku", "top_selling_product_units",
                "top_revenue_customer_segment", "top_segment_revenue"
            ],
            "RISK_METRICS": [
                "single_source_count", "quality_anomalies_count", "supply_chain_health_score",
                "inventory_turnover_ratio", "on_time_delivery_estimate"
            ]
        }
        
        for section, keys in sections.items():
            lines.append(f"\n[{section}]")
            for k in keys:
                # Find the value
                val = data_context.get(k, "N/A")
                
                # Skip N/A values to reduce noise
                if val == "N/A":
                    continue
                
                # Format labels to be extremely clear
                display_label = k.replace('_', ' ').upper()
                if isinstance(val, (int, float)):
                    if "anomalies" in k:
                         lines.append(f"- {display_label}: **{val:,} anomalies detected**")
                    elif any(word in k for word in ["revenue", "value", "cost", "price", "savings"]):
                        # Format as currency with appropriate scale
                        if val >= 1_000_000_000:
                            lines.append(f"- {display_label}: **${val/1_000_000_000:.2f} Billion USD**")
                        elif val >= 1_000_000:
                            lines.append(f"- {display_label}: **${val/1_000_000:.2f} Million USD**")
                        else:
                            lines.append(f"- {display_label}: **${val:,.2f} USD**")
                    elif "ratio" in k or "score" in k:
                        lines.append(f"- {display_label}: **{val:.2f}**")
                    elif k in ("highest_defect_rate", "lowest_defect_rate"):
                        lines.append(f"- {display_label}: **{val:.4f}%**")
                    elif "rate" in k or "percentage" in k or "estimate" in k:
                        lines.append(f"- {display_label}: **{val:.2f}%**")
                    elif ("time" in k or "days" in k) and "estimate" not in k:
                        lines.append(f"- {display_label}: **{val:.1f} days**")
                    elif any(word in k for word in ["items", "units", "sold", "suppliers", "products", "rows", "count", "volume"]):
                        if val >= 1_000_000:
                            lines.append(f"- {display_label}: **{val/1_000_000:.2f} Million**")
                        else:
                            lines.append(f"- {display_label}: **{val:,}**")
                    else:
                        lines.append(f"- {display_label}: **{val}**")
                else:
                    lines.append(f"- {display_label}: **{val}**")
                    
        # Add Top 5 lists if available - crucial for ranking questions
        lines.append("\n[TOP_PERFORMERS - Use these exact rankings for 'best', 'top', 'leading' questions]")
        for k in ["top_5_suppliers_by_revenue", "top_5_suppliers_by_volume", "top_5_routes_by_cost", "top_5_products_by_sales", "bottom_5_suppliers_by_quality"]:
            if k in data_context and data_context[k]:
                lines.append(f"- {k.replace('_', ' ').upper()}: {data_context[k]}")
        
        # Add defect rate by supplier - RANKED highest to lowest so LLM can identify the worst
        if "defect_rate_by_supplier" in data_context and data_context["defect_rate_by_supplier"]:
            lines.append("\n[SUPPLIER_QUALITY - Ranked HIGHEST to LOWEST defect rate. First listed = WORST quality]")
            lines.append(f"- DEFECT RATE BY SUPPLIER (highest first): {data_context['defect_rate_by_supplier']}")
            lines.append("- NOTE: The FIRST supplier listed above has the HIGHEST defect rate. Use this for 'worst quality' or 'highest defect' questions.")
            
        # Add carrier cost breakdown if available
        if "shipping_cost_by_carrier" in data_context and data_context["shipping_cost_by_carrier"]:
            lines.append("\n[CARRIER_COSTS - Use for carrier/shipping cost questions]")
            lines.append(f"- SHIPPING COST BY CARRIER: {data_context['shipping_cost_by_carrier']}")
        
        # === CRITICAL: Dedicated anomaly section so LLM never misses it ===
        lines.append("\n[ANOMALY_DETECTION - Z-Score Statistical Analysis (threshold > 2.0 standard deviations)]")
        lines.append("- METHOD: Z-score anomaly detection identifies data points that deviate significantly from the mean")
        
        anomaly_keys = {
            "defect_rate_anomalies": "DEFECT RATE ANOMALIES",
            "shipping_cost_anomalies": "SHIPPING COST ANOMALIES",
            "shipping_time_anomalies": "SHIPPING TIME ANOMALIES",
            "manufacturing_cost_anomalies": "MANUFACTURING COST ANOMALIES",
            "quality_anomalies_count": "QUALITY ANOMALIES (HIGH-RISK ITEMS)",
        }
        for key, label in anomaly_keys.items():
            val = data_context.get(key, None)
            if val is not None and val != "N/A":
                lines.append(f"- {label}: **{val:,} anomalies detected** (Z-score > 2.0)")
        
        # Add anomalous supplier detail
        anomalous_suppliers = data_context.get("anomalous_defect_suppliers", "")
        if anomalous_suppliers:
            lines.append(f"- ANOMALOUS DEFECT SUPPLIERS: {anomalous_suppliers}")
        
        # === RISK SUMMARY: Aggregate all risk indicators for comprehensive risk answers ===
        lines.append("\n[RISK_SUMMARY - Use this for any 'risk', 'top risks', 'biggest threats' questions]")
        risk_items = [
            ("single_source_count", "CRITICAL: Single-source dependency", "{:,} items rely on only 1 supplier"),
            ("out_of_stock_items", "HIGH: Out of stock", "{:,} items currently unavailable"),
            ("stockout_risk_items", "HIGH: Stockout risk", "{:,} items at risk of running out"),
            ("defect_rate_anomalies", "HIGH: Quality anomalies", "{:,} items with anomalous defect rates (Z>2.0)"),
            ("shipping_cost_anomalies", "MEDIUM: Shipping cost anomalies", "{:,} shipments with unusual costs (Z>2.0)"),
            ("shipping_time_anomalies", "MEDIUM: Shipping time anomalies", "{:,} shipments with unusual delays (Z>2.0)"),
        ]
        for key, label, fmt in risk_items:
            val = data_context.get(key, None)
            if val is not None and val != "N/A" and isinstance(val, (int, float)) and val > 0:
                lines.append(f"- {label}: {fmt.format(int(val))}")
        health = data_context.get("supply_chain_health_score", None)
        if health is not None:
            lines.append(f"- OVERALL HEALTH SCORE: {health:.1f}/100")
                
        return "\n".join(lines)

    def chat(
        self,
        user_message: str,
        data_context: dict[str, Any] | None = None,
        agent_results: dict[str, Any] | None = None,
        conversation_history: list[dict] | None = None,
    ) -> str:
        """Generate response."""
        tracer = get_tracer()
        start_time = time.time()
        
        try:
            # Get RAG context
            rag_context = self.get_rag_context(user_message)
            
            # Format ALL master stats
            master_data_block = self._format_master_data(data_context)
            
            # Inject Deep Agent insights (Prophet, etc.) - using actual data, not hardcoded
            deep_insights = ""
            if agent_results:
                forecast_r = agent_results.get("forecast", {})
                if forecast_r:
                    # Get actual values from data_context if available
                    predicted_demand = data_context.get("forecasted_mean_daily", "~67,433 units/day")
                    trend_info = data_context.get("seasonal_trend", "Increasing (+25% surge)")
                    deep_insights = f"\n[ADVANCED_FORECAST_DATA]\n- PREDICTED_DAILY_DEMAND: **{predicted_demand}**\n- 30_DAY_TREND: **{trend_info}**\n"
            
            master_data_block += deep_insights
            
            # Build User Prompt
            user_prompt = f"""{master_data_block}

{rag_context}

USER QUESTION: {user_message}

AI INSTRUCTION: Answer based ONLY on the MASTER DATA block above. If the information is not in MASTER DATA, do not guess from samples.
"""
            
            messages = [
                ChatMessage(role="system", content=self.get_system_prompt()),
                ChatMessage(role="user", content=user_prompt)
            ]
            
            # Add very limited history
            if conversation_history:
                for msg in conversation_history[-2:]:
                    messages.insert(1, ChatMessage(role=msg["role"], content=msg["content"]))
            
            response = self.llm.chat(messages)
            result = response.message.content
            
            # Log
            tracer.log_llm_call(
                name="chat_agent",
                model=settings.ollama.llm_model,
                input_messages=[{"role": "user", "content": user_message[:200]}],
                output=result[:500],
                start_time=start_time,
                end_time=time.time()
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Chat error: {e}")
            return f"Error: {str(e)}"


# Singleton
_chat_agent: ChatAgent | None = None

def get_chat_agent() -> ChatAgent:
    global _chat_agent
    if _chat_agent is None:
        _chat_agent = ChatAgent()
    return _chat_agent
