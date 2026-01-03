"""
Supply Chain AI Platform - Incremental Embedding Service
=========================================================
Handles incremental embedding of PostgreSQL data to Qdrant.
Only embeds new rows that haven't been processed yet.
"""

import pandas as pd
from typing import Any, Optional, Callable

from src.data.postgres_source import get_postgres_source
from src.data.sync_tracker import get_sync_tracker
from src.data.embedder import get_embedding_pipeline
from src.utils.helpers import logger


class IncrementalEmbedder:
    """
    Manages incremental embedding of PostgreSQL data to Qdrant.
    Tracks which rows have been embedded and only processes new ones.
    """
    
    def __init__(self):
        """Initialize the incremental embedder."""
        self.pg_source = get_postgres_source()
        self.sync_tracker = get_sync_tracker()
        self.embedding_pipeline = get_embedding_pipeline()
    
    def get_sync_status(self) -> dict:
        """
        Get the current sync status between PostgreSQL and Qdrant.
        
        Returns:
            Dict with sync status information
        """
        pg_max_id = self.pg_source.get_max_id()
        pg_row_count = self.pg_source.get_row_count()
        last_synced_id = self.sync_tracker.get_last_synced_id()
        total_embedded = self.sync_tracker.get_total_embedded()
        
        # Calculate pending rows
        pending_rows = pg_row_count - total_embedded if total_embedded > 0 else pg_row_count
        
        return {
            "postgres_rows": pg_row_count,
            "postgres_max_id": pg_max_id,
            "last_synced_id": last_synced_id,
            "total_embedded": total_embedded,
            "pending_rows": max(0, pending_rows),
            "is_synced": pending_rows <= 0,
            "sync_info": self.sync_tracker.get_sync_info(),
        }
    
    def embed_new_rows(
        self,
        progress_callback: Optional[Callable[[float, int, int], None]] = None,
    ) -> dict[str, Any]:
        """
        Embed only new rows that haven't been processed yet.
        
        Args:
            progress_callback: Optional callback for progress updates
            
        Returns:
            Dict with embedding results
        """
        # Get sync status
        last_synced_id = self.sync_tracker.get_last_synced_id()
        
        logger.info(f"Checking for new rows since ID {last_synced_id}...")
        
        # Fetch new rows from PostgreSQL
        new_rows_df = self.pg_source.get_new_rows_since(last_synced_id)
        
        if len(new_rows_df) == 0:
            logger.info("No new rows to embed - database is fully synced!")
            return {
                "success": True,
                "new_rows": 0,
                "message": "Already synced - no new rows to embed",
                "total_embedded": self.sync_tracker.get_total_embedded(),
            }
        
        logger.info(f"Found {len(new_rows_df)} new rows to embed")
        
        # Get the max ID from new rows for tracking
        new_max_id = new_rows_df['id'].max()
        
        # Drop the ID column before embedding (we don't want it in the text)
        df_for_embedding = new_rows_df.drop(columns=['id'])
        
        # Embed the new rows
        result = self.embedding_pipeline.embed_dataframe(
            df_for_embedding,
            progress_callback=progress_callback,
        )
        
        if result["success"]:
            # Update sync tracker
            self.sync_tracker.update_sync_state(
                last_id=new_max_id,
                new_count=result["processed"],
            )
            
            result["message"] = f"Successfully embedded {result['processed']} new rows"
            result["new_rows"] = len(new_rows_df)
            result["total_embedded"] = self.sync_tracker.get_total_embedded()
        
        return result
    
    def embed_all(
        self,
        progress_callback: Optional[Callable[[float, int, int], None]] = None,
        force: bool = False,
    ) -> dict[str, Any]:
        """
        Embed all rows from PostgreSQL.
        If force=True, re-embeds everything. Otherwise, only embeds new rows.
        
        Args:
            progress_callback: Optional callback for progress updates
            force: If True, reset sync state and embed everything
            
        Returns:
            Dict with embedding results
        """
        if force:
            logger.info("Force mode: Resetting sync state and embedding all rows...")
            self.sync_tracker.reset()
        
        # Check if we have ANY embeddings
        last_synced_id = self.sync_tracker.get_last_synced_id()
        
        if last_synced_id == 0:
            # No embeddings yet - fetch all data with IDs
            logger.info("No existing embeddings - fetching all data for initial embedding...")
            df = self.pg_source.get_all_data_with_id()
            
            if len(df) == 0:
                return {
                    "success": True,
                    "new_rows": 0,
                    "message": "No data in PostgreSQL to embed",
                    "total_embedded": 0,
                }
            
            # Get max ID for tracking
            max_id = df['id'].max()
            
            # Drop ID column before embedding
            df_for_embedding = df.drop(columns=['id'])
            
            # Embed all rows
            result = self.embedding_pipeline.embed_dataframe(
                df_for_embedding,
                progress_callback=progress_callback,
            )
            
            if result["success"]:
                self.sync_tracker.update_sync_state(
                    last_id=max_id,
                    new_count=result["processed"],
                )
                result["message"] = f"Initial embedding complete: {result['processed']} rows"
                result["new_rows"] = len(df)
                result["total_embedded"] = result["processed"]
            
            return result
        else:
            # We have some embeddings - do incremental sync
            return self.embed_new_rows(progress_callback=progress_callback)


# Singleton instance
_incremental_embedder: Optional[IncrementalEmbedder] = None


def get_incremental_embedder() -> IncrementalEmbedder:
    """Get or create the incremental embedder singleton."""
    global _incremental_embedder
    if _incremental_embedder is None:
        _incremental_embedder = IncrementalEmbedder()
    return _incremental_embedder
