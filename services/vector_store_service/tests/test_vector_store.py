"""
Tests for Vector Store Service
"""

import pytest
import numpy as np
from unittest.mock import Mock, AsyncMock, patch

from ..config import MilvusConfig
from ..vector_store import VectorStore, SearchResult


@pytest.fixture
def milvus_config():
    """Create test Milvus configuration."""
    return MilvusConfig(
        host="localhost",
        port=19530,
        pool_size=5,
        timeout=10.0,
    )


@pytest.fixture
def vector_store(milvus_config):
    """Create VectorStore instance."""
    return VectorStore(milvus_config)


class TestVectorStore:
    """Test VectorStore class."""

    def test_initialization(self, vector_store, milvus_config):
        """Test VectorStore initialization."""
        assert vector_store.config == milvus_config
        assert vector_store._connection_alias == "default"
        assert len(vector_store._collections) == 0

    def test_search_result_creation(self):
        """Test SearchResult dataclass."""
        result = SearchResult(
            id="test-id",
            score=0.95,
            metadata={"key": "value"},
        )

        assert result.id == "test-id"
        assert result.score == 0.95
        assert result.metadata["key"] == "value"
        assert result.vector is None

    @patch('services.vector_store_service.vector_store.connections')
    @pytest.mark.asyncio
    async def test_connect(self, mock_connections, vector_store):
        """Test connection to Milvus."""
        await vector_store.connect()

        mock_connections.connect.assert_called_once_with(
            alias="default",
            host="localhost",
            port=19530,
            user="",
            password="",
            timeout=10.0,
        )

    @patch('services.vector_store_service.vector_store.connections')
    @pytest.mark.asyncio
    async def test_disconnect(self, mock_connections, vector_store):
        """Test disconnection from Milvus."""
        await vector_store.disconnect()

        mock_connections.disconnect.assert_called_once_with(alias="default")

    def test_list_collections(self, vector_store):
        """Test listing collections."""
        with patch('services.vector_store_service.vector_store.utility.list_collections') as mock_list:
            mock_list.return_value = ["collection1", "collection2"]

            collections = vector_store.list_collections()

            assert len(collections) == 2
            assert "collection1" in collections
            assert "collection2" in collections


class TestConfig:
    """Test configuration classes."""

    def test_milvus_config_defaults(self):
        """Test MilvusConfig default values."""
        config = MilvusConfig()

        assert config.host == "localhost"
        assert config.port == 19530
        assert config.user is None
        assert config.password is None
        assert config.pool_size == 10
        assert config.timeout == 30.0

    def test_milvus_config_custom(self):
        """Test MilvusConfig with custom values."""
        config = MilvusConfig(
            host="192.168.1.100",
            port=19531,
            user="admin",
            password="secret",
        )

        assert config.host == "192.168.1.100"
        assert config.port == 19531
        assert config.user == "admin"
        assert config.password == "secret"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
