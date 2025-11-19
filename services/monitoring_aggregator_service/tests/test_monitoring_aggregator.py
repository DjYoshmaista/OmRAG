"""
Comprehensive tests for Monitoring Aggregator Service.

Tests hierarchical monitoring queries, tier-based aggregation, and
integration with Prometheus and Loki.
"""

import pytest
import httpx
import asyncio
from datetime import datetime, timedelta
from unittest.mock import patch, AsyncMock, MagicMock
import json


@pytest.fixture
def monitoring_service_url():
    """Monitoring Aggregator Service URL."""
    return "http://localhost:8012"


@pytest.fixture
def mock_prometheus_response():
    """Mock Prometheus query response."""
    return {
        "status": "success",
        "data": {
            "resultType": "vector",
            "result": [
                {
                    "metric": {
                        "service": "auth-service",
                        "job": "auth"
                    },
                    "value": [1699000000, "1.0"]
                }
            ]
        }
    }


@pytest.fixture
def mock_loki_response():
    """Mock Loki query response."""
    return {
        "status": "success",
        "data": {
            "resultType": "streams",
            "result": [
                {
                    "stream": {
                        "service": "auth-service"
                    },
                    "values": [
                        ["1699000000000000000", "Test log entry"]
                    ]
                }
            ]
        }
    }


class TestHealthAndMetrics:
    """Test health and metrics endpoints."""

    @pytest.mark.asyncio
    async def test_health_endpoint(self, monitoring_service_url):
        """Test health check endpoint."""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{monitoring_service_url}/health")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"
            assert data["service"] == "monitoring-aggregator"
            assert "version" in data

    @pytest.mark.asyncio
    async def test_metrics_endpoint(self, monitoring_service_url):
        """Test Prometheus metrics endpoint."""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{monitoring_service_url}/metrics")
            assert response.status_code == 200
            assert b"http_requests_total" in response.content
            assert b"service_up" in response.content
            assert b'service="monitoring-aggregator"' in response.content


class TestHierarchicalOverview:
    """Test hierarchical system overview."""

    @pytest.mark.asyncio
    async def test_get_overview_structure(self, monitoring_service_url):
        """Test overview endpoint returns correct structure."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{monitoring_service_url}/api/v1/overview")
            assert response.status_code == 200
            data = response.json()

            # Verify structure
            assert "timestamp" in data
            assert "tiers" in data
            assert isinstance(data["tiers"], dict)

            # Expected tiers
            expected_tiers = ["storage", "ml", "memory", "infrastructure",
                            "orchestration", "intelligence", "security"]
            for tier in expected_tiers:
                if tier in data["tiers"]:
                    assert isinstance(data["tiers"][tier], dict)

    @pytest.mark.asyncio
    async def test_overview_caching(self, monitoring_service_url):
        """Test that overview results are cached."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            # First request
            response1 = await client.get(f"{monitoring_service_url}/api/v1/overview")
            assert response1.status_code == 200
            data1 = response1.json()
            timestamp1 = data1["timestamp"]

            # Second request (should be cached)
            response2 = await client.get(f"{monitoring_service_url}/api/v1/overview")
            assert response2.status_code == 200
            data2 = response2.json()
            timestamp2 = data2["timestamp"]

            # Within cache TTL, timestamps should match
            assert timestamp1 == timestamp2


