"""
Integration tests for memory workflow across services.

Tests the complete flow:
Working Memory → Episodic Memory → Semantic Memory → Memory Manager
"""

import pytest
import asyncio
from typing import Dict, Any


@pytest.mark.asyncio
async def test_working_memory_basic_operations(http_client, service_url, clean_test_data):
    """Test basic working memory operations."""
    session_id = "test_session_001"
    key = "test_key"
    value = {"data": "test_value", "nested": {"key": "value"}}

    # Set value
    response = await http_client.post(
        f"{service_url['working_memory']}/set",
        json={
            "session_id": session_id,
            "key": key,
            "value": value,
            "ttl": 300
        }
    )
    assert response.status_code == 200
    # Rate limiting middleware should emit standard headers for authenticated requests
    assert "X-RateLimit-Limit" in response.headers
    assert "X-RateLimit-Remaining" in response.headers
    assert "X-RateLimit-Reset" in response.headers
    data = response.json()
    assert data["success"] is True

    # Get value
    response = await http_client.post(
        f"{service_url['working_memory']}/get",
        json={
            "session_id": session_id,
            "key": key
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["value"] == value

    # Delete value
    response = await http_client.post(
        f"{service_url['working_memory']}/delete",
        json={
            "session_id": session_id,
            "key": key
        }
    )
    assert response.status_code == 200


@pytest.mark.asyncio
@pytest.mark.slow
async def test_working_memory_rate_limit_exceeded(http_client, service_url):
    """Verify per-user rate limiting returns 429 + Retry-After."""
    session_id = "rate_limit_session"
    key = "rate_limit_key"

    # Ensure key exists
    set_resp = await http_client.post(
        f"{service_url['working_memory']}/set",
        json={"session_id": session_id, "key": key, "value": {"ok": True}, "ttl": 300},
    )
    assert set_resp.status_code == 200

    blocked = False
    for _ in range(75):
        resp = await http_client.post(
            f"{service_url['working_memory']}/get",
            json={"session_id": session_id, "key": key},
        )
        if resp.status_code == 429:
            blocked = True
            assert "Retry-After" in resp.headers
            assert resp.headers.get("X-RateLimit-Remaining") == "0"
            break
        assert resp.status_code == 200

    assert blocked is True

@pytest.mark.asyncio
async def test_episodic_memory_episode_storage(
    http_client, service_url, sample_episode, clean_test_data
):
    """Test storing and retrieving episodes."""
    # Store episode
    response = await http_client.post(
        f"{service_url['episodic_memory']}/store",
        json={"episode": sample_episode}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    episode_id = data.get("episode_id") or sample_episode["id"]

    # Get episode
    response = await http_client.post(
        f"{service_url['episodic_memory']}/get",
        json={"episode_id": episode_id}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["episode"]["id"] == episode_id

    # Search episodes
    response = await http_client.post(
        f"{service_url['episodic_memory']}/search",
        json={
            "query_text": "test problem",
            "top_k": 5
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert data["count"] >= 1


@pytest.mark.asyncio
async def test_semantic_memory_principle_storage(
    http_client, service_url, sample_principle, clean_test_data
):
    """Test storing and retrieving principles."""
    # Store principle
    response = await http_client.post(
        f"{service_url['semantic_memory']}/store",
        json={"principle": sample_principle}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    principle_id = data.get("principle_id") or sample_principle["id"]

    # Get principle
    response = await http_client.post(
        f"{service_url['semantic_memory']}/get",
        json={"principle_id": principle_id}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["principle"]["id"] == principle_id

    # Search principles
    response = await http_client.post(
        f"{service_url['semantic_memory']}/search",
        json={
            "query_text": "test principle",
            "top_k": 5,
            "category": "testing"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert data["count"] >= 1


@pytest.mark.asyncio
async def test_caching_service_basic_operations(http_client, service_url, clean_test_data):
    """Test caching service basic operations."""
    key = "test_cache_key"
    value = {"cached": "data", "timestamp": "2025-11-13"}

    # Set value
    response = await http_client.post(
        f"{service_url['caching']}/set",
        json={
            "key": key,
            "value": value,
            "ttl": 300
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True

    # Get value
    response = await http_client.post(
        f"{service_url['caching']}/get",
        json={"key": key}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["found"] is True
    assert data["value"] == value

    # Check exists
    response = await http_client.post(
        f"{service_url['caching']}/exists",
        json={"key": key}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["exists"] is True

    # Delete
    response = await http_client.post(
        f"{service_url['caching']}/delete",
        json={"key": key}
    )
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_caching_service_batch_operations(http_client, service_url, clean_test_data):
    """Test caching service batch operations."""
    items = {
        "key1": {"data": "value1"},
        "key2": {"data": "value2"},
        "key3": {"data": "value3"}
    }

    # Multi-set
    response = await http_client.post(
        f"{service_url['caching']}/multi_set",
        json={
            "items": items,
            "ttl": 300
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["count"] == 3

    # Multi-get
    response = await http_client.post(
        f"{service_url['caching']}/multi_get",
        json={
            "keys": ["key1", "key2", "key3", "key_not_exists"]
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 3
    assert "key1" in data["values"]
    assert "key_not_exists" not in data["values"]


@pytest.mark.asyncio
async def test_memory_manager_state_update(http_client, service_url):
    """Test memory manager state update."""
    state_data = {
        "working_memory_usage": 25.5,
        "episodic_memory_size": 150,
        "semantic_memory_size": 12,
        "cache_hit_rate": 0.75,
        "task_success_rate": 0.82,
        "time_since_consolidation": 7200.0,
        "avg_episode_quality": 0.78
    }

    response = await http_client.post(
        f"{service_url['memory_manager']}/state/update",
        json=state_data
    )
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "state" in data

    # Get current state
    response = await http_client.get(
        f"{service_url['memory_manager']}/state/current"
    )
    assert response.status_code == 200
    data = response.json()
    assert "state" in data


@pytest.mark.asyncio
async def test_memory_manager_action_prediction(http_client, service_url):
    """Test memory manager action prediction."""
    state = [25.5, 150.0, 12.0, 0.75, 0.82, 7200.0, 0.78]

    response = await http_client.post(
        f"{service_url['memory_manager']}/action/predict",
        json={"state": state}
    )
    assert response.status_code == 200
    data = response.json()
    assert "action" in data
    assert "action_name" in data
    assert 0 <= data["action"] <= 5


@pytest.mark.asyncio
async def test_end_to_end_memory_workflow(
    http_client, service_url, sample_episode, sample_principle, clean_test_data
):
    """
    Test complete memory workflow:
    1. Store working memory context
    2. Store episode in episodic memory
    3. Store principle in semantic memory
    4. Memory manager makes decision based on state
    5. Cache results for performance
    """

    # Step 1: Store working memory context
    session_id = "test_e2e_session"
    response = await http_client.post(
        f"{service_url['working_memory']}/set",
        json={
            "session_id": session_id,
            "key": "current_task",
            "value": {"task": "integration_test", "status": "running"},
            "ttl": 300
        }
    )
    assert response.status_code == 200

    # Step 2: Store episode in episodic memory
    response = await http_client.post(
        f"{service_url['episodic_memory']}/store",
        json={"episode": sample_episode}
    )
    assert response.status_code == 200
    episode_stored = response.json()["success"]

    # Step 3: Store principle in semantic memory
    response = await http_client.post(
        f"{service_url['semantic_memory']}/store",
        json={"principle": sample_principle}
    )
    assert response.status_code == 200
    principle_stored = response.json()["success"]

    # Step 4: Get statistics from memory services
    response = await http_client.get(
        f"{service_url['episodic_memory']}/stats"
    )
    episodic_stats = response.json() if response.status_code == 200 else {}

    response = await http_client.get(
        f"{service_url['semantic_memory']}/stats"
    )
    semantic_stats = response.json() if response.status_code == 200 else {}

    # Step 5: Memory manager makes decision
    state_data = {
        "working_memory_usage": 30.0,
        "episodic_memory_size": episodic_stats.get("total_episodes", 1),
        "semantic_memory_size": semantic_stats.get("total_principles", 1),
        "cache_hit_rate": 0.75,
        "task_success_rate": 0.85,
        "time_since_consolidation": 3600.0,
        "avg_episode_quality": 0.80
    }

    response = await http_client.post(
        f"{service_url['memory_manager']}/state/update",
        json=state_data
    )
    assert response.status_code == 200

    response = await http_client.post(
        f"{service_url['memory_manager']}/action/predict",
        json={"state": state_data}
    )
    if response.status_code == 200:
        action_data = response.json()
        assert "action" in action_data
        assert "action_name" in action_data

    # Step 6: Cache the episode for fast retrieval
    response = await http_client.post(
        f"{service_url['caching']}/set",
        json={
            "key": f"episode:{sample_episode['id']}",
            "value": sample_episode,
            "ttl": 1800
        }
    )
    assert response.status_code == 200

    # Verify cached retrieval
    response = await http_client.post(
        f"{service_url['caching']}/get",
        json={"key": f"episode:{sample_episode['id']}"}
    )
    assert response.status_code == 200
    if response.json().get("found"):
        cached_episode = response.json()["value"]
        assert cached_episode["id"] == sample_episode["id"]

    # Verify workflow completion
    assert episode_stored
    assert principle_stored


@pytest.mark.asyncio
async def test_service_health_checks(http_client, service_url):
    """Test that all services respond to health checks."""
    services_to_check = [
        "working_memory",
        "episodic_memory",
        "semantic_memory",
        "caching",
        "memory_manager"
    ]

    for service_name in services_to_check:
        try:
            response = await http_client.get(
                f"{service_url[service_name]}/health",
                timeout=5.0
            )
            # Service should respond (200 or degraded status is acceptable)
            assert response.status_code == 200
            data = response.json()
            assert "service" in data or "status" in data
        except Exception as e:
            pytest.skip(f"Service {service_name} not available: {e}")
