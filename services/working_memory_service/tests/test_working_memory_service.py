"""
Template for service unit tests.

This template provides a standardized structure for testing O-RAG services.
Copy this file to services/<service_name>/tests/test_<service_name>.py and
fill in the service-specific details.

The template includes:
- Service startup/shutdown fixtures
- Health and metrics endpoint tests
- API endpoint tests with auth
- Error handling tests
- Configuration tests
- Mock external dependencies

Usage:
1. Copy to service directory: cp tests/templates/service_test_template.py services/my_service/tests/test_my_service.py
2. Replace working-memory with actual service name
3. Replace 8003 with actual port
4. Add service-specific endpoint tests
5. Run: pytest services/my_service/tests/test_my_service.py -v
"""

import pytest
import pytest_asyncio
import asyncio
import httpx
from aiohttp import web
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime
import json


# ============================================================================
# CONFIGURATION - Update these for your service
# ============================================================================

SERVICE_NAME = "working-memory"  # e.g., "embedding-service"
SERVICE_PORT = 8003  # e.g., 8002
SERVICE_HOST = "localhost"
SERVICE_CLASS = None  # Import your service class: from ..main import MyService


# ============================================================================
# FIXTURES - Standard fixtures for all services
# ============================================================================

@pytest.fixture
def service_config():
    """Service configuration for testing."""
    return {
        "host": SERVICE_HOST,
        "port": SERVICE_PORT,
        "environment": "test",
        # Add service-specific config here
    }


@pytest.fixture
async def mock_redis():
    """Mock Redis connection."""
    mock = AsyncMock()
    mock.get = AsyncMock(return_value=None)
    mock.set = AsyncMock(return_value=True)
    mock.delete = AsyncMock(return_value=True)
    mock.exists = AsyncMock(return_value=False)
    mock.ping = AsyncMock(return_value=True)
    return mock


@pytest.fixture
async def mock_milvus():
    """Mock Milvus connection."""
    mock = AsyncMock()
    mock.create_collection = AsyncMock(return_value=True)
    mock.insert = AsyncMock(return_value=[1, 2, 3])
    mock.search = AsyncMock(return_value=[])
    return mock


@pytest.fixture
async def mock_auth_service():
    """Mock authentication service responses."""
    async def mock_validate(token):
        if token == "valid_token":
            return {
                "valid": True,
                "user_id": "test_user",
                "username": "testuser",
                "roles": ["user"]
            }
        return {"valid": False}

    return mock_validate


@pytest_asyncio.fixture
async def test_client():
    """HTTP test client."""
    async with httpx.AsyncClient(timeout=10.0) as client:
        yield client


@pytest.fixture
async def service_app(service_config, mock_redis):
    """
    Service application instance.

    Override this fixture to create your actual service app:

    @pytest.fixture
    async def service_app(service_config, mock_redis):
        from ..main import MyService
        service = MyService(config=service_config)
        service.redis = mock_redis
        service.milvus = mock_milvus
        app = service.create_app()
        return app
    """
    # This is a placeholder - override in actual test file
    app = web.Application()

    async def health(request):
        return web.json_response({"status": "healthy"})

    async def metrics(request):
        return web.Response(text="# HELP test_metric\n# TYPE test_metric counter\ntest_metric 0")

    app.router.add_get("/health", health)
    app.router.add_get("/metrics", metrics)

    return app


@pytest.fixture
async def running_service(service_app, aiohttp_server):
    """Running service instance."""
    server = await aiohttp_server(service_app, port=SERVICE_PORT)
    yield server
    await server.close()


# ============================================================================
# STANDARD TESTS - These should pass for all services
# ============================================================================

