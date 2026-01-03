"""
Supply Chain AI Platform - LlamaIndex Tools
============================================
Defines LlamaIndex tool wrappers for all agents.
"""

from typing import Any, Callable

from llama_index.core.tools import FunctionTool

from src.agents.deep.forecast_agent import ForecastAgent
from src.agents.deep.inventory_agent import InventoryAgent
from src.agents.deep.supplier_agent import SupplierAgent
from src.agents.deep.logistics_agent import LogisticsAgent
from src.agents.deep.manufacturing_agent import ManufacturingAgent
from src.agents.deep.risk_agent import RiskAgent
from src.agents.deep.procurement_agent import ProcurementAgent
from src.agents.shallow.validation_agent import ValidationAgent
from src.agents.shallow.summary_agent import SummaryAgent
from src.data.embedder import get_embedding_pipeline
from src.utils.helpers import logger


class ToolRegistry:
    """
    Registry for all LlamaIndex tools.
    
    Provides tool definitions for each agent and manages
    the relationship between tools and data.
    """
    
    def __init__(self):
        """Initialize the tool registry with all agents."""
        self.agents = {
            "forecast": ForecastAgent(),
            "inventory": InventoryAgent(),
            "supplier": SupplierAgent(),
            "logistics": LogisticsAgent(),
            "manufacturing": ManufacturingAgent(),
            "risk": RiskAgent(),
            "procurement": ProcurementAgent(),
            "validation": ValidationAgent(),
            "summary": SummaryAgent(),
        }
        
        self.embedding_pipeline = None
        self._data_cache = {}
        
        logger.info(f"ToolRegistry initialized with {len(self.agents)} agents")
    
    def set_data(self, agent_type: str, data: dict[str, Any]) -> None:
        """
        Cache data for a specific agent.
        
        Args:
            agent_type: Agent identifier
            data: Data to cache
        """
        self._data_cache[agent_type] = data
    
    def set_all_data(self, all_data: dict[str, dict[str, Any]]) -> None:
        """
        Cache data for all agents.
        
        Args:
            all_data: Dict of agent_type -> data
        """
        self._data_cache = all_data
    
    def get_context(self, agent_type: str) -> str:
        """
        Get RAG context for an agent.
        
        Args:
            agent_type: Agent identifier
            
        Returns:
            Context string from vector search
        """
        if self.embedding_pipeline is None:
            try:
                self.embedding_pipeline = get_embedding_pipeline()
            except Exception as e:
                logger.warning(f"Could not get embedding pipeline: {e}")
                return ""
        
        try:
            return self.embedding_pipeline.get_context_for_agent(agent_type)
        except Exception as e:
            logger.warning(f"Could not get context for {agent_type}: {e}")
            return ""
    
    def run_agent(self, agent_type: str) -> dict[str, Any]:
        """
        Run a specific agent with cached data and context.
        
        Args:
            agent_type: Agent identifier
            
        Returns:
            Agent analysis results
        """
        agent = self.agents.get(agent_type)
        if agent is None:
            return {"error": f"Unknown agent type: {agent_type}"}
        
        data = self._data_cache.get(agent_type, {})
        context = self.get_context(agent_type)
        
        try:
            result = agent.analyze(data, context)
            return result
        except Exception as e:
            logger.error(f"Agent {agent_type} failed: {e}")
            return {"error": str(e), "agent_name": agent_type}
    
    def get_tools(self) -> list[FunctionTool]:
        """
        Get LlamaIndex FunctionTools for all agents.
        
        Returns:
            List of FunctionTool objects
        """
        tools = []
        
        # Forecast Tool
        tools.append(FunctionTool.from_defaults(
            fn=lambda: self.run_agent("forecast"),
            name="forecast_analysis",
            description="Analyze demand patterns and generate sales forecasts. "
                       "Use this for questions about sales trends, demand prediction, "
                       "and revenue forecasting.",
        ))
        
        # Inventory Tool
        tools.append(FunctionTool.from_defaults(
            fn=lambda: self.run_agent("inventory"),
            name="inventory_optimization",
            description="Analyze inventory levels and optimize stock. "
                       "Use this for questions about stock levels, reorder points, "
                       "safety stock, and inventory turnover.",
        ))
        
        # Supplier Tool
        tools.append(FunctionTool.from_defaults(
            fn=lambda: self.run_agent("supplier"),
            name="supplier_analysis",
            description="Evaluate supplier performance and relationships. "
                       "Use this for questions about supplier quality, lead times, "
                       "and vendor management.",
        ))
        
        # Logistics Tool
        tools.append(FunctionTool.from_defaults(
            fn=lambda: self.run_agent("logistics"),
            name="logistics_analysis",
            description="Analyze shipping and transportation efficiency. "
                       "Use this for questions about carriers, routes, "
                       "shipping costs, and delivery times.",
        ))
        
        # Manufacturing Tool
        tools.append(FunctionTool.from_defaults(
            fn=lambda: self.run_agent("manufacturing"),
            name="manufacturing_analysis",
            description="Analyze production efficiency and quality. "
                       "Use this for questions about defect rates, production costs, "
                       "and quality control.",
        ))
        
        # Risk Tool
        tools.append(FunctionTool.from_defaults(
            fn=lambda: self.run_agent("risk"),
            name="risk_assessment",
            description="Identify and assess supply chain risks. "
                       "Use this for questions about vulnerabilities, "
                       "risk mitigation, and contingency planning.",
        ))
        
        # Procurement Tool
        tools.append(FunctionTool.from_defaults(
            fn=lambda: self.run_agent("procurement"),
            name="procurement_planning",
            description="Generate procurement plans and recommendations. "
                       "Use this for questions about what to order, "
                       "when to order, and from which suppliers.",
        ))
        
        return tools
    
    def run_all_agents(self) -> dict[str, dict[str, Any]]:
        """
        Run all deep analytical agents in parallel for faster execution.
        
        Uses limited parallelism (3 workers) to avoid overwhelming Ollama,
        with retry logic for failed agents.
        
        Returns:
            Dict of agent_type -> results
        """
        from concurrent.futures import ThreadPoolExecutor, as_completed
        import time
        
        results = {}
        failed_agents = []
        
        # Agents that can run in parallel (independent of each other)
        parallel_agents = [
            "forecast",
            "inventory", 
            "supplier",
            "logistics",
            "manufacturing",
            "risk",
            "procurement",
        ]
        
        # Limit parallel workers to avoid RAM contention and timeouts
        # With limited RAM, 2 concurrent LLM calls is safer
        max_workers = 2
        
        start_time = time.time()
        logger.info(f"Starting parallel execution of {len(parallel_agents)} agents (max {max_workers} concurrent)...")
        
        # Run agents in parallel using ThreadPoolExecutor with limited workers
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all agent tasks
            future_to_agent = {
                executor.submit(self.run_agent, agent_type): agent_type 
                for agent_type in parallel_agents
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_agent):
                agent_type = future_to_agent[future]
                try:
                    result = future.result()
                    # Check if the agent returned an error (e.g., timeout)
                    if result.get("error") or "Error:" in str(result.get("analysis", "")):
                        logger.warning(f"⚠ {agent_type} agent had issues, will retry")
                        failed_agents.append(agent_type)
                    else:
                        logger.info(f"✓ {agent_type} agent completed")
                    results[agent_type] = result
                except Exception as e:
                    logger.error(f"✗ {agent_type} agent failed: {e}")
                    failed_agents.append(agent_type)
                    results[agent_type] = {"error": str(e), "agent_name": agent_type}
        
        parallel_time = time.time() - start_time
        logger.info(f"Initial parallel run completed in {parallel_time:.1f}s")
        
        # Retry failed agents sequentially (one at a time to ensure success)
        if failed_agents:
            logger.info(f"Retrying {len(failed_agents)} failed agents sequentially...")
            for agent_type in failed_agents:
                try:
                    logger.info(f"Retrying {agent_type} agent...")
                    result = self.run_agent(agent_type)
                    if not result.get("error"):
                        results[agent_type] = result
                        logger.info(f"✓ {agent_type} agent retry succeeded")
                    else:
                        logger.warning(f"⚠ {agent_type} agent retry still failed")
                except Exception as e:
                    logger.error(f"✗ {agent_type} agent retry failed: {e}")
        
        agents_time = time.time() - start_time
        logger.info(f"All agents completed in {agents_time:.1f}s")
        
        # Run summary agent sequentially (depends on all other results)
        logger.info("Running summary agent...")
        summary_start = time.time()
        summary_agent = self.agents["summary"]
        results["summary"] = summary_agent.analyze(results)
        summary_time = time.time() - summary_start
        logger.info(f"Summary agent completed in {summary_time:.1f}s")
        
        total_time = time.time() - start_time
        minutes = int(total_time // 60)
        seconds = int(total_time % 60)
        logger.info(f"Total analysis time: {minutes} minutes {seconds} seconds")
        
        return results


# Singleton instance
_tool_registry: ToolRegistry | None = None


def get_tool_registry() -> ToolRegistry:
    """Get or create tool registry singleton."""
    global _tool_registry
    if _tool_registry is None:
        _tool_registry = ToolRegistry()
    return _tool_registry
