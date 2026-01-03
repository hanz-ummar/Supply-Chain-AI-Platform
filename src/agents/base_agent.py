"""
Supply Chain AI Platform - Base Agent
======================================
Abstract base class for all analytical agents.
"""

import time
from abc import ABC, abstractmethod
from typing import Any

from llama_index.llms.ollama import Ollama
from llama_index.core.llms import ChatMessage

from src.config import settings
from src.utils.helpers import logger
from src.observability import get_tracer


class BaseAgent(ABC):
    """
    Abstract base class for supply chain analysis agents.
    
    All agents inherit from this class and implement the analyze() method.
    Provides common LLM interaction and response formatting functionality.
    """
    
    def __init__(self, name: str, description: str):
        """
        Initialize the agent.
        
        Args:
            name: Agent name
            description: Agent description/purpose
        """
        self.name = name
        self.description = description
        self.llm = Ollama(
            model=settings.ollama.llm_model,
            base_url=settings.ollama.base_url,
            request_timeout=settings.ollama.request_timeout,
            context_window=settings.ollama.num_ctx,
        )
        logger.info(f"Initialized agent: {name}")
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt for this agent."""
        pass
    
    @abstractmethod
    def analyze(self, data: dict[str, Any], context: str = "") -> dict[str, Any]:
        """
        Perform analysis on the provided data.
        
        Args:
            data: Processed data relevant to this agent
            context: RAG context from vector search
            
        Returns:
            Analysis results dict
        """
        pass
    
    def build_prompt(
        self,
        data: dict[str, Any],
        context: str = "",
        additional_instructions: str = "",
    ) -> str:
        """Build the analysis prompt with strict data hierarchy."""
        prompt_parts = []
        
        # PART 1: GOLD SOURCE (The Absolute Truth)
        if 'summary' in data:
            prompt_parts.append("## [CRITICAL] GOLD SOURCE METRICS (THE ABSOLUTE TRUTH)")
            prompt_parts.append("You MUST use these exact numbers for all global claims. These are calculated from 10,000 rows.")
            for k, v in data['summary'].items():
                prompt_parts.append(f"- {k.replace('_', ' ').title()}: {v}")
            prompt_parts.append("")

        # PART 2: VALID ENTITIES (The Whitelist)
        if 'valid_entities' in data:
            prompt_parts.append("## VALID ENTITIES WHITELIST (ONLY USE THESE)")
            ve = data['valid_entities']
            prompt_parts.append(f"- Suppliers: {', '.join(ve.get('suppliers', []))}")
            prompt_parts.append(f"- Categories: {', '.join(ve.get('product_types', []))}")
            prompt_parts.append("")

        # 3. Add context fragments (RAG)
        if context:
            prompt_parts.append("## [IMPORTANT] INDIVIDUAL TRANSACTION SAMPLES (REFERENCE ONLY)")
            prompt_parts.append("(WARNING: These are single rows from a 10,000-row dataset. NEVER use these for totals, averages, or trends.)")
            prompt_parts.append("(NOTE: Use these ONLY to see specific SKU IDs, Carrier names, or raw transaction details.)")
            prompt_parts.append("")
            # Clean up context to remove excessive newline and format as block
            clean_context = context.strip()
            prompt_parts.append(f"<raw_transaction_samples>\n{clean_context}\n</raw_transaction_samples>")
            prompt_parts.append("")

        # PART 3: DETAILED DATA
        prompt_parts.append("## STRUCTURED DOMAIN DATA")
        prompt_parts.append(self._format_data(data))
        prompt_parts.append("")
        
        # PART 4: INSTRUCTIONS
        if additional_instructions:
            prompt_parts.append("## SPECIAL INSTRUCTIONS")
            prompt_parts.append(additional_instructions)
            prompt_parts.append("")
        
        # PART 5: CONSTRAINTS
        prompt_parts.append("## HIGH-STAKES CONSTRAINTS")
        prompt_parts.append("1. ZERO HALLUCINATION: Never invent numbers. Use only the 'GOLD SOURCE' above.")
        prompt_parts.append("2. SAMPLE TRAP: Do NOT use numbers from the 'Raw Row Samples' below to calculate totals.")
        prompt_parts.append("3. NO META-TALK: Start directly with the analysis.")
        prompt_parts.append("")

        # 4. Mandatory Grounding Instructions (Recency Bias)
        prompt_parts.append("## FINAL INSTRUCTIONS")
        prompt_parts.append(f"1. You are analyzing a total dataset of {data.get('dataset_scale', 'TOTAL RECORDS')}.")
        prompt_parts.append("2. Your FINAL ANSWER must align with the MASTER DATA summary provided at the top.")
        prompt_parts.append("3. If an individual transaction sample shows a small value but the Master Data shows Billions, the Master Data is the TRUTH.")
        prompt_parts.append("4. NO MATH: Do not sum, average, or calculate based on the samples. Use the pre-calculated metrics.")
        
        if additional_instructions:
            prompt_parts.append(f"5. {additional_instructions}")
        
        prompt_parts.append("## Output Structure")
        prompt_parts.append("1. Key Findings: 5 clear, data-backed facts.")
        prompt_parts.append("2. Detailed Analysis: Relationship and trend interpretation.")
        prompt_parts.append("3. Actionable Recommendations: Starting with Action Verbs.")
        
        return "\n".join(prompt_parts)
    
    def _format_data(self, data: dict[str, Any], indent: int = 0) -> str:
        """Format data dict as readable text."""
        lines = []
        prefix = "  " * indent
        
        for key, value in data.items():
            if isinstance(value, dict):
                lines.append(f"{prefix}**{key}**:")
                lines.append(self._format_data(value, indent + 1))
            elif isinstance(value, list):
                lines.append(f"{prefix}**{key}**: [{len(value)} items]")
                # Show up to 20 items for better context
                for item in value[:20]:
                    if isinstance(item, dict):
                        lines.append(f"{prefix}  - {item}")
                    else:
                        # Do NOT truncate data meant for the LLM
                        lines.append(f"{prefix}  - {item}")
                if len(value) > 20:
                    lines.append(f"{prefix}  - ... and {len(value) - 20} more")
            else:
                lines.append(f"{prefix}**{key}**: {value}")
        
        return "\n".join(lines)
    
    def call_llm(self, system_prompt: str, user_prompt: str) -> str:
        """
        Call the LLM with the given prompts.
        
        Args:
            system_prompt: System role prompt
            user_prompt: User message prompt
            
        Returns:
            LLM response text
        """
        tracer = get_tracer()
        start_time = time.time()
        
        try:
            messages = [
                ChatMessage(role="system", content=system_prompt),
                ChatMessage(role="user", content=user_prompt),
            ]
            
            response = self.llm.chat(messages)
            result = response.message.content
            end_time = time.time()
            
            # Log to Langfuse
            tracer.log_llm_call(
                name=f"agent_{self.name.lower().replace(' ', '_')}",
                model=settings.ollama.llm_model,
                input_messages=[
                    {"role": "system", "content": system_prompt[:1000]},
                    {"role": "user", "content": user_prompt[:2000]},
                ],
                output=result[:2000] if result else "",
                start_time=start_time,
                end_time=end_time,
                metadata={
                    "agent_name": self.name,
                    "agent_description": self.description,
                },
            )
            
            return result
            
        except Exception as e:
            end_time = time.time()
            logger.error(f"LLM call failed for {self.name}: {e}")
            tracer.log_error(f"agent_{self.name}", e, {"prompt_length": len(user_prompt)})
            return f"Error: Unable to generate analysis. {str(e)}"
    
    def parse_response(self, response: str) -> dict[str, Any]:
        """
        Parse the LLM response into structured sections with fuzzy header matching and aggressive cleaning.
        """
        import re
        
        sections = {
            "findings": [],
            "analysis": "",
            "recommendations": [],
            "risks": [],
            "raw_response": response,
        }
        
        # Clean response of broken markdown tables
        cleaned_response = re.sub(r'\|\s*[^|]+\s*\|', '', response)
        
        current_section = "analysis"
        lines = cleaned_response.split("\n")
        captured_text = []
        
        for line in lines:
            line_str = line.strip()
            if not line_str: continue
            
            line_lower = line_str.lower()
            
            # Fuzzy Header Identification
            is_header = False
            headers = {
                "findings": ["key finding", "critical finding", "top findings", "insights", "observations", "finding"],
                "recommendations": ["recommendation", "priority action", "next steps", "actions", "strategic steps"],
                "risks": ["risk", "vulnerabilit", "threat", "concern", "alerts", "vulnerability"],
                "analysis": ["executive summary", "analysis", "narrative", "overview"]
            }
            
            for section_key, keywords in headers.items():
                if any(h in line_lower for h in keywords):
                    # Check if it looks like a real header: 
                    # 1. Starts with # 
                    # 2. Ends with : 
                    # 3. Is very short (< 40 chars)
                    if line_str.startswith("#") or line_str.endswith(":") or len(line_str) < 40:
                        current_section = section_key
                        is_header = True
                        break
            
            if is_header:
                continue

            # Process content lines
            if current_section in ["findings", "recommendations", "risks"]:
                # Match various bullet patterns, including AI emojis
                # This regex strips leading periods, dashes, asterisks, numbers, and common emojis
                content = re.sub(r'^[\s\-\*•\d\.\)\:\!⏳💡⚠️🎯🔴🟢🟡📝📊🤝📈📦🏭🚚🏢📋]+', '', line_str).strip()
                
                # Further deep clean: remove trailing colons and internal bolding
                content = re.sub(r'[:\*]+$', '', content)      # Trailing colons/asterisks
                content = content.replace("**", "").strip()    # Bold markers
                
                if len(content) > 10:
                    sections[current_section].append(content)
            else:
                captured_text.append(line_str)
        
        # Join analysis text
        sections["analysis"] = "\n".join(captured_text)
        
        # Emergency Content Redistribution: If sections are empty, intelligently harvest from analysis
        if not sections["findings"]:
            # Look for lines starting with bullet points or common keywords anywhere (increased limit to 500)
            harvested = re.findall(r'(?:^|\n)(?:[\s\-\*•\d\.\)]+)\s*([A-Z][^\n]{30,500})', "\n" + sections["analysis"])
            if harvested:
                sections["findings"] = harvested[:5]
            else:
                # Fallback: Split analysis into sentences and take the first two as findings
                sentences = re.split(r'(?<=[.!?])\s+', sections["analysis"])
            
        if not sections["recommendations"]:
            # Look for action-oriented sentences (Should, Must, Implement, Optimize, Consider)
            actions = re.findall(r'(?:^|\n)(?:[\s\-\*•\d\.\)]+|\d+\s*|)\s*((?:Implement|Optimize|Ensure|Prioritize|Consider|Invest|Reduce)[^\n]{30,300})', "\n" + sections["analysis"], re.I)
            if actions:
                sections["recommendations"] = actions[:5]
            else:
                # Last resort for recommendations: Grab from the raw response if they exist there
                raw_actions = re.findall(r'\n(?:[0-9]+[\.\)]\s*|[•\-\*]\s*)([^\n]{40,300})', "\n" + response)
                if raw_actions:
                    sections["recommendations"] = raw_actions[:5]
        
        # Final cleanup: deduplicate, trim, and strip SYMBOLS
        for key in ["findings", "recommendations", "risks"]:
            unique_items = []
            for item in sections[key]:
                # Deep scrub of symbols and artifacts
                item = re.sub(r'^[\s\-\*•\d\.\)\:\!⏳💡⚠️🎯🔴🟢🟡📝📊🤝📈📦🏭🚚🏢📋]+', '', item).strip()
                item = item.replace("**", "").replace("*", "").strip()
                item = re.sub(r'[:\s]+$', '', item)
                
                # Remove common AI meta-talk
                if any(item.lower().startswith(meta) for meta in ["here are", "these are", "i have", "the following"]):
                    continue
                # Remove internal data debug strings
                if "TOTAL" in item and "RECORDS" in item:
                    continue
                if len(item) > 15 and item not in unique_items:
                    unique_items.append(item)
            sections[key] = unique_items[:10]
            
        # Ensure 'analysis' (narrative) isn't empty if findings exist
        if not sections["analysis"].strip() and sections["findings"]:
            # Create a professional lead-in from the first two findings
            lead_in = ". ".join(sections["findings"][:2])
            sections["analysis"] = f"The analysis of {self.name.lower()} indicates several critical factors. {lead_in}. By addressing these key areas, overall efficiency can be significantly improved."

        return sections
    
    def format_output(
        self,
        analysis_result: dict[str, Any],
        data: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Format the final output for this agent.
        
        Args:
            analysis_result: Parsed LLM analysis
            data: Original data used for analysis
            
        Returns:
            Formatted output dict
        """
        return {
            "agent_name": self.name,
            "description": self.description,
            "status": "success",
            "data_summary": self._extract_key_metrics(data),
            "findings": analysis_result.get("findings", []),
            "analysis": analysis_result.get("analysis", ""),
            "recommendations": analysis_result.get("recommendations", []),
            "risks": analysis_result.get("risks", []),
        }
    
    def _extract_key_metrics(self, data: dict[str, Any]) -> dict[str, Any]:
        """Extract key metrics from data for display."""
        # Override in subclasses for specific metrics
        metrics = {}
        
        for key, value in data.items():
            if isinstance(value, (int, float)):
                metrics[key] = value
            elif key in ["total_rows", "total_revenue", "avg_defect_rate"]:
                metrics[key] = value
        
        return metrics
