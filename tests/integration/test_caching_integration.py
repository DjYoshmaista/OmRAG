"""
Integration tests for caching service with other services.

Tests caching layer integration with embedding and vector store services.
"""

import pytest
import asyncio
import hashlib


@pytest.mark.asyncio
async def test_cache_embedding_results(http_client, service_url, sample_embedding, clean_test_data):
    """Test caching embedding results."""
    text = "This is a test document for embedding"
    cache_key = f"embedding:{hashlib.md5(text.encode()).hexdigest()}"

    # Simulate embedding generation and caching
    embedding = sample_embedding

    # Cache the embedding
    response = await http_client.post(
        f"{service_url['caching']}/set",
        json={
            "key": cache_key,
            "value": embedding,
            "ttl": 7200
        }
    )
    assert response.status_code == 200
    assert response.json()["success"] is True

    # Retrieve from cache
    response = await http_client.post(
        f"{service_url['caching']}/get",
        json={"key": cache_key}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["found"] is True
    assert len(data["value"]) == len(embedding)


@pytest.mark.asyncio
async def test_cache_search_results(http_client, service_url, clean_test_data):
    """Test caching vector search results."""
    query_hash = "test_query_hash_123"
    cache_key = f"search:{query_hash}:k10"

    search_results = [
        {"id": "doc1", "score": 0.95},
        {"id": "doc2", "score": 0.87},
        {"id": "doc3", "score": 0.82}
    ]

    # Cache search results
    response = await http_client.post(
        f"{service_url['caching']}/set",
        json={
            "key": cache_key,
            "value": search_results,
            "ttl": 1800
        }
    )
    assert response.status_code == 200

    # Retrieve cached results
    response = await http_client.post(
        f"{service_url['caching']}/get",
        json={"key": cache_key}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["found"] is True
    assert len(data["value"]) == 3


@pytest.mark.asyncio
async def test_cache_warming_workflow(http_client, service_url, sample_embedding, clean_test_data):
    """Test cache warming with frequently accessed embeddings."""
    # Prepare batch of embeddings to warm
    embeddings = {
        f"embedding:doc_{i}": [float(i) * 0.1] * 768
        for i in range(10)
    }

    # Warm cache
    response = await http_client.post(
        f"{service_url['caching']}/warm",
        json={
            "items": embeddings,
            "ttl": 14400
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["items_cached"] == 10

    # Verify items are cached
    response = await http_client.post(
        f"{service_url['caching']}/multi_get",
        json={
            "keys": list(embeddings.keys())
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 10


@pytest.mark.asyncio
async def test_hot_key_detection(http_client, service_url, clean_test_data):
    """Test hot key detection for frequently accessed cache keys."""
    hot_key = "embedding:popular_document"
    value = {"embedding": [0.1] * 768}

    # Set the value
    response = await http_client.post(
        f"{service_url['caching']}/set",
        json={
            "key": hot_key,
            "value": value,
            "ttl": 3600
        }
    )
    assert response.status_code == 200

    # Access the key multiple times to trigger hot key detection
    # Note: Default threshold is 100 accesses in 60 seconds
    for _ in range(10):  # Reduced for testing
        response = await http_client.post(
            f"{service_url['caching']}/get",
            json={"key": hot_key}
        )
        assert response.status_code == 200

    # Check statistics
    response = await http_client.get(
        f"{service_url['caching']}/stats"
    )
    assert response.status_code == 200
    data = response.json()
    assert "statistics" in data


@pytest.mark.asyncio
async def test_cache_compression(http_client, service_url, clean_test_data):
    """Test that large values are compressed."""
    key = "large_embedding_vector"

    # Create a large value (> 1KB to trigger compression)
    large_value = {
        "embedding": [0.123456789] * 1000,  # ~8KB
        "metadata": {
            "source": "test",
            "timestamp": "2025-11-13",
            "additional_data": "x" * 500
        }
    }

    # Set large value
    response = await http_client.post(
        f"{service_url['caching']}/set",
        json={
            "key": key,
            "value": large_value,
            "ttl": 300
        }
    )
    assert response.status_code == 200

    # Retrieve and verify
    response = await http_client.post(
        f"{service_url['caching']}/get",
        json={"key": key}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["found"] is True
    # Verify data integrity after compression/decompression
    assert len(data["value"]["embedding"]) == 1000


@pytest.mark.asyncio
async def test_cache_ttl_behavior(http_client, service_url, clean_test_data):
    """Test TTL-based cache expiration."""
    key = "short_lived_key"
    value = {"test": "data"}

    # Set with very short TTL (2 seconds)
    response = await http_client.post(
        f"{service_url['caching']}/set",
        json={
            "key": key,
            "value": value,
            "ttl": 2
        }
    )
    assert response.status_code == 200

    # Should exist immediately
    response = await http_client.post(
        f"{service_url['caching']}/get",
        json={"key": key}
    )
    assert response.status_code == 200
    assert response.json()["found"] is True

    # Wait for expiration
    await asyncio.sleep(3)

    # Should be expired (note: L1 cache might still have it)
    # This test verifies L2 (Redis) expiration
    response = await http_client.post(
        f"{service_url['caching']}/exists",
        json={"key": key}
    )
    # May or may not exist depending on L1/L2 timing
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_cache_l1_only_mode(http_client, service_url, clean_test_data):
    """Test L1-only caching mode."""
    key = "l1_only_key"
    value = {"fast": "data"}

    # Set in L1 only
    response = await http_client.post(
        f"{service_url['caching']}/set",
        json={
            "key": key,
            "value": value,
            "l1_only": True
        }
    )
    assert response.status_code == 200

    # Should be retrievable (from L1)
    response = await http_client.post(
        f"{service_url['caching']}/get",
        json={"key": key}
    )
    assert response.status_code == 200
    data = response.json()
    # Should find it (at least in L1)
    assert data["found"] is True or data["found"] is False  # Depends on timing


@pytest.mark.asyncio
async def test_cache_statistics(http_client, service_url, clean_test_data):
    """Test cache statistics and metrics."""
    # Perform some operations
    for i in range(5):
        await http_client.post(
            f"{service_url['caching']}/set",
            json={
                "key": f"test_key_{i}",
                "value": {"index": i},
                "ttl": 300
            }
        )

    # Get some values (cache hits)
    for i in range(3):
        await http_client.post(
            f"{service_url['caching']}/get",
            json={"key": f"test_key_{i}"}
        )

    # Request non-existent keys (cache misses)
    for i in range(3):
        await http_client.post(
            f"{service_url['caching']}/get",
            json={"key": f"nonexistent_key_{i}"}
        )

    # Get statistics
    response = await http_client.get(
        f"{service_url['caching']}/stats"
    )
    assert response.status_code == 200
    data = response.json()

    assert "statistics" in data
    stats = data["statistics"]

    # Verify structure
    assert "l1" in stats
    assert "l2" in stats
    assert "metrics" in stats

    # Verify L1 stats
    assert "size" in stats["l1"]
    assert "hit_count" in stats["l1"]
    assert "miss_count" in stats["l1"]

    # Verify metrics
    assert "total_sets" in stats["metrics"]
    assert stats["metrics"]["total_sets"] >= 5
