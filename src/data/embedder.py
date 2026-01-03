"""
Supply Chain AI Platform - Embedding Pipeline
==============================================
Handles text embedding using Ollama bge-m3 model.
"""

import time
from typing import Any

from llama_index.embeddings.ollama import OllamaEmbedding
import pandas as pd
from tenacity import retry, stop_after_attempt, wait_exponential

from src.config import settings
from src.config import settings
from src.storage.qdrant_client import get_qdrant_client
from src.utils.helpers import logger, chunk_list


class EmbeddingPipeline:
    """
    Handles embedding generation and storage for supply chain data.
    Uses Ollama bge-m3 model for embeddings and Qdrant for storage.
    """
    
    def __init__(self):
        """Initialize embedding pipeline with Ollama and Qdrant."""
        self.embed_model = OllamaEmbedding(
            model_name=settings.ollama.embedding_model,
            base_url=settings.ollama.base_url,
            request_timeout=settings.ollama.request_timeout,
        )
        self.qdrant = get_qdrant_client()
        self.batch_size = settings.processing.embedding_batch_size
        
        logger.info(
            f"EmbeddingPipeline initialized with model: {settings.ollama.embedding_model}"
        )
    
    def row_to_text(self, row: pd.Series) -> str:
        """
        Convert a DataFrame row to searchable text.
        
        Args:
            row: DataFrame row
            
        Returns:
            Text representation of the row
        """
        text_parts = [
            f"Date: {row.get('order_date', 'N/A')}",
            f"Product: {row.get('product_type', 'N/A')} (SKU: {row.get('sku', 'N/A')})",
            f"Price: ${row.get('price', 0):.2f}, Availability: {row.get('availability', 'N/A')}",
            f"Sales: {row.get('number_of_products_sold', 0)} units, Revenue: ${row.get('revenue_generated', 0):.2f}",
            f"Customer: {row.get('customer_demographics', 'N/A')}",
            f"Stock Level: {row.get('stock_levels', 0)}, Lead Time: {row.get('lead_times', 0)} days",
            f"Supplier: {row.get('supplier_name', 'N/A')} ({row.get('location', 'N/A')})",
            f"Shipping: {row.get('shipping_carriers', 'N/A')} via {row.get('transportation_modes', 'N/A')} (Shipped: {row.get('shipping_date', 'N/A')}, Arrived: {row.get('arrival_date', 'N/A')})",
            f"Route: {row.get('routes', 'N/A')}, Shipping Cost: ${row.get('shipping_costs', 0):.2f}",
            f"Production Volume: {row.get('production_volumes', 0)}, Manufacturing Time: {row.get('manufacturing_lead_time', 0)} days",
            f"Quality: {row.get('inspection_results', 'N/A')}, Defect Rate: {row.get('defect_rates', 0):.2f}%",
            f"Total Cost: ${row.get('costs', 0):.2f}",
        ]
        return " | ".join(text_parts)
    
    def row_to_metadata(self, row: pd.Series, index: int) -> dict[str, Any]:
        """
        Extract metadata from a DataFrame row.
        
        Args:
            row: DataFrame row
            index: Row index
            
        Returns:
            Metadata dictionary
        """
        return {
            "row_index": index,
            "sku": str(row.get("sku", "")),
            "product_type": str(row.get("product_type", "")),
            "supplier_name": str(row.get("supplier_name", "")),
            "availability": str(row.get("availability", "")),
            "price": float(row.get("price", 0)),
            "revenue": float(row.get("revenue_generated", 0)),
            "defect_rate": float(row.get("defect_rates", 0)),
            "lead_time": int(row.get("lead_times", 0)),
            "stock_level": int(row.get("stock_levels", 0)),
            "order_date": str(row.get("order_date", "")),
        }
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    def _embed_batch(self, texts: list[str]) -> list[list[float]]:
        """
        Embed a batch of texts with retry logic.
        
        Args:
            texts: List of text strings
            
        Returns:
            List of embedding vectors
        """
        embeddings = []
        for text in texts:
            embedding = self.embed_model.get_text_embedding(text)
            embeddings.append(embedding)
        return embeddings
    
    def embed_dataframe(
        self,
        df: pd.DataFrame,
        progress_callback: callable = None,
    ) -> dict[str, Any]:
        """
        Embed all rows from a DataFrame and store in ChromaDB.
        
        Args:
            df: DataFrame to embed
            progress_callback: Optional callback for progress updates
            
        Returns:
            Dict with embedding statistics
        """
        total_rows = len(df)
        logger.info(f"Starting embedding for {total_rows} rows")
        
        # Prepare texts and metadata
        texts = []
        metadatas = []
        ids = []
        
        for idx, row in df.iterrows():
            text = self.row_to_text(row)
            metadata = self.row_to_metadata(row, idx)
            doc_id = f"doc_{idx}_{row.get('sku', 'unknown')}"
            
            texts.append(text)
            metadatas.append(metadata)
            ids.append(doc_id)
        
        # Process in batches
        text_batches = chunk_list(texts, self.batch_size)
        metadata_batches = chunk_list(metadatas, self.batch_size)
        id_batches = chunk_list(ids, self.batch_size)
        
        total_batches = len(text_batches)
        processed = 0
        failed = 0
        start_time = time.time()
        
        for batch_idx, (text_batch, meta_batch, id_batch) in enumerate(
            zip(text_batches, metadata_batches, id_batches)
        ):
            try:
                # Generate embeddings
                embeddings = self._embed_batch(text_batch)
                
                # Store in Qdrant
                result = self.qdrant.add_documents(
                    documents=text_batch,
                    embeddings=embeddings,
                    metadatas=meta_batch,
                    ids=id_batch,
                )
                
                if result["success"]:
                    processed += len(text_batch)
                else:
                    failed += len(text_batch)
                    logger.warning(f"Batch {batch_idx} storage failed: {result.get('error')}")
                
            except Exception as e:
                failed += len(text_batch)
                logger.error(f"Batch {batch_idx} embedding failed: {e}")
            
            # Progress callback
            if progress_callback:
                progress = (batch_idx + 1) / total_batches
                progress_callback(progress, processed, total_rows)
            
            # Small delay to prevent overloading Ollama
            time.sleep(0.1)
        
        elapsed = time.time() - start_time
        
        # Format elapsed time as hours, minutes, seconds
        hours = int(elapsed // 3600)
        minutes = int((elapsed % 3600) // 60)
        seconds = int(elapsed % 60)
        
        if hours > 0:
            time_str = f"{hours}h {minutes}m {seconds}s"
        elif minutes > 0:
            time_str = f"{minutes}m {seconds}s"
        else:
            time_str = f"{seconds}s"
        
        result = {
            "success": failed == 0,
            "total_rows": total_rows,
            "processed": processed,
            "failed": failed,
            "elapsed_seconds": round(elapsed, 2),
            "elapsed_formatted": time_str,
            "rows_per_second": round(processed / elapsed, 2) if elapsed > 0 else 0,
        }
        
        logger.info(
            f"Embedding complete: {processed}/{total_rows} rows in {time_str}"
        )
        
        return result
    
    def embed_query(self, query: str) -> list[float]:
        """
        Embed a single query string.
        
        Args:
            query: Query text
            
        Returns:
            Embedding vector
        """
        return self.embed_model.get_text_embedding(query)
    
    def search(
        self,
        query: str,
        n_results: int = 10,
        filters: dict[str, Any] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Search for similar documents.
        
        Args:
            query: Search query
            n_results: Number of results
            filters: Optional ChromaDB filters
            
        Returns:
            List of matching documents with metadata
        """
        # Embed query
        query_embedding = self.embed_query(query)
        
        # Search Qdrant
        result = self.qdrant.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=filters,
        )
        
        if not result["success"]:
            logger.error(f"Search failed: {result.get('error')}")
            return []
        
        # Format results
        results = result["results"]
        documents = []
        
        if results.get("ids") and results["ids"][0]:
            for i, doc_id in enumerate(results["ids"][0]):
                doc = {
                    "id": doc_id,
                    "document": results["documents"][0][i] if results.get("documents") else None,
                    "metadata": results["metadatas"][0][i] if results.get("metadatas") else None,
                    "distance": results["distances"][0][i] if results.get("distances") else None,
                }
                documents.append(doc)
        
        return documents
    
    def get_context_for_agent(
        self,
        agent_type: str,
        n_results: int = 10,  # Reduced from 20 for faster processing
    ) -> str:
        """
        Get relevant context for a specific agent type.
        
        Args:
            agent_type: Type of agent (forecast, inventory, supplier, etc.)
            n_results: Number of context documents
            
        Returns:
            Context string for LLM
        """
        # Agent-specific queries
        queries = {
            "forecast": "sales trends revenue customer demand product performance",
            "inventory": "stock levels reorder quantities lead times availability",
            "supplier": "supplier performance defect rates lead time quality",
            "logistics": "shipping carriers routes transportation costs delays",
            "manufacturing": "production volumes quality inspection defect rates costs",
            "risk": "stockout risk supplier concentration quality issues delays",
            "procurement": "order quantities pricing supplier selection cost optimization",
        }
        
        query = queries.get(agent_type, "supply chain analysis")
        results = self.search(query, n_results=n_results)
        
        if not results:
            return "No relevant context found."
        
        context_parts = []
        for i, doc in enumerate(results, 1):
            context_parts.append(f"[{i}] {doc['document']}")
        
        return "\n".join(context_parts)


# Singleton instance
_embedding_pipeline: EmbeddingPipeline | None = None


def get_embedding_pipeline() -> EmbeddingPipeline:
    """Get or create embedding pipeline singleton."""
    global _embedding_pipeline
    if _embedding_pipeline is None:
        _embedding_pipeline = EmbeddingPipeline()
    return _embedding_pipeline
