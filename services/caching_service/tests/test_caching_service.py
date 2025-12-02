"""
Comprehensive tests for the Caching Service.

Tests cover L1/L2 caching, TTL, eviction, batch operations, hot key detection,
compression, and error handling.
"""

import pytest
import asyncio
import time
import msgpack
import zlib
from unittest.mock import AsyncMock, patch, MagicMock
from ..main import CachingService
from ..cache import LRUCache, MultiLayerCache
from ..cache_config import ServiceConfig, L1Config, L2Config, HotKeyConfig


@pytest.fixture
def app():
    """Service application instance."""
    service = CachingService()
    return service.app


@pytest.fixture
def lru_cache():
    """Create a simple LRU cache instance for testing."""
    return LRUCache(max_size=10, ttl=60)


@pytest.fixture
def service_config():
    """Create a mock service configuration."""
    config = ServiceConfig()
    config.l1 = L1Config(max_size=100, ttl=300)
    config.l2 = L2Config(
        key_prefix="test:",
        default_ttl=600,
    )
    config.hot_key = HotKeyConfig(enable=True, threshold=10)
    config.enable_compression = True
    config.compression_threshold = 1024
    return config


# ============================================================================
# PART 1: Health Endpoint Tests
# ============================================================================


@pytest.mark.asyncio
async def test_health_endpoint(aiohttp_client, app):
    """Test health endpoint returns 200."""
    client = await aiohttp_client(app)
    response = await client.get("/health")
    assert response.status == 200
    data = await response.json()
    assert "service" in data
    assert data["service"] == "caching"


# ============================================================================
# PART 2: LRUCache Unit Tests
# ============================================================================


def test_lru_cache_basic_operations(lru_cache):
    """Test basic get/set/delete operations."""
    # Set and get
    lru_cache.set("key1", "value1")
    assert lru_cache.get("key1") == "value1"

    # Delete
    assert lru_cache.delete("key1") is True
    assert lru_cache.get("key1") is None
    assert lru_cache.delete("key1") is False  # Already deleted


def test_lru_cache_miss(lru_cache):
    """Test cache miss increments miss count."""
    result = lru_cache.get("nonexistent")
    assert result is None
    assert lru_cache.miss_count == 1


def test_lru_cache_hit(lru_cache):
    """Test cache hit increments hit count."""
    lru_cache.set("key1", "value1")
    result = lru_cache.get("key1")
    assert result == "value1"
    assert lru_cache.hit_count == 1


def test_lru_cache_ttl_expiration(lru_cache):
    """Test that entries expire after TTL."""
    cache = LRUCache(max_size=10, ttl=1)  # 1 second TTL
    cache.set("key1", "value1")
    assert cache.get("key1") == "value1"

    # Wait for TTL to expire
    time.sleep(1.1)

    assert cache.get("key1") is None
    assert cache.miss_count == 1


def test_lru_cache_eviction(lru_cache):
    """Test LRU eviction when max size exceeded."""
    cache = LRUCache(max_size=3, ttl=60)

    # Fill cache to max size
    cache.set("key1", "value1")
    cache.set("key2", "value2")
    cache.set("key3", "value3")

    assert cache.get("key1") == "value1"
    assert cache.get("key2") == "value2"
    assert cache.get("key3") == "value3"

    # Add one more - should evict least recently used (key1)
    cache.set("key4", "value4")

    assert cache.get("key1") is None  # Evicted
    assert cache.get("key2") == "value2"
    assert cache.get("key3") == "value3"
    assert cache.get("key4") == "value4"


def test_lru_cache_update_existing(lru_cache):
    """Test updating an existing key moves it to end."""
    cache = LRUCache(max_size=3, ttl=60)

    cache.set("key1", "value1")
    cache.set("key2", "value2")
    cache.set("key3", "value3")

    # Update key1
    cache.set("key1", "updated1")

    # Add key4 - should evict key2 (not key1 since it was updated)
    cache.set("key4", "value4")

    assert cache.get("key1") == "updated1"
    assert cache.get("key2") is None  # Evicted
    assert cache.get("key3") == "value3"
    assert cache.get("key4") == "value4"