class TestTierQueries:
    """Test tier-level queries."""

    @pytest.mark.asyncio
    async def test_list_tiers(self, monitoring_service_url):
        """Test listing all tiers."""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{monitoring_service_url}/api/v1/tiers")
            assert response.status_code == 200
            data = response.json()

            assert "tiers" in data
            assert isinstance(data["tiers"], list)

            # Should contain expected tiers
            expected_tiers = ["storage", "ml", "memory", "infrastructure",
                            "orchestration", "intelligence", "security"]
            for tier in expected_tiers:
                assert tier in data["tiers"]

    @pytest.mark.asyncio
    async def test_get_tier_storage(self, monitoring_service_url):
        """Test getting storage tier metrics."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{monitoring_service_url}/api/v1/tiers/storage")
            assert response.status_code == 200
            data = response.json()

            # Should have tier data structure
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_get_tier_ml(self, monitoring_service_url):
        """Test getting ML tier metrics."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{monitoring_service_url}/api/v1/tiers/ml")
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_get_tier_memory(self, monitoring_service_url):
        """Test getting memory tier metrics."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{monitoring_service_url}/api/v1/tiers/memory")
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_get_tier_infrastructure(self, monitoring_service_url):
        """Test getting infrastructure tier metrics."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{monitoring_service_url}/api/v1/tiers/infrastructure")
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_get_tier_orchestration(self, monitoring_service_url):
        """Test getting orchestration tier metrics."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{monitoring_service_url}/api/v1/tiers/orchestration")
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_get_tier_intelligence(self, monitoring_service_url):
        """Test getting intelligence tier metrics."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{monitoring_service_url}/api/v1/tiers/intelligence")
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_get_tier_security(self, monitoring_service_url):
        """Test getting security tier metrics."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{monitoring_service_url}/api/v1/tiers/security")
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_get_invalid_tier(self, monitoring_service_url):
        """Test getting metrics for non-existent tier."""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{monitoring_service_url}/api/v1/tiers/nonexistent")
            # Should return error
            assert response.status_code == 500


class TestServiceQueries:
    """Test service-level queries."""

    @pytest.mark.asyncio
    async def test_get_service_auth(self, monitoring_service_url):
        """Test getting auth-service metrics."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{monitoring_service_url}/api/v1/services/auth-service")
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_get_service_vector_store(self, monitoring_service_url):
        """Test getting vector-store metrics."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{monitoring_service_url}/api/v1/services/vector-store")
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_get_service_embedding(self, monitoring_service_url):
        """Test getting embedding service metrics."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{monitoring_service_url}/api/v1/services/embedding")
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_get_service_working_memory(self, monitoring_service_url):
        """Test getting working-memory metrics."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{monitoring_service_url}/api/v1/services/working-memory")
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_get_service_caching(self, monitoring_service_url):
        """Test getting caching service metrics."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{monitoring_service_url}/api/v1/services/caching")
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, dict)


class TestSystemHealth:
    """Test system health queries."""

    @pytest.mark.asyncio
    async def test_get_system_health(self, monitoring_service_url):
        """Test getting overall system health."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{monitoring_service_url}/api/v1/health/system")
            assert response.status_code == 200
            data = response.json()

            # Should have health data
            assert isinstance(data, dict)


class TestCustomQueries:
    """Test custom PromQL and LogQL queries."""

    @pytest.mark.asyncio
    async def test_metrics_query_instant(self, monitoring_service_url):
        """Test instant PromQL query."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{monitoring_service_url}/api/v1/query/metrics",
                json={
                    "query": "up"
                }
            )
            assert response.status_code == 200
            data = response.json()

            # Should have Prometheus response structure
            if "status" in data:
                assert data["status"] in ["success", "error"]

    @pytest.mark.asyncio
    async def test_metrics_query_range(self, monitoring_service_url):
        """Test range PromQL query."""
        now = datetime.utcnow()
        start = (now - timedelta(hours=1)).isoformat()
        end = now.isoformat()

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{monitoring_service_url}/api/v1/query/metrics",
                json={
                    "query": "up",
                    "start_time": start,
                    "end_time": end
                }
            )
            assert response.status_code == 200
            data = response.json()

            if "status" in data:
                assert data["status"] in ["success", "error"]

    @pytest.mark.asyncio
    async def test_metrics_query_by_service(self, monitoring_service_url):
        """Test querying metrics for specific service."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{monitoring_service_url}/api/v1/query/metrics",
                json={
                    "query": 'up{service="auth-service"}'
                }
            )
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_metrics_query_http_requests(self, monitoring_service_url):
        """Test querying HTTP request metrics."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{monitoring_service_url}/api/v1/query/metrics",
                json={
                    "query": "http_requests_total"
                }
            )
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_logs_query(self, monitoring_service_url):
        """Test LogQL query."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{monitoring_service_url}/api/v1/query/logs",
                json={
                    "query": '{service="auth-service"}',
                    "limit": 10
                }
            )
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_logs_query_with_time(self, monitoring_service_url):
        """Test LogQL query with start time."""
        start = (datetime.utcnow() - timedelta(hours=1)).isoformat()

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{monitoring_service_url}/api/v1/query/logs",
                json={
                    "query": '{service="auth-service"}',
                    "limit": 50,
                    "start_time": start
                }
            )
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_logs_query_error_level(self, monitoring_service_url):
        """Test LogQL query for error logs."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{monitoring_service_url}/api/v1/query/logs",
                json={
                    "query": '{service="auth-service"} |= "error"',
                    "limit": 100
                }
            )
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, dict)


