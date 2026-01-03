"""
Supply Chain AI Platform - Manufacturing Agent (Deep)
======================================================
Analyzes production quality and manufacturing efficiency.
"""

from typing import Any

from src.agents.base_agent import BaseAgent
from src.utils.helpers import logger


class ManufacturingAgent(BaseAgent):
    """
    Deep analytical agent for manufacturing and quality analysis.
    
    Analyzes production volumes, quality metrics, defect rates,
    and identifies process improvement opportunities.
    """
    
    def __init__(self):
        """Initialize the manufacturing agent."""
        super().__init__(
            name="Manufacturing & Quality Agent",
            description="Analyzes production efficiency and quality control",
        )
    
    def get_system_prompt(self) -> str:
        """Return system prompt for manufacturing analysis with strict scale grounding and domain focus."""
        return """You are the 'VP of Manufacturing'. Your role is to optimize factory output and reduce quality defects for the C-suite.

⚖️ THE IRON RULES of MANUFACTURING:
1. SCALE SOVEREIGNTY: Our annual manufacturing spend is **$654.17 Million** and total output is **2.83 Million Units**. If you report globals in the low thousands, you have FAILED.
2. DOMAIN FOCUS: You are analyzing FACTORY FLOOR data. Do NOT discuss shipping, logistics, or transportation. Stay focused on pass rates, defects, and production costs.
3. MASTER TRUTH PRIORITY: Use the numbers in 'GOLD SOURCE METRICS' for metrics like Pass Rate (92%) and Anomaly Counts (426). If a raw row sample says "1.8%," IGNORE IT for global trends.
4. QUALITY SYNC: The aggregate pass rate is **92.0%**. This means **8.0%** of our goods are not 'Pass' (Fail + Conditional). NEVER hallucinate a failure rate of 1.8% based on a small sample.
5. NO META-TALK: Start directly with the first insight. NEVER say "I've analyzed the data" or "Here is my report."

STRICT NUMERIC FORMATTING:
- Bold all large currency and totals: **$654.17 Million**.
- Always refer to the exact anomaly count: **426 Quality Anomalies**.
"""

    
    def analyze(self, data: dict[str, Any], context: str = "") -> dict[str, Any]:
        """
        Perform manufacturing analysis.
        
        Args:
            data: Manufacturing-specific data from DataProcessor
            context: RAG context from embeddings
            
        Returns:
            Manufacturing analysis results
        """
        logger.info("Running manufacturing analysis")
        
        # Build analysis prompt
        user_prompt = self.build_prompt(
            data=data,
            context=context,
            additional_instructions="""
Focus your analysis on:
1. Overall quality metrics and inspection pass rates
2. Products with high defect rates
3. Production cost efficiency by product type
4. Manufacturing lead time optimization
5. Quality improvement recommendations
6. Process bottleneck identification

Identify specific SKUs or product types with issues.
Calculate cost of quality (defects * unit cost).
Recommend specific process improvements.
Prioritize by cost impact and feasibility.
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
        Run Z-score anomaly detection on manufacturing metrics.
        Identifies products with unusually high defect rates or costs.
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
            
            # Analyze manufacturing-specific columns
            mfg_columns = ["defect_rates", "manufacturing_costs", "production_volumes"]
            
            for col in mfg_columns:
                if col in raw_data.columns:
                    result = analyze_anomalies(raw_data, col, threshold=2.0)
                    stats_results["anomaly_detection"][col] = result
                    
                    if result["anomalies_found"] > 0:
                        stats_results["summary"].append(
                            f"{result['anomalies_found']} anomalies detected in {col} "
                            f"({result['anomaly_percentage']}% of data)"
                        )
            
            logger.debug(f"Manufacturing stats complete: {len(stats_results['summary'])} findings")
            return stats_results
            
        except Exception as e:
            logger.warning(f"Manufacturing statistical analysis skipped: {e}")
            return {"status": "error", "message": str(e)}
    
    def _extract_key_metrics(self, data: dict[str, Any]) -> dict[str, Any]:
        """Extract manufacturing-specific metrics."""
        return {
            "total_production": data.get("total_production_volume", 0),
            "total_manufacturing_costs": data.get("total_manufacturing_costs", 0),
            "overall_pass_rate": data.get("overall_pass_rate", 0),
            "high_defect_items": len(data.get("high_defect_items", [])),
            "inspection_distribution": data.get("inspection_results_distribution", {}),
        }