def test_lru_cache_clear(lru_cache):
    """Test clearing all cache entries."""
    lru_cache.set("key1", "value1")
    lru_cache.set("key2", "value2")

    lru_cache.clear()

    assert lru_cache.get("key1") is None
    assert lru_cache.get("key2") is None
    assert len(lru_cache.cache) == 0


def test_lru_cache_stats(lru_cache):
    """Test cache statistics."""
    lru_cache.set("key1", "value1")
    lru_cache.get("key1")  # Hit
    lru_cache.get("key2")  # Miss

    stats = lru_cache.get_stats()

    assert stats["size"] == 1
    assert stats["max_size"] == 10
    assert stats["hit_count"] == 1
    assert stats["miss_count"] == 1
    assert stats["hit_rate"] == 0.5


# ============================================================================
# PART 3: MultiLayerCache Initialization Tests
# ============================================================================


@pytest.mark.asyncio
async def test_multilayer_cache_initialization(service_config):
    """Test MultiLayerCache initialization."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        assert cache.redis is not None
        mock_redis_instance.ping.assert_called_once()


@pytest.mark.asyncio
async def test_multilayer_cache_close(service_config):
    """Test MultiLayerCache connection cleanup."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance

        cache = MultiLayerCache(service_config)
        await cache.initialize()
        await cache.close()

        mock_redis_instance.close.assert_called_once()


# ============================================================================
# PART 4: MultiLayerCache Get/Set/Delete Tests
# ============================================================================


@pytest.mark.asyncio
async def test_multilayer_get_l1_hit(service_config):
    """Test get operation with L1 cache hit."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        # Set in L1
        cache.l1_cache.set("test_key", "test_value")

        result = await cache.get("test_key")

        assert result == "test_value"
        assert cache.metrics["l1_hits"] == 1
        assert cache.metrics["l1_misses"] == 0
        # Should not query Redis
        mock_redis_instance.get.assert_not_called()


@pytest.mark.asyncio
async def test_multilayer_get_l2_hit(service_config):
    """Test get operation with L2 cache hit and promotion to L1."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        # Simulate L2 hit
        test_value = "test_value"
        serialized = cache._serialize(test_value)
        mock_redis_instance.get.return_value = serialized

        result = await cache.get("test_key")

        assert result == test_value
        assert cache.metrics["l1_misses"] == 1
        assert cache.metrics["l2_hits"] == 1

        # Check promotion to L1
        assert cache.l1_cache.get("test_key") == test_value


@pytest.mark.asyncio
async def test_multilayer_get_miss(service_config):
    """Test get operation with complete cache miss."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance
        mock_redis_instance.get.return_value = None

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        result = await cache.get("nonexistent_key")

        assert result is None
        assert cache.metrics["l1_misses"] == 1
        assert cache.metrics["l2_misses"] == 1


@pytest.mark.asyncio
async def test_multilayer_set(service_config):
    """Test set operation in both L1 and L2."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        result = await cache.set("test_key", "test_value", ttl=300)

        assert result is True
        assert cache.l1_cache.get("test_key") == "test_value"
        mock_redis_instance.setex.assert_called_once()
        assert cache.metrics["total_sets"] == 1


@pytest.mark.asyncio
async def test_multilayer_set_l1_only(service_config):
    """Test set operation with l1_only flag."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        result = await cache.set("test_key", "test_value", l1_only=True)

        assert result is True
        assert cache.l1_cache.get("test_key") == "test_value"
        mock_redis_instance.setex.assert_not_called()


@pytest.mark.asyncio
async def test_multilayer_delete(service_config):
    """Test delete operation from both L1 and L2."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance
        mock_redis_instance.delete.return_value = 1

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        cache.l1_cache.set("test_key", "test_value")

        result = await cache.delete("test_key")

        assert result is True
        assert cache.l1_cache.get("test_key") is None
        mock_redis_instance.delete.assert_called_once()


