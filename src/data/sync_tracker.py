"""
Supply Chain AI Platform - Sync Tracker
========================================
Tracks which PostgreSQL rows have been embedded to enable incremental updates.
"""

import json
from pathlib import Path
from typing import Optional
from datetime import datetime

from src.config import settings
from src.utils.helpers import logger


class SyncTracker:
    """
    Tracks the synchronization state between PostgreSQL and ChromaDB.
    Stores the last synced row ID to enable incremental embedding updates.
    """
    
    def __init__(self, sync_file: Optional[Path] = None):
        """Initialize the sync tracker."""
        self.sync_file = sync_file or Path("data/sync_state.json")
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """Create sync file if it doesn't exist."""
        if not self.sync_file.exists():
            self.sync_file.parent.mkdir(parents=True, exist_ok=True)
            self._save_state({
                "last_synced_id": 0,
                "last_synced_at": None,
                "total_embedded": 0,
                "collection": settings.qdrant.collection_name,
            })
    
    def _load_state(self) -> dict:
        """Load current sync state from file."""
        try:
            with open(self.sync_file, "r") as f:
                return json.load(f)
        except Exception:
            return {
                "last_synced_id": 0,
                "last_synced_at": None,
                "total_embedded": 0,
                "collection": settings.qdrant.collection_name,
            }
    
    def _save_state(self, state: dict):
        """Save sync state to file."""
        try:
            with open(self.sync_file, "w") as f:
                json.dump(state, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save sync state: {e}")
    
    def get_last_synced_id(self) -> int:
        """Get the last synced row ID."""
        state = self._load_state()
        return state.get("last_synced_id", 0)
    
    def get_total_embedded(self) -> int:
        """Get total number of embedded rows."""
        state = self._load_state()
        return state.get("total_embedded", 0)
    
    def get_sync_info(self) -> dict:
        """Get full sync information."""
        return self._load_state()
    
    def update_sync_state(self, last_id: int, new_count: int):
        """
        Update the sync state after embedding new rows.
        
        Args:
            last_id: The highest row ID that was embedded
            new_count: Number of new rows embedded in this batch
        """
        state = self._load_state()
        state["last_synced_id"] = last_id
        state["last_synced_at"] = datetime.now().isoformat()
        state["total_embedded"] = state.get("total_embedded", 0) + new_count
        state["collection"] = settings.qdrant.collection_name
        self._save_state(state)
        
        logger.info(f"Sync state updated: last_id={last_id}, total_embedded={state['total_embedded']}")
    
    def reset(self):
        """Reset sync state (for re-embedding everything)."""
        self._save_state({
            "last_synced_id": 0,
            "last_synced_at": None,
            "total_embedded": 0,
            "collection": settings.qdrant.collection_name,
        })
        logger.info("Sync state reset")


# Singleton instance
_sync_tracker: Optional[SyncTracker] = None


def get_sync_tracker() -> SyncTracker:
    """Get or create the sync tracker singleton."""
    global _sync_tracker
    if _sync_tracker is None:
        _sync_tracker = SyncTracker()
    return _sync_tracker
