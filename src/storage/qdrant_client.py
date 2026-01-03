"""
Supply Chain AI Platform - Qdrant Vector Database Client
=========================================================
Handles interactions with Qdrant vector database.
"""

from typing import Any, List, Optional, Dict
from qdrant_client import QdrantClient as QClient
from qdrant_client.http import models
from qdrant_client.http.exceptions import UnexpectedResponse

from src.config import settings
from src.utils.helpers import logger


class QdrantClient:
    """
    Wrapper for Qdrant client to handle vector storage and retrieval.
    """
    
    def __init__(self):
        """Initialize Qdrant client."""
        try:
            self.client = QClient(
                url=settings.qdrant.url,
            )
            self.collection_name = settings.qdrant.collection_name
            self.vector_size = settings.qdrant.vector_size
            self._ensure_collection_exists()
        except Exception as e:
            logger.error(f"Failed to initialize Qdrant client: {e}")
            raise
    
    def _ensure_collection_exists(self):
        """Ensure the collection exists in Qdrant."""
        try:
            collections = self.client.get_collections().collections
            exists = any(c.name == self.collection_name for c in collections)
            
            if not exists:
                logger.info(f"Creating Qdrant collection: {self.collection_name}")
                self.client.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=models.VectorParams(
                        size=self.vector_size,
                        distance=models.Distance.COSINE
                    )
                )
        except Exception as e:
            logger.error(f"Error checking/creating collection: {e}")

    def add_documents(
        self,
        documents: List[str],
        embeddings: List[List[float]],
        metadatas: List[Dict[str, Any]],
        ids: List[str],
    ) -> Dict[str, Any]:
        """
        Add documents and embeddings to Qdrant.
        
        Args:
            documents: List of document texts
            embeddings: List of embedding vectors
            metadatas: List of metadata dictionaries
            ids: List of document IDs (converted to UUIDs internally)
            
        Returns:
            Dict with success status
        """
        import uuid
        
        try:
            points = []
            for i, doc_id in enumerate(ids):
                # Add document text to payload
                payload = metadatas[i].copy()
                payload["document"] = documents[i]
                # Store original ID in payload for reference
                payload["original_id"] = doc_id
                
                # Generate deterministic UUID from doc_id string
                # This ensures the same string ID always maps to the same UUID
                point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, str(doc_id)))
                
                points.append(models.PointStruct(
                    id=point_id, 
                    vector=embeddings[i],
                    payload=payload
                ))
            
            # Upsert in batch
            operation_info = self.client.upsert(
                collection_name=self.collection_name,
                points=points
            )
            
            return {
                "success": True,
                "status": operation_info.status
            }
        except Exception as e:
            logger.error(f"Failed to add documents to Qdrant: {e}")
            return {"success": False, "error": str(e)}

    def query(
        self,
        query_embeddings: List[List[float]],
        n_results: int = 10,
        where: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Query Qdrant for similar documents.
        
        Args:
            query_embeddings: List containing a single query embedding (supports list for compatibility, but usually 1)
            n_results: Number of results to return
            where: Optional filtering conditions (Qdrant filter format)
            
        Returns:
            Dict with results formatted similar to ChromaDB for compatibility
        """
        try:
            # Prepare filter if 'where' is provided
            # Note: Translating generalized 'where' dict to Qdrant Filter might be complex.
            # For now, simplistic implementation or ignoring complex filters if not strictly needed.
            # Assuming 'where' might come as simple key-value pairs for direct match.
            qdrant_filter = None
            if where:
                conditions = []
                for key, value in where.items():
                    conditions.append(
                        models.FieldCondition(
                            key=key,
                            match=models.MatchValue(value=value)
                        )
                    )
                if conditions:
                    qdrant_filter = models.Filter(must=conditions)

            search_result = self.client.query_points(
                collection_name=self.collection_name,
                query=query_embeddings[0],
                query_filter=qdrant_filter,
                limit=n_results
            ).points
            
            # Format results to match previous interface broadly
            # Returns dict with 'success', 'results': {'ids': [[]], 'documents': [[]], 'metadatas': [[]], 'distances': [[]]}
            
            ids = []
            documents = []
            metadatas = []
            distances = []
            
            for hit in search_result:
                ids.append(str(hit.id))
                payload = hit.payload or {}
                documents.append(payload.get("document", ""))
                # Remove document from metadata to avoid duplication in return if desired, or keep it.
                # Keeping it consistent with payload.
                metadatas.append(payload)
                distances.append(hit.score)
                
            return {
                "success": True,
                "results": {
                    "ids": [ids],
                    "documents": [documents],
                    "metadatas": [metadatas],
                    "distances": [distances]
                }
            }
            
        except Exception as e:
            logger.error(f"Qdrant query failed: {e}")
            return {"success": False, "error": str(e)}

    def get_count(self) -> int:
        """Get total number of embedded documents."""
        try:
            return self.client.count(collection_name=self.collection_name).count
        except Exception as e:
            logger.error(f"Failed to get count from Qdrant: {e}")
            return 0
            
    def delete_collection(self):
        """Delete the entire collection."""
        try:
            self.client.delete_collection(collection_name=self.collection_name)
            logger.info(f"Deleted collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Failed to delete collection: {e}")

    def clear_collection(self):
        """Clear all data in the collection (by recreating it)."""
        self.delete_collection()
        self._ensure_collection_exists()

    def health_check(self) -> bool:
        """Check connection to Qdrant."""
        try:
            # Simple check by getting collection info
            self.client.get_collection(self.collection_name)
            return True
        except Exception:
            try:
                # If collection doesn't exist but connection is fine
                self.client.get_collections()
                return True
            except:
                return False


# Singleton instance
_qdrant_client: Optional[QdrantClient] = None


def get_qdrant_client() -> QdrantClient:
    """Get or create Qdrant client singleton."""
    global _qdrant_client
    if _qdrant_client is None:
        _qdrant_client = QdrantClient()
    return _qdrant_client