@pytest.mark.asyncio
async def test_multilayer_exists(service_config):
    """Test exists operation checking both L1 and L2."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance
        mock_redis_instance.exists.return_value = False

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        # Test L1 exists
        cache.l1_cache.set("test_key", "test_value")
        assert await cache.exists("test_key") is True

        # Test L2 exists
        cache.l1_cache.delete("test_key")
        mock_redis_instance.exists.return_value = True
        assert await cache.exists("test_key") is True


# ============================================================================
# PART 5: Batch Operations Tests
# ============================================================================


@pytest.mark.asyncio
async def test_multilayer_multi_get(service_config):
    """Test multi_get batch operation."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        # Set some values in L1
        cache.l1_cache.set("key1", "value1")
        cache.l1_cache.set("key2", "value2")

        # Mock L2 response for key3
        serialized_value3 = cache._serialize("value3")
        mock_redis_instance.mget.return_value = [serialized_value3]

        results = await cache.multi_get(["key1", "key2", "key3"])

        assert results["key1"] == "value1"
        assert results["key2"] == "value2"
        assert results.get("key3") == "value3"


@pytest.mark.asyncio
async def test_multilayer_multi_set(service_config):
    """Test multi_set batch operation."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance
        mock_redis_instance.pipeline.return_value.__aenter__.return_value = AsyncMock()

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        items = {
            "key1": "value1",
            "key2": "value2",
            "key3": "value3"
        }

        count = await cache.multi_set(items, ttl=300)

        assert count == 3
        assert cache.l1_cache.get("key1") == "value1"
        assert cache.l1_cache.get("key2") == "value2"
        assert cache.l1_cache.get("key3") == "value3"


# ============================================================================
# PART 6: Compression Tests
# ============================================================================


def test_serialization_without_compression(service_config):
    """Test serialization of small values without compression."""
    cache = MultiLayerCache(service_config)

    value = "small value"
    serialized = cache._serialize(value)

    # First byte should be '0' indicating no compression
    assert serialized[0:1] == b"0"

    deserialized = cache._deserialize(serialized)
    assert deserialized == value


def test_serialization_with_compression(service_config):
    """Test serialization of large values with compression."""
    cache = MultiLayerCache(service_config)

    # Create value larger than compression threshold (1024 bytes)
    value = "x" * 2000
    serialized = cache._serialize(value)

    # First byte should be '1' indicating compression
    assert serialized[0:1] == b"1"

    deserialized = cache._deserialize(serialized)
    assert deserialized == value


def test_serialization_complex_types(service_config):
    """Test serialization of complex data types."""
    cache = MultiLayerCache(service_config)

    # Test dict
    value = {"key": "value", "nested": {"a": 1, "b": [1, 2, 3]}}
    serialized = cache._serialize(value)
    deserialized = cache._deserialize(serialized)
    assert deserialized == value

    # Test list
    value = [1, 2, 3, "four", {"five": 5}]
    serialized = cache._serialize(value)
    deserialized = cache._deserialize(serialized)
    assert deserialized == value


# ============================================================================
# PART 7: Hot Key Detection Tests
# ============================================================================


@pytest.mark.asyncio
async def test_hot_key_tracking(service_config):
    """Test hot key detection and tracking."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        # Simulate tracking access
        mock_redis_instance.incr.return_value = 11  # Above threshold

        await cache._track_access("hot_key")

        mock_redis_instance.incr.assert_called_once()


@pytest.mark.asyncio
async def test_get_hot_keys(service_config):
    """Test retrieving hot keys."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance
        mock_redis_instance.keys.return_value = [
            b"test:access:key1",
            b"test:access:key2"
        ]

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        hot_keys = await cache.get_hot_keys()

        assert isinstance(hot_keys, list)


# ============================================================================
# PART 8: Cache Warming Tests
# ============================================================================


@pytest.mark.asyncio
async def test_warm_cache(service_config):
    """Test cache warming with multiple items."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance
        pipeline_mock = AsyncMock()
        mock_redis_instance.pipeline.return_value.__aenter__.return_value = pipeline_mock

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        items = {
            "key1": "value1",
            "key2": "value2",
            "key3": "value3"
        }

        count = await cache.warm_cache(items, ttl=600)

        assert count == 3


