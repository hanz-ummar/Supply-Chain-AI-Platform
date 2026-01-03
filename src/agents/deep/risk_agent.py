"""
Supply Chain AI Platform - Risk Agent (Deep)
=============================================
Identifies and assesses supply chain risks.
Enhanced with Z-score anomaly detection for statistical backing.
"""

from typing import Any

from src.agents.base_agent import BaseAgent
from src.utils.helpers import logger


class RiskAgent(BaseAgent):
    """
    Deep analytical agent for risk assessment.
    
    Identifies supply chain vulnerabilities, supplier risks,
    and recommends mitigation strategies.
    """
    
    def __init__(self):
        """Initialize the risk agent."""
        super().__init__(
            name="Risk Assessment Agent",
            description="Identifies supply chain risks and mitigation strategies",
        )
    
    def get_system_prompt(self) -> str:
        """Return system prompt for risk analysis with strict scale grounding and domain focus."""
        return """You are the 'Chief Risk Officer'. Your role is to identify existential threats and operational vulnerabilities for the C-suite.

⚖️ THE IRON RULES of RISK:
1. SCALE SOVEREIGNTY: Use the EXACT total revenue from 'MASTER DATA'. Report risks in proportion to actual company scale.
2. DOMAIN FOCUS: You are analyzing RISK metrics: Single-Sourced SKUs, Stockouts, Abnormal Lead Times, and Quality Anomalies.
3. MASTER TRUTH PRIORITY: Use the EXACT counts from 'MASTER DATA' for single_source_count, out_of_stock_count, etc. NEVER invent or assume numbers - use what's provided in the data.
4. IDENTITY LOCK: NEVER assume the products are 'Lubricants' or 'Chemicals' unless stated in the Category Whitelist. 
5. NO HALLUCINATION: If the data shows 10 suppliers, do not say "75% are in the Middle East" unless the statistical breakdown explicitly says so.
6. NO PLACEHOLDERS: NEVER use placeholders like 'SKU-234' or 'Company XYZ'. If you don't have a specific example, speak in aggregate category terms.
7. NO STUTTERING: Do not repeat the same recommendation twice. Every action must be unique.

STRICT NUMERIC FORMATTING:
- Bold all critical counts using the ACTUAL values from MASTER DATA (e.g., if single_source_count is 24,996, write **24,996 Single-Sourced Items**).
- Bold all anomaly counts from statistical analysis.
- Use 'Billion' or 'Million' precisely as per the MASTER DATA.
"""

    
    def analyze(self, data: dict[str, Any], context: str = "") -> dict[str, Any]:
        """
        Perform risk assessment analysis.
        
        Args:
            data: Risk-specific data from DataProcessor
            context: RAG context from embeddings
            
        Returns:
            Risk analysis results
        """
        logger.info("Running risk assessment analysis")
        
        # Build analysis prompt
        user_prompt = self.build_prompt(
            data=data,
            context=context,
            additional_instructions="""
Focus your analysis on:
1. Supplier concentration risks (over-reliance on few suppliers)
2. Single source items with no backup suppliers (use the EXACT count from MASTER DATA single_source_count)
3. Stockout risk items (use the EXACT count from MASTER DATA out_of_stock_count)
4. Quality risks (suppliers with high defect rates)
5. Statistical anomalies in lead times and shipping costs

Assign risk levels (High, Medium, Low) to each category.
Quantify potential financial impact based on the ACTUAL revenue from MASTER DATA.
Provide specific mitigation strategies for top exposure areas.
            """,
        )
        
        # Call LLM
        response = self.call_llm(self.get_system_prompt(), user_prompt)
        
        # Parse response
        parsed = self.parse_response(response)
        
        # Add risk severity classification
        result = self.format_output(parsed, data)
        result["risk_summary"] = self._classify_risks(parsed, data)
        
        # Add statistical anomaly detection
        result["statistical_analysis"] = self._run_statistical_analysis(data)
        
        return result
    
    def _run_statistical_analysis(self, data: dict[str, Any]) -> dict[str, Any]:
        """
        Run Z-score anomaly detection on risk-related metrics.
        Provides quantitative statistical backing for risk findings.
        """
        try:
            from src.analytics import analyze_anomalies
            import pandas as pd
            
            # Get raw DataFrame if available
            raw_data = data.get("_raw_df")
            if raw_data is None or not isinstance(raw_data, pd.DataFrame):
                return {"status": "skipped", "reason": "No raw DataFrame available"}
            
            stats_results = {
                "anomaly_detection": {},
                "summary": []
            }
            
            # Analyze key risk columns
            risk_columns = ["defect_rates", "lead_times", "shipping_costs"]
            
            for col in risk_columns:
                if col in raw_data.columns:
                    result = analyze_anomalies(raw_data, col, threshold=2.0)
                    stats_results["anomaly_detection"][col] = result
                    
                    if result["anomalies_found"] > 0:
                        stats_results["summary"].append(
                            f"{result['anomalies_found']} anomalies detected in {col} "
                            f"({result['anomaly_percentage']}% of data)"
                        )
            
            logger.debug(f"Statistical analysis complete: {len(stats_results['summary'])} findings")
            return stats_results
            
        except Exception as e:
            logger.warning(f"Statistical analysis skipped: {e}")
            return {"status": "error", "message": str(e)}
    
    def _extract_key_metrics(self, data: dict[str, Any]) -> dict[str, Any]:
        """Extract risk-specific metrics."""
        delay_summary = data.get("delay_summary", {})
        return {
            "single_source_count": data.get("single_source_count", 0),
            "out_of_stock_count": data.get("out_of_stock_count", 0),
            "delayed_shipments_count": delay_summary.get("delayed", 0),
            "severely_delayed_count": delay_summary.get("severely_delayed", 0),
            "high_lead_time_items": len(data.get("high_lead_time_items", [])),
            "high_stockout_risk": len(data.get("high_stockout_risk_items", [])),
            "quality_risk_suppliers": len(data.get("suppliers_with_quality_risk", {})),
        }
    
    def _classify_risks(
        self, 
        parsed: dict[str, Any], 
        data: dict[str, Any],
    ) -> dict[str, list[str]]:
        """Classify identified risks by severity."""
        risk_summary = {
            "high": [],
            "medium": [],
            "low": [],
        }
        
        # Auto-classify based on data
        single_source = data.get("single_source_count", 0)
        if single_source > 5000:
            risk_summary["high"].append(f"Extreme Single-Source Vulnerability ({single_source:,} SKUs)")
        elif single_source > 100:
            risk_summary["medium"].append(f"Elevated Single-Source dependency")
        
        oos_count = data.get("out_of_stock_count", 0)
        if oos_count > 1000:
            risk_summary["high"].append(f"Critical Stockout Situation ({oos_count:,} SKUs)")
        elif oos_count > 100:
            risk_summary["medium"].append("Moderate inventory shortages")
        
        supplier_concentration = data.get("supplier_concentration", {})
        for supplier, percentage in supplier_concentration.items():
            if percentage > 20:
                risk_summary["high"].append(f"High concentration on {supplier} ({percentage}%)")
            elif percentage > 15:
                risk_summary["medium"].append(f"Moderate concentration on {supplier}")
        
        quality_risks = data.get("suppliers_with_quality_risk", {})
        for supplier, defect_rate in quality_risks.items():
            if defect_rate > 1:
                risk_summary["high"].append(f"Quality issues with {supplier}")
            elif defect_rate > 0.8:
                risk_summary["medium"].append(f"Elevated defects from {supplier}")
        
        delay_summary = data.get("delay_summary", {})
        severely_delayed = delay_summary.get("severely_delayed", 0)
        if severely_delayed > 500:
            risk_summary["high"].append(f"Critical operational delays: {severely_delayed:,} severely delayed shipments")
        elif severely_delayed > 50:
            risk_summary["medium"].append("Elevated delivery delays identified")
            
        return risk_summary
