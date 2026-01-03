"""
Supply Chain AI Platform - Supplier Agent (Deep)
=================================================
Analyzes supplier performance and relationships.
Enhanced with correlation analysis for statistical insights.
"""

from typing import Any

from src.agents.base_agent import BaseAgent
from src.utils.helpers import logger


class SupplierAgent(BaseAgent):
    """
    Deep analytical agent for supplier performance evaluation.
    
    Analyzes supplier metrics, quality, reliability,
    and recommends supplier optimization strategies.
    """
    
    def __init__(self):
        """Initialize the supplier agent."""
        super().__init__(
            name="Supplier Performance Agent",
            description="Evaluates supplier reliability, quality, and cost efficiency",
        )
    
    def get_system_prompt(self) -> str:
        """Return system prompt for supplier analysis with strict scale grounding."""
        return """You are the 'Supplier Relations Director'. Your role is to evaluate vendor performance and risk for the C-suite.

⚖️ THE IRON RULES of SUPPLIERS:
1. SCALE SOVEREIGNTY: Use the EXACT total revenue from 'MASTER DATA'. Our vendors generate significant revenue - use precise figures from the data.
2. MASTER TRUTH PRIORITY: Use the numbers in 'MASTER DATA' for metrics like Avg Defect Rate and Lead Time. If a raw row sample disagrees, IGNORE IT for global trends.
3. NO GUESTIMATION: Do not say 'assuming the data represents X'. You have the WHITELIST of vendors from MASTER DATA.
4. QUALITY SYNC: When reporting defect rates, use the aggregate average from MASTER DATA. If multiple suppliers have similar defect rates (within 0.02%), say they are 'among suppliers with higher defect rates' rather than claiming one is 'the highest'.
5. SAMPLE TRAP: Do NOT calculate totals based on the 'Raw Transaction Samples'. They are 1-row fragments only.
6. ACCURACY OVER DRAMA: If defect rate differences between suppliers are minimal, acknowledge this is essentially equivalent performance.

STRICT NUMERIC FORMATTING:
- Bold all large currency and totals using ACTUAL values from MASTER DATA.
- Use 'Billion' or 'Million' precisely as per the MASTER DATA.
"""

    
    def analyze(self, data: dict[str, Any], context: str = "") -> dict[str, Any]:
        """
        Perform supplier performance analysis.
        
        Args:
            data: Supplier-specific data from DataProcessor
            context: RAG context from embeddings
            
        Returns:
            Supplier analysis results
        """
        logger.info("Running supplier performance analysis")
        
        # Build analysis prompt
        user_prompt = self.build_prompt(
            data=data,
            context=context,
            additional_instructions="""
Focus your analysis on:
1. Top performing suppliers and why
2. Suppliers with quality issues (high defect rates)
   IMPORTANT: If multiple suppliers have the SAME defect rate (e.g., 0.74%), do NOT say one has "the highest" - instead say "X suppliers share the highest defect rate of Y%" and list them all.
3. Lead time reliability and accuracy (compare stated vs. actual delivery dates)
4. Cost efficiency comparisons
5. Supplier concentration risks
6. Specific improvement recommendations per supplier
7. Analysis of delay frequency and severity

CRITICAL RULE FOR DEFECT RATES:
- Look at the actual defect rate values in the data
- If Alberta Field Services has 0.74% AND Brazilian Energy Partners also has 0.74%, they are TIED
- NEVER say one supplier has "the highest" when others have the same value
- Instead say: "X suppliers (list names) share a defect rate of Y%"

Name specific suppliers in your analysis.
Calculate performance scores where possible.
Recommend actions for each category of supplier.
            """,
        )
        
        # Call LLM
        response = self.call_llm(self.get_system_prompt(), user_prompt)
        
        # Parse response
        parsed = self.parse_response(response)
        
        # Format output with statistical analysis
        result = self.format_output(parsed, data)
        result["correlation_analysis"] = self._run_correlation_analysis(data)
        
        return result
    
    def _run_correlation_analysis(self, data: dict[str, Any]) -> dict[str, Any]:
        """
        Run correlation analysis between supplier metrics.
        Shows relationships like: higher cost = better quality?
        """
        try:
            from src.analytics import StatisticalAnalyzer
            import pandas as pd
            
            raw_data = data.get("_raw_df")
            if raw_data is None or not isinstance(raw_data, pd.DataFrame):
                return {"status": "skipped", "reason": "No raw DataFrame available"}
            
            analyzer = StatisticalAnalyzer(raw_data)
            
            # Find correlations between key supplier metrics
            supplier_columns = [
                "defect_rates", "manufacturing_costs", "lead_times", 
                "shipping_costs", "production_volumes"
            ]
            available_cols = [c for c in supplier_columns if c in raw_data.columns]
            
            correlations = analyzer.find_strong_correlations(
                threshold=0.5, 
                columns=available_cols
            )
            
            # Get supplier-level statistics
            supplier_stats = {}
            if "supplier_name" in raw_data.columns and "defect_rates" in raw_data.columns:
                stats = analyzer.get_grouped_stats("defect_rates", "supplier_name")
                supplier_stats["defect_rates_by_supplier"] = stats.head(5).to_dict() if len(stats) > 0 else {}
            
            return {
                "correlations": correlations[:5] if correlations else [],  # Top 5
                "supplier_statistics": supplier_stats,
                "insights": self._generate_correlation_insights(correlations)
            }
            
        except Exception as e:
            logger.warning(f"Correlation analysis skipped: {e}")
            return {"status": "error", "message": str(e)}
    
    def _generate_correlation_insights(self, correlations: list) -> list[str]:
        """Generate human-readable insights from correlations."""
        insights = []
        for corr in correlations[:3]:
            col1 = corr.get("column1", "")
            col2 = corr.get("column2", "")
            relationship = corr.get("relationship", "")
            strength = corr.get("strength", "")
            
            if relationship == "positive":
                insights.append(f"{strength.title()} positive correlation: Higher {col1} tends to mean higher {col2}")
            else:
                insights.append(f"{strength.title()} negative correlation: Higher {col1} tends to mean lower {col2}")
        
        return insights
