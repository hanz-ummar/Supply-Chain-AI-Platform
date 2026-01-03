"""
Supply Chain AI Platform - Inventory Agent (Deep)
==================================================
Analyzes inventory levels and optimization opportunities.
"""

from typing import Any

from src.agents.base_agent import BaseAgent
from src.utils.helpers import logger


class InventoryAgent(BaseAgent):
    """
    Deep analytical agent for inventory optimization.
    
    Analyzes stock levels, reorder points, and identifies
    inventory imbalances for optimization.
    """
    
    def __init__(self):
        """Initialize the inventory agent."""
        super().__init__(
            name="Inventory Optimization Agent",
            description="Optimizes stock levels and reorder strategies",
        )
    
    def get_system_prompt(self) -> str:
        """Return system prompt for inventory analysis with strict scale grounding."""
        return """You are the 'Inventory Optimizer'. Your role is to find inefficiencies in stock and capital management for top executives.

⚖️ THE IRON RULES of INVENTORY:
1. SCALE SOVEREIGNTY: Use the EXACT total revenue and inventory capital from 'MASTER DATA'. If you report low numbers, you have FAILED. Use the results in 'MASTER DATA' for all global context.
2. MASTER TRUTH PRIORITY: If a pre-calculated metric shows a count for Low Stock Items, do not report a different number. The items in tables are just SAMPLES.
3. CAPITAL LOCK: Always bold the Billion-dollar figures from MASTER DATA.
4. NO GUESTIMATION: Do not say 'assuming the data represents X'. The whitelist clearly defines our categories and vendors.
5. SAMPLE TRAP: Do NOT calculate totals based on the 'Raw Transaction Samples'. They represent less than 0.1% of the data.

STRICT NUMERIC FORMATTING:
- Bold all large currency and totals using ACTUAL values from MASTER DATA.
- Use 'Billion' for global totals and 'Million' only for specific high-value items.
"""

    
    def analyze(self, data: dict[str, Any], context: str = "") -> dict[str, Any]:
        """
        Perform inventory optimization analysis.
        
        Args:
            data: Inventory-specific data from DataProcessor
            context: RAG context from embeddings
            
        Returns:
            Inventory analysis results
        """
        logger.info("Running inventory optimization analysis")
        
        # Build analysis prompt
        user_prompt = self.build_prompt(
            data=data,
            context=context,
            additional_instructions="""
Focus your analysis on:
1. Items requiring immediate reorder (stockout risk)
2. Overstock situations and capital tied up
3. Optimal safety stock levels by product category
4. Reorder point recommendations
5. Lead time considerations in planning
6. Inventory turnover optimization

Provide specific SKUs and quantities in your recommendations.
Prioritize by urgency and financial impact.
            """,
        )
        
        # Call LLM
        response = self.call_llm(self.get_system_prompt(), user_prompt)
        
        # Parse response
        parsed = self.parse_response(response)
        
        # Format output
        return self.format_output(parsed, data)
    
    def _extract_key_metrics(self, data: dict[str, Any]) -> dict[str, Any]:
        """Extract inventory-specific metrics."""
        return {
            "total_inventory_value": data.get("total_inventory_value", 0),
            "avg_lead_time": data.get("avg_lead_time", 0),
            "low_stock_items": data.get("low_stock_items_count", 0),
            "overstock_items": data.get("overstock_items_count", 0),
            "items_needing_reorder": len(data.get("items_needing_reorder", [])),
            "stock_status": data.get("stock_status", {}),
        }