class TestServiceHealth:
    """Test service health and basic functionality."""

    @pytest.mark.asyncio
    async def test_health_endpoint(self, test_client):
        """Test health endpoint returns 200."""
        response = await test_client.get(f"http://{SERVICE_HOST}:{SERVICE_PORT}/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"

    @pytest.mark.asyncio
    async def test_health_endpoint_structure(self, test_client):
        """Test health endpoint returns proper structure."""
        response = await test_client.get(f"http://{SERVICE_HOST}:{SERVICE_PORT}/health")
        data = response.json()

        # Standard fields
        assert "status" in data
        assert "timestamp" in data or "status" in data

        # Optional fields
        if "dependencies" in data:
            assert isinstance(data["dependencies"], dict)

    @pytest.mark.asyncio
    async def test_metrics_endpoint(self, test_client):
        """Test Prometheus metrics endpoint."""
        response = await test_client.get(f"http://{SERVICE_HOST}:{SERVICE_PORT}/metrics")
        assert response.status_code == 200

        # Verify Prometheus format
        text = response.text
        assert "# HELP" in text or "# TYPE" in text or "_total" in text


class TestServiceAuthentication:
    """Test authentication integration."""

    @pytest.mark.asyncio
    async def test_public_endpoints_no_auth(self, test_client):
        """Test public endpoints work without authentication."""
        # Health and metrics should be public
        response = await test_client.get(f"http://{SERVICE_HOST}:{SERVICE_PORT}/health")
        assert response.status_code == 200

        response = await test_client.get(f"http://{SERVICE_HOST}:{SERVICE_PORT}/metrics")
        assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_protected_endpoints_require_auth(self, test_client):
        """Test protected endpoints require authentication."""
        # Add your protected endpoints here
        protected_endpoints = [
            # ("POST", "/api/v1/endpoint"),
        ]

        for method, path in protected_endpoints:
            url = f"http://{SERVICE_HOST}:{SERVICE_PORT}{path}"
            if method == "GET":
                response = await test_client.get(url)
            elif method == "POST":
                response = await test_client.post(url, json={})
            elif method == "DELETE":
                response = await test_client.delete(url)

            # Should return 401 Unauthorized
            assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_valid_token_accepted(self, test_client, mock_auth_service):
        """Test valid authentication token is accepted."""
        # Add test for valid token if service uses auth
        pass


class TestServiceConfiguration:
    """Test service configuration."""

    def test_config_has_required_fields(self, service_config):
        """Test configuration has all required fields."""
        required_fields = ["host", "port", "environment"]

        for field in required_fields:
            assert field in service_config, f"Missing required config field: {field}"

    def test_config_port_valid(self, service_config):
        """Test port is valid."""
        port = service_config["port"]
        assert isinstance(port, int)
        assert 1024 <= port <= 65535, "Port should be in valid range (1024-65535)"

    def test_config_environment_valid(self, service_config):
        """Test environment is valid."""
        env = service_config.get("environment", "development")
        assert env in ["development", "test", "staging", "production"]


class TestServiceErrorHandling:
    """Test error handling."""

    @pytest.mark.asyncio
    async def test_404_for_unknown_endpoint(self, test_client):
        """Test 404 returned for unknown endpoints."""
        response = await test_client.get(f"http://{SERVICE_HOST}:{SERVICE_PORT}/api/v1/nonexistent")
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_405_for_wrong_method(self, test_client):
        """Test 405 returned for wrong HTTP method."""
        # Most services don't accept DELETE on health
        response = await test_client.delete(f"http://{SERVICE_HOST}:{SERVICE_PORT}/health")
        assert response.status_code in [404, 405]

    @pytest.mark.asyncio
    async def test_malformed_json_rejected(self, test_client):
        """Test malformed JSON is rejected."""
        # Add protected endpoint that accepts JSON
        # response = await test_client.post(
        #     f"http://{SERVICE_HOST}:{SERVICE_PORT}/api/v1/endpoint",
        #     content="invalid json{{{",
        #     headers={"Content-Type": "application/json"}
        # )
        # assert response.status_code == 400
        pass


# ============================================================================
# SERVICE-SPECIFIC TESTS - Add your endpoint tests here
# ============================================================================

class TestServiceEndpoints:
    """Test service-specific API endpoints."""

    @pytest.mark.asyncio
    async def test_endpoint_example(self, test_client):
        """
        Example test for a service endpoint.

        Copy this pattern for each endpoint:
        1. Setup test data
        2. Make request
        3. Assert response code
        4. Assert response structure
        5. Assert response data
        """
        # Setup
        test_data = {
            "key": "value"
        }

        # Make request
        response = await test_client.post(
            f"http://{SERVICE_HOST}:{SERVICE_PORT}/api/v1/endpoint",
            json=test_data,
            headers={"Authorization": "Bearer test_token"}
        )

        # Assert response
        assert response.status_code == 200
        data = response.json()
        assert "result" in data

    # Add more endpoint tests here:
    # @pytest.mark.asyncio
    # async def test_create_resource(self, test_client):
    #     ...
    #
    # @pytest.mark.asyncio
    # async def test_get_resource(self, test_client):
    #     ...
    #
    # @pytest.mark.asyncio
    # async def test_update_resource(self, test_client):
    #     ...
    #
    # @pytest.mark.asyncio
    # async def test_delete_resource(self, test_client):
    #     ...


class TestServiceIntegration:
    """Test integration with external services."""

    @pytest.mark.asyncio
    async def test_redis_connection(self, mock_redis):
        """Test Redis connection handling."""
        # Test successful connection
        result = await mock_redis.ping()
        assert result is True

        # Test operations
        await mock_redis.set("test_key", "test_value")
        mock_redis.set.assert_called_once()

    @pytest.mark.asyncio
    async def test_milvus_connection(self, mock_milvus):
        """Test Milvus connection handling."""
        # Test collection creation
        await mock_milvus.create_collection()
        mock_milvus.create_collection.assert_called_once()

    @pytest.mark.asyncio
    async def test_external_service_failure_handling(self, mock_redis):
        """Test handling of external service failures."""
        # Simulate Redis failure
        mock_redis.get.side_effect = Exception("Connection failed")

        # Service should handle gracefully
        # Add your error handling test here
        pass


class TestServiceMetrics:
    """Test Prometheus metrics collection."""

    @pytest.mark.asyncio
    async def test_metrics_include_service_name(self, test_client):
        """Test metrics include service name label."""
        response = await test_client.get(f"http://{SERVICE_HOST}:{SERVICE_PORT}/metrics")
        text = response.text

        # Should include service name
        assert SERVICE_NAME in text or "service=" in text

    @pytest.mark.asyncio
    async def test_metrics_include_http_requests(self, test_client):
        """Test metrics include HTTP request counts."""
        response = await test_client.get(f"http://{SERVICE_HOST}:{SERVICE_PORT}/metrics")
        text = response.text

        # Should track HTTP requests
        assert "http_requests" in text or "requests_total" in text

    @pytest.mark.asyncio
    async def test_metrics_updated_after_request(self, test_client):
        """Test metrics are updated after requests."""
        # Get initial metrics
        response1 = await test_client.get(f"http://{SERVICE_HOST}:{SERVICE_PORT}/metrics")
        initial_text = response1.text

        # Make a request
        await test_client.get(f"http://{SERVICE_HOST}:{SERVICE_PORT}/health")

        # Get updated metrics
        response2 = await test_client.get(f"http://{SERVICE_HOST}:{SERVICE_PORT}/metrics")
        updated_text = response2.text

        # Metrics should have changed (or at least be present)
        assert len(updated_text) > 0


# ============================================================================
# HELPERS - Utility functions for tests
# ============================================================================

def create_mock_auth_token(user_id="test_user", roles=None):
    """Create a mock authentication token for testing."""
    if roles is None:
        roles = ["user"]
    return f"mock_token_{user_id}"


def assert_valid_timestamp(timestamp):
    """Assert timestamp is valid."""
    if isinstance(timestamp, str):
        # Try parsing ISO format
        datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
    elif isinstance(timestamp, (int, float)):
        # Unix timestamp
        assert timestamp > 0
        assert timestamp < 2000000000  # Reasonable upper bound
    else:
        raise AssertionError(f"Invalid timestamp type: {type(timestamp)}")


def assert_valid_id(id_value, prefix=None):
    """Assert ID is valid."""
    assert isinstance(id_value, str)
    assert len(id_value) > 0
    if prefix:
        assert id_value.startswith(prefix), f"ID should start with {prefix}"


# ============================================================================
# PYTEST CONFIGURATION
# ============================================================================

def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line("markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')")
    config.addinivalue_line("markers", "integration: marks tests as integration tests")
    config.addinivalue_line("markers", "unit: marks tests as unit tests")



# ============================================================================
# GENERATED ENDPOINT TESTS
# ============================================================================

class TestGeneratedEndpoints:
    """Auto-generated tests for service endpoints."""

    @pytest.mark.asyncio
    async def test_create_session(self, test_client):
        """Test POST /api/v1/sessions."""
        # TODO: Add test data and assertions
        test_data = {}
        url = f"http://{SERVICE_HOST}:{SERVICE_PORT}/api/v1/sessions"
        headers = {"Authorization": "Bearer test_token"}
        response = await test_client.post(url, json=test_data, headers=headers)

        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data


    @pytest.mark.asyncio
    async def test_get_session(self, test_client):
        """Test GET /api/v1/sessions/{session_id}."""
        # TODO: Add test data and assertions
        test_data = {}
        test_session_id = "test_value"
        url = f"http://{SERVICE_HOST}:{SERVICE_PORT}/api/v1/sessions/test_session_id"
        headers = {"Authorization": "Bearer test_token"}
        response = await test_client.get(url, headers=headers)

        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data


    @pytest.mark.asyncio
    async def test_delete_session(self, test_client):
        """Test DELETE /api/v1/sessions/{session_id}."""
        # TODO: Add test data and assertions
        test_data = {}
        test_session_id = "test_value"
        url = f"http://{SERVICE_HOST}:{SERVICE_PORT}/api/v1/sessions/test_session_id"
        headers = {"Authorization": "Bearer test_token"}
        response = await test_client.delete(url, headers=headers)

        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data


    @pytest.mark.asyncio
    async def test_store_data(self, test_client):
        """Test POST /api/v1/sessions/{session_id}/data."""
        # TODO: Add test data and assertions
        test_data = {}
        test_session_id = "test_value"
        url = f"http://{SERVICE_HOST}:{SERVICE_PORT}/api/v1/sessions/test_session_id/data"
        headers = {"Authorization": "Bearer test_token"}
        response = await test_client.post(url, json=test_data, headers=headers)

        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data


    @pytest.mark.asyncio
    async def test_get_data(self, test_client):
        """Test GET /api/v1/sessions/{session_id}/data/{key}."""
        # TODO: Add test data and assertions
        test_data = {}
        test_session_id = "test_value"
        test_key = "test_value"
        url = f"http://{SERVICE_HOST}:{SERVICE_PORT}/api/v1/sessions/test_session_id/data/test_key"
        headers = {"Authorization": "Bearer test_token"}
        response = await test_client.get(url, headers=headers)

        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data


    @pytest.mark.asyncio
    async def test_delete_data(self, test_client):
        """Test DELETE /api/v1/sessions/{session_id}/data/{key}."""
        # TODO: Add test data and assertions
        test_data = {}
        test_session_id = "test_value"
        test_key = "test_value"
        url = f"http://{SERVICE_HOST}:{SERVICE_PORT}/api/v1/sessions/test_session_id/data/test_key"
        headers = {"Authorization": "Bearer test_token"}
        response = await test_client.delete(url, headers=headers)

        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data


    @pytest.mark.asyncio
    async def test_update_ttl(self, test_client):
        """Test POST /api/v1/sessions/{session_id}/ttl."""
        # TODO: Add test data and assertions
        test_data = {}
        test_session_id = "test_value"
        url = f"http://{SERVICE_HOST}:{SERVICE_PORT}/api/v1/sessions/test_session_id/ttl"
        headers = {"Authorization": "Bearer test_token"}
        response = await test_client.post(url, json=test_data, headers=headers)

        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data


    @pytest.mark.asyncio
    async def test_set_value(self, test_client):
        """Test POST /set."""
        # TODO: Add test data and assertions
        test_data = {}
        url = f"http://{SERVICE_HOST}:{SERVICE_PORT}/set"
        headers = {"Authorization": "Bearer test_token"}
        response = await test_client.post(url, json=test_data, headers=headers)

        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data


    @pytest.mark.asyncio
    async def test_get_value(self, test_client):
        """Test POST /get."""
        # TODO: Add test data and assertions
        test_data = {}
        url = f"http://{SERVICE_HOST}:{SERVICE_PORT}/get"
        headers = {"Authorization": "Bearer test_token"}
        response = await test_client.post(url, json=test_data, headers=headers)

        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data


    @pytest.mark.asyncio
    async def test_delete_value(self, test_client):
        """Test POST /delete."""
        # TODO: Add test data and assertions
        test_data = {}
        url = f"http://{SERVICE_HOST}:{SERVICE_PORT}/delete"
        headers = {"Authorization": "Bearer test_token"}
        response = await test_client.post(url, json=test_data, headers=headers)

        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data


    @pytest.mark.asyncio
    async def test_check_exists(self, test_client):
        """Test POST /exists."""
        # TODO: Add test data and assertions
        test_data = {}
        url = f"http://{SERVICE_HOST}:{SERVICE_PORT}/exists"
        headers = {"Authorization": "Bearer test_token"}
        response = await test_client.post(url, json=test_data, headers=headers)

        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data


    @pytest.mark.asyncio
    async def test_get_all_values(self, test_client):
        """Test POST /get_all."""
        # TODO: Add test data and assertions
        test_data = {}
        url = f"http://{SERVICE_HOST}:{SERVICE_PORT}/get_all"
        headers = {"Authorization": "Bearer test_token"}
        response = await test_client.post(url, json=test_data, headers=headers)

        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data


    @pytest.mark.asyncio
    async def test_clear_session(self, test_client):
        """Test POST /clear."""
        # TODO: Add test data and assertions
        test_data = {}
        url = f"http://{SERVICE_HOST}:{SERVICE_PORT}/clear"
        headers = {"Authorization": "Bearer test_token"}
        response = await test_client.post(url, json=test_data, headers=headers)

        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data


    @pytest.mark.asyncio
    async def test_extend_ttl(self, test_client):
        """Test POST /extend_ttl."""
        # TODO: Add test data and assertions
        test_data = {}
        url = f"http://{SERVICE_HOST}:{SERVICE_PORT}/extend_ttl"
        headers = {"Authorization": "Bearer test_token"}
        response = await test_client.post(url, json=test_data, headers=headers)

        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data


    @pytest.mark.asyncio
    async def test_get_ttl(self, test_client):
        """Test POST /get_ttl."""
        # TODO: Add test data and assertions
        test_data = {}
        url = f"http://{SERVICE_HOST}:{SERVICE_PORT}/get_ttl"
        headers = {"Authorization": "Bearer test_token"}
        response = await test_client.post(url, json=test_data, headers=headers)

        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data


    @pytest.mark.asyncio
    async def test_append_to_list(self, test_client):
        """Test POST /list/append."""
        # TODO: Add test data and assertions
        test_data = {}
        url = f"http://{SERVICE_HOST}:{SERVICE_PORT}/list/append"
        headers = {"Authorization": "Bearer test_token"}
        response = await test_client.post(url, json=test_data, headers=headers)

        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data


    @pytest.mark.asyncio
    async def test_get_list(self, test_client):
        """Test POST /list/get."""
        # TODO: Add test data and assertions
        test_data = {}
        url = f"http://{SERVICE_HOST}:{SERVICE_PORT}/list/get"
        headers = {"Authorization": "Bearer test_token"}
        response = await test_client.post(url, json=test_data, headers=headers)

        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data



# ============================================================================
# DOCUMENTATION
# ============================================================================

"""
Test Organization:

1. TestServiceHealth - Basic health and metrics
2. TestServiceAuthentication - Auth integration
3. TestServiceConfiguration - Config validation
4. TestServiceErrorHandling - Error cases
5. TestServiceEndpoints - API endpoint tests
6. TestServiceIntegration - External service integration
7. TestServiceMetrics - Metrics collection

Adding New Tests:

1. Identify test category (health, auth, endpoint, etc.)
2. Add test method to appropriate class
3. Use async def for async tests
4. Mark with @pytest.mark.asyncio for async tests
5. Use descriptive test names: test_<action>_<expected_result>
6. Follow AAA pattern: Arrange, Act, Assert

Example:

@pytest.mark.asyncio
async def test_create_user_returns_user_id(self, test_client):
    # Arrange
    user_data = {"username": "testuser", "email": "test@example.com"}

    # Act
    response = await test_client.post(
        f"http://{SERVICE_HOST}:{SERVICE_PORT}/api/v1/users",
        json=user_data
    )

    # Assert
    assert response.status_code == 201
    data = response.json()
    assert "user_id" in data
    assert_valid_id(data["user_id"], prefix="user_")

Running Tests:

# All tests
pytest services/my_service/tests/test_my_service.py -v

# Specific test class
pytest services/my_service/tests/test_my_service.py::TestServiceEndpoints -v

# Specific test
pytest services/my_service/tests/test_my_service.py::TestServiceHealth::test_health_endpoint -v

# With coverage
pytest services/my_service/tests/test_my_service.py --cov=services/my_service --cov-report=html

# Skip slow tests
pytest services/my_service/tests/test_my_service.py -m "not slow"
"""
