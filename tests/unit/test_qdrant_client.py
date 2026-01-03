"""
Qdrant Client Tests
===================
Tests for the Qdrant vector database client wrapper.
"""

import pytest
from unittest.mock import MagicMock, patch
from src.storage.qdrant_client import QdrantClient

class TestQdrantClient:
    """Test QdrantClient functionality."""
    
    @pytest.fixture
    def mock_qdrant_lib(self):
        """Mock the underlying qdrant_client library."""
        with patch('src.storage.qdrant_client.QClient') as mock:
            yield mock

    def test_init(self, mock_qdrant_lib):
        """Test initialization."""
        client = QdrantClient()
        assert client is not None
        mock_qdrant_lib.assert_called_once()
        
    def test_ensure_collection_exists(self, mock_qdrant_lib):
        """Test collection creation logic."""
        # Setup mock to return empty collections list
        mock_instance = mock_qdrant_lib.return_value
        mock_instance.get_collections.return_value = MagicMock(collections=[])
        
        client = QdrantClient()
        
        # Should have called create_collection
        mock_instance.create_collection.assert_called()

    def test_add_documents(self, mock_qdrant_lib):
        """Test adding documents."""
        client = QdrantClient()
        
        docs = ["test doc"]
        embeds = [[0.1, 0.2]]
        metas = [{"source": "test"}]
        ids = ["id1"]
        
        result = client.add_documents(docs, embeds, metas, ids)
        
        assert result["success"] is True
        mock_qdrant_lib.return_value.upsert.assert_called_once()

    def test_query(self, mock_qdrant_lib):
        """Test querying documents."""
        client = QdrantClient()
        
        # Mock query return
        mock_point = MagicMock()
        mock_point.id = "uuid-1"
        mock_point.payload = {"document": "result", "meta": "data"}
        mock_point.score = 0.95
        
        mock_qdrant_lib.return_value.query_points.return_value = MagicMock(points=[mock_point])
        
        result = client.query([[0.1, 0.2]])
        
        assert result["success"] is True
        assert len(result["results"]["documents"][0]) == 1
        assert result["results"]["documents"][0][0] == "result"
