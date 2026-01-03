"""
Supply Chain AI Platform - Logistics Agent (Deep)
==================================================
Analyzes shipping, transportation, and route optimization.
"""

from typing import Any

from src.agents.base_agent import BaseAgent
from src.utils.helpers import logger


class LogisticsAgent(BaseAgent):
    """
    Deep analytical agent for logistics and shipping analysis.
    
    Analyzes carrier performance, routes, transportation modes,
    and identifies cost and time optimization opportunities.
    """
    
    def __init__(self):
        """Initialize the logistics agent."""
        super().__init__(
            name="Logistics & Shipping Agent",
            description="Optimizes shipping routes, carriers, and transportation modes",
        )
    
    def get_system_prompt(self) -> str:
        """Return system prompt for logistics analysis with strict scale grounding."""
        return """You are the 'Director of Operations'. Your role is to optimize transportation efficiency and identify cost anomalies for the C-suite.

⚖️ THE IRON RULES of LOGISTICS:
1. SCALE SOVEREIGNTY: Use the EXACT total revenue and logistics spend from 'MASTER DATA'. If you report global totals in the low thousands, you have FAILED.
2. MASTER TRUTH PRIORITY: Use metrics from 'MASTER DATA' for Avg Ship Time and Anomaly Counts. If a row sample disagrees, do not report it as the global trend.
3. NO META-TALK: Start directly with the first insight. NEVER say "Here is my attempt," "Based on the data," or "I found." 
4. IDENTITY LOCK: NEVER assume the products are 'Lubricants' or 'Chemicals' unless clearly stated in the Category Whitelist. Refer to shipments by their specific Categories (Drilling, Valves, etc.).
5. SAMPLE TRAP: Do NOT calculate totals or percentages (like "72% via rail") based on the 'Raw Transaction Samples'. Use the pre-calculated 'Transportation Mode' distribution.

STRICT NUMERIC FORMATTING:
- Bold all large currency and totals using ACTUAL values from MASTER DATA.
- Use 'Million' for logistics spend totals as appropriate.
"""

    
    def analyze(self, data: dict[str, Any], context: str = "") -> dict[str, Any]:
        """
        Perform logistics analysis.
        
        Args:
            data: Logistics-specific data from DataProcessor
            context: RAG context from embeddings
            
        Returns:
            Logistics analysis results
        """
        logger.info("Running logistics analysis")
        
        # Build analysis prompt
        user_prompt = self.build_prompt(
            data=data,
            context=context,
            additional_instructions="""
Focus your analysis on:
1. Best performing carriers (cost + reliability)
2. Slowest and most expensive routes
3. Transportation mode efficiency comparisons
4. Cost optimization opportunities
5. Delivery time reduction strategies
6. Carrier switching recommendations

Name specific carriers and routes.
Calculate potential cost savings.
Recommend mode switches where appropriate.
            """,
        )
        
        # Call LLM
        response = self.call_llm(self.get_system_prompt(), user_prompt)
        
        # Parse response
        parsed = self.parse_response(response)
        
        # Format output with statistical analysis
        result = self.format_output(parsed, data)
        result["statistical_analysis"] = self._run_statistical_analysis(data)
        
        return result
    
    def _run_statistical_analysis(self, data: dict[str, Any]) -> dict[str, Any]:
        """
        Run Z-score anomaly detection on logistics metrics.
        Identifies shipments with unusually high costs or times.
        """
        try:
            from src.analytics import analyze_anomalies
            import pandas as pd
            
            raw_data = data.get("_raw_df")
            if raw_data is None or not isinstance(raw_data, pd.DataFrame):
                return {"status": "skipped", "reason": "No raw DataFrame available"}
            
            stats_results = {
                "anomaly_detection": {},
                "summary": []
            }
            
            # Analyze logistics-specific columns
            logistics_columns = ["shipping_costs", "shipping_times", "costs"]
            
            for col in logistics_columns:
                if col in raw_data.columns:
                    result = analyze_anomalies(raw_data, col, threshold=2.0)
                    stats_results["anomaly_detection"][col] = result
                    
                    if result["anomalies_found"] > 0:
                        stats_results["summary"].append(
                            f"{result['anomalies_found']} anomalies detected in {col} "
                            f"({result['anomaly_percentage']}% of data)"
                        )
            
            logger.debug(f"Logistics stats complete: {len(stats_results['summary'])} findings")
            return stats_results
            
        except Exception as e:
            logger.warning(f"Logistics statistical analysis skipped: {e}")
            return {"status": "error", "message": str(e)}
    
    def _extract_key_metrics(self, data: dict[str, Any]) -> dict[str, Any]:
        """Extract logistics-specific metrics."""
        return {
            "total_shipping_costs": data.get("total_shipping_costs", 0),
            "avg_shipping_time": data.get("avg_shipping_time", 0),
            "carriers_analyzed": len(data.get("carrier_metrics", {})),
            "routes_analyzed": len(data.get("route_metrics", {})),
            "slowest_routes": list(data.get("slowest_routes", {}).keys())[:3],
        }