# ============================================================================
# PART 9: Clear and Stats Tests
# ============================================================================


@pytest.mark.asyncio
async def test_clear_all(service_config):
    """Test clearing all cache data."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance
        mock_redis_instance.keys.return_value = [b"test:key1", b"test:key2"]

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        cache.l1_cache.set("key1", "value1")
        cache.l1_cache.set("key2", "value2")

        await cache.clear_all()

        assert len(cache.l1_cache.cache) == 0
        mock_redis_instance.delete.assert_called()


@pytest.mark.asyncio
async def test_get_stats(service_config):
    """Test retrieving cache statistics."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance
        mock_redis_instance.info.return_value = {"used_memory": 1024}

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        cache.metrics["l1_hits"] = 10
        cache.metrics["l1_misses"] = 5
        cache.metrics["l2_hits"] = 3
        cache.metrics["l2_misses"] = 2

        stats = await cache.get_stats()

        assert stats["l1"]["hit_count"] == 10
        assert stats["l1"]["miss_count"] == 5
        assert stats["l2"]["hit_count"] == 3
        assert stats["l2"]["miss_count"] == 2
        assert "l2_memory_used" in stats["l2"]


@pytest.mark.asyncio
async def test_health_check(service_config):
    """Test health check operation."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance
        mock_redis_instance.ping.return_value = True

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        health = await cache.health_check()

        assert health["status"] == "healthy"
        assert health["l1"]["status"] == "healthy"
        assert health["l2"]["status"] == "healthy"


# ============================================================================
# PART 10: Error Handling Tests
# ============================================================================


@pytest.mark.asyncio
async def test_get_redis_error(service_config):
    """Test get operation handles Redis errors gracefully."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance
        mock_redis_instance.get.side_effect = Exception("Redis connection error")

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        result = await cache.get("test_key")

        assert result is None


@pytest.mark.asyncio
async def test_set_redis_error(service_config):
    """Test set operation handles Redis errors gracefully."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance
        mock_redis_instance.setex.side_effect = Exception("Redis connection error")

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        result = await cache.set("test_key", "test_value")

        assert result is False
        # But L1 should still have the value
        assert cache.l1_cache.get("test_key") == "test_value"


@pytest.mark.asyncio
async def test_delete_redis_error(service_config):
    """Test delete operation handles Redis errors gracefully."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance
        mock_redis_instance.delete.side_effect = Exception("Redis connection error")

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        cache.l1_cache.set("test_key", "test_value")

        result = await cache.delete("test_key")

        # Should return True because L1 delete succeeded
        assert result is True


@pytest.mark.asyncio
async def test_exists_redis_error(service_config):
    """Test exists operation handles Redis errors gracefully."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance
        mock_redis_instance.exists.side_effect = Exception("Redis connection error")

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        result = await cache.exists("test_key")

        assert result is False


# ============================================================================
# PART 11: Concurrent Access Tests
# ============================================================================


@pytest.mark.asyncio
async def test_concurrent_get_operations(service_config):
    """Test concurrent get operations."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        cache.l1_cache.set("shared_key", "shared_value")

        # Perform concurrent gets
        tasks = [cache.get("shared_key") for _ in range(10)]
        results = await asyncio.gather(*tasks)

        assert all(r == "shared_value" for r in results)
        assert cache.metrics["l1_hits"] == 10


@pytest.mark.asyncio
async def test_concurrent_set_operations(service_config):
    """Test concurrent set operations."""
    with patch('redis.asyncio.Redis') as mock_redis:
        mock_redis_instance = AsyncMock()
        mock_redis.return_value = mock_redis_instance

        cache = MultiLayerCache(service_config)
        await cache.initialize()

        # Perform concurrent sets
        tasks = [cache.set(f"key{i}", f"value{i}") for i in range(10)]
        results = await asyncio.gather(*tasks)

        assert all(r is True for r in results)
        assert cache.metrics["total_sets"] == 10
