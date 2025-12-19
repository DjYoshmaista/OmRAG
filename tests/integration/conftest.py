"""
Integration test configuration and fixtures.

Provides shared fixtures for testing service-to-service communication.
"""

import pytest
import pytest_asyncio
import asyncio
import httpx
import time
from typing import Dict, Any


# Service URLs
SERVICE_URLS = {
    "auth": "http://localhost:8013",
    "working_memory": "http://localhost:8003",
    "episodic_memory": "http://localhost:8004",
    "semantic_memory": "http://localhost:8005",
    "caching": "http://localhost:8006",
    "memory_manager": "http://localhost:8007",
    "consolidation": "http://localhost:8008",
    "distillation": "http://localhost:8009",
    "embedding": "http://localhost:8002",
    "vector_store": "http://localhost:8001",
    "llm_config": "http://localhost:8014",
    "training": "http://localhost:8015",
}


# @pytest.fixture(scope="session")
# def event_loop():
#     """Create an event loop for the test session."""
#     loop = asyncio.get_event_loop_policy().new_event_loop()
#     yield loop
#     loop.close()


@pytest_asyncio.fixture
async def auth_headers():
    """Authorization headers for integration tests.

    Skips tests if the auth service isn't available.
    """
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            health = await client.get(f"{SERVICE_URLS['auth']}/health", timeout=5.0)
        except httpx.RequestError:
            pytest.skip("auth service is not running on http://localhost:8013")
        if health.status_code != 200:
            pytest.skip("auth service is not healthy on http://localhost:8013")

        timestamp = str(int(time.time() * 1000000))
        register = await client.post(
            f"{SERVICE_URLS['auth']}/api/v1/auth/register",
            json={
                "username": f"int_user_{timestamp}",
                "email": f"int_{timestamp}@example.com",
                "password": "SecurePass123!",
            },
            timeout=10.0,
        )
        if register.status_code != 201:
            pytest.skip(f"failed to register integration test user: {register.status_code} {register.text}")

        token = register.json()["tokens"]["access_token"]
        return {"Authorization": f"Bearer {token}"}


@pytest_asyncio.fixture
async def http_client(auth_headers):
    """Async HTTP client for making requests to services.

    Uses an authenticated user token by default so tests can hit protected endpoints.
    """
    async with httpx.AsyncClient(timeout=30.0, headers=auth_headers) as client:
        yield client


@pytest_asyncio.fixture
async def check_services(http_client):
    """Check if all required services are running."""
    services_status = {}

    for service_name, url in SERVICE_URLS.items():
        try:
            response = await http_client.get(f"{url}/health")
            services_status[service_name] = response.status_code == 200
        except Exception as e:
            services_status[service_name] = False

    return services_status


@pytest.fixture
def service_url():
    """Return service URLs."""
    return SERVICE_URLS


@pytest_asyncio.fixture
async def clean_test_data(http_client, service_url):
    """Clean up test data before and after tests."""
    # Cleanup function
    async def cleanup():
        # Clear working memory test sessions
        try:
            await http_client.post(
                f"{service_url['working_memory']}/clear",
                json={"session_id": "test_session"}
            )
        except:
            pass

        # Clear caching service
        try:
            await http_client.post(f"{service_url['caching']}/clear")
        except:
            pass

    # Clean before test
    await cleanup()

    yield

    # Clean after test
    await cleanup()


@pytest.fixture
def sample_episode():
    """Sample episode data for testing."""
    return {
        "id": "test_episode_001",
        "problem": {
            "description": "Test problem description",
            "category": "testing",
            "difficulty": 5,
            "domain": "integration_tests",
            "context": {"test": "true"}
        },
        "plan": {
            "strategy": "Test execution strategy",
            "subtasks": [
                {
                    "id": "1",
                    "description": "Step 1",
                    "tool": "test_tool",
                    "parameters": {},
                    "dependencies": [],
                    "output_type": "string"
                }
            ],
            "estimated_duration": 1.0,
            "confidence": 0.8
        },
        "trajectory": {
            "steps": [
                {
                    "step_number": 1,
                    "subtask_id": "1",
                    "tool": "test_tool",
                    "input": "test input",
                    "output": "test output",
                    "status": "STEP_STATUS_SUCCESS",
                    "duration": 0.5
                }
            ],
            "total_duration": 0.5,
            "tool_call_count": 1,
            "retry_count": 0
        },
        "outcome": {
            "success": True,
            "result": "Test completed successfully",
            "reward": 0.9,
            "quality_score": 0.85,
            "metrics": {"accuracy": 0.95}
        },
        "metadata": {
            "tags": ["test", "integration"],
            "sessionId": "test_session_001",
            "customFields": {
                "source": "integration_test",
                "priority": "5"
            }
        }
    }


@pytest.fixture
def sample_principle():
    """Sample principle data for testing."""
    return {
        "id": "test_principle_001",
        "title": "Test Principle",
        "description": "A test principle for integration testing",
        "category": "testing",
        "domain": "integration_tests",
        "confidence": 0.85,
        "qualityScore": 0.9,
        "episodeCount": 1,
        "consolidationStrength": 0.8,
        "sourceEpisodeIds": ["test_episode_001"],
        "applicableContexts": ["integration_tests", "testing"],
        "tags": ["test", "integration"],
        "metadata": {
            "created_by": "integration_test",
            "test_type": "integration"
        },
        "retrievalCount": 0,
        "applicationCount": 0,
        "successRate": 0.0,
        "version": 1,
        "isActive": True,
        "isArchived": False
    }


@pytest.fixture
def sample_embedding():
    """Sample embedding vector for testing."""
    import numpy as np
    return np.random.rand(768).tolist()


def wait_for_service(url: str, timeout: int = 30) -> bool:
    """Wait for a service to be available."""
    import requests
    start = time.time()

    while time.time() - start < timeout:
        try:
            response = requests.get(f"{url}/health", timeout=2)
            if response.status_code == 200:
                return True
        except:
            pass
        time.sleep(1)

    return False