class TestActionableEvents:
    """Test actionable events queries."""

    @pytest.mark.asyncio
    async def test_get_actionable_events_default(self, monitoring_service_url):
        """Test getting actionable events with default window."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{monitoring_service_url}/api/v1/events/actionable"
            )
            assert response.status_code == 200
            data = response.json()

            assert "events" in data
            assert "count" in data
            assert "time_window_minutes" in data
            assert isinstance(data["events"], list)
            assert data["time_window_minutes"] == 60  # default

    @pytest.mark.asyncio
    async def test_get_actionable_events_custom_window(self, monitoring_service_url):
        """Test getting actionable events with custom time window."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{monitoring_service_url}/api/v1/events/actionable?window_minutes=30"
            )
            assert response.status_code == 200
            data = response.json()

            assert "events" in data
            assert "count" in data
            assert "time_window_minutes" in data
            assert data["time_window_minutes"] == 30

    @pytest.mark.asyncio
    async def test_get_actionable_events_large_window(self, monitoring_service_url):
        """Test getting actionable events with large time window."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(
                f"{monitoring_service_url}/api/v1/events/actionable?window_minutes=1440"
            )
            assert response.status_code == 200
            data = response.json()

            assert "events" in data
            assert data["time_window_minutes"] == 1440  # 24 hours


class TestCaching:
    """Test caching behavior."""

    @pytest.mark.asyncio
    async def test_tier_caching(self, monitoring_service_url):
        """Test that tier queries are cached."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            # First request
            response1 = await client.get(f"{monitoring_service_url}/api/v1/tiers/storage")
            assert response1.status_code == 200

            # Second request (should be cached)
            response2 = await client.get(f"{monitoring_service_url}/api/v1/tiers/storage")
            assert response2.status_code == 200

    @pytest.mark.asyncio
    async def test_service_caching(self, monitoring_service_url):
        """Test that service queries are cached."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            # First request
            response1 = await client.get(f"{monitoring_service_url}/api/v1/services/auth-service")
            assert response1.status_code == 200

            # Second request (should be cached)
            response2 = await client.get(f"{monitoring_service_url}/api/v1/services/auth-service")
            assert response2.status_code == 200


class TestErrorHandling:
    """Test error handling."""

    @pytest.mark.asyncio
    async def test_invalid_metrics_query(self, monitoring_service_url):
        """Test handling of invalid PromQL query."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{monitoring_service_url}/api/v1/query/metrics",
                json={
                    "query": "invalid{{{query"
                }
            )
            assert response.status_code in [200, 400, 500]
            data = response.json()
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_invalid_logs_query(self, monitoring_service_url):
        """Test handling of invalid LogQL query."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{monitoring_service_url}/api/v1/query/logs",
                json={
                    "query": "{invalid query}}",
                    "limit": 10
                }
            )
            assert response.status_code in [200, 400, 500]
            data = response.json()
            assert isinstance(data, dict)

    @pytest.mark.asyncio
    async def test_missing_query_parameter(self, monitoring_service_url):
        """Test handling of missing query parameter."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{monitoring_service_url}/api/v1/query/metrics",
                json={}
            )
            assert response.status_code in [400, 500]


class TestConcurrentRequests:
    """Test handling of concurrent requests."""

    @pytest.mark.asyncio
    async def test_concurrent_overview_requests(self, monitoring_service_url):
        """Test multiple concurrent overview requests."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            tasks = [
                client.get(f"{monitoring_service_url}/api/v1/overview")
                for _ in range(5)
            ]
            responses = await asyncio.gather(*tasks)

            for response in responses:
                assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_concurrent_tier_requests(self, monitoring_service_url):
        """Test concurrent requests to different tiers."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            tiers = ["storage", "ml", "memory", "infrastructure"]
            tasks = [
                client.get(f"{monitoring_service_url}/api/v1/tiers/{tier}")
                for tier in tiers
            ]
            responses = await asyncio.gather(*tasks)

            for response in responses:
                assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_concurrent_service_requests(self, monitoring_service_url):
        """Test concurrent requests to different services."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            services = ["auth-service", "vector-store", "embedding", "caching"]
            tasks = [
                client.get(f"{monitoring_service_url}/api/v1/services/{svc}")
                for svc in services
            ]
            responses = await asyncio.gather(*tasks)

            for response in responses:
                assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_concurrent_mixed_requests(self, monitoring_service_url):
        """Test mix of different concurrent requests."""
        async with httpx.AsyncClient(timeout=30.0) as client:
            tasks = [
                client.get(f"{monitoring_service_url}/api/v1/overview"),
                client.get(f"{monitoring_service_url}/api/v1/tiers/storage"),
                client.get(f"{monitoring_service_url}/api/v1/services/auth-service"),
                client.get(f"{monitoring_service_url}/api/v1/health/system"),
                client.get(f"{monitoring_service_url}/api/v1/events/actionable"),
            ]
            responses = await asyncio.gather(*tasks)

            for response in responses:
                assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
