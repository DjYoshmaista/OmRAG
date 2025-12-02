"""
Benchmark test configuration and fixtures.

Provides shared fixtures for performance benchmarking.
"""

import pytest
import pytest_asyncio
import httpx


# Service URLs for benchmarking
SERVICE_URLS = {
    "api_gateway": "http://localhost:8000",
    "working_memory": "http://localhost:8003",
    "episodic_memory": "http://localhost:8004",
    "semantic_memory": "http://localhost:8005",
    "caching": "http://localhost:8006",
    "memory_manager": "http://localhost:8007",
    "embedding": "http://localhost:8002",
    "vector_store": "http://localhost:8001",
    "llm_config": "http://localhost:8014",
    "training": "http://localhost:8015",
}


@pytest_asyncio.fixture
async def http_client():
    """Async HTTP client for making requests to services in benchmarks."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        yield client


@pytest.fixture
def service_url():
    """Return service URLs for benchmarking."""
    return SERVICE_URLS


@pytest.fixture
def benchmark_config():
    """Configuration for pytest-benchmark."""
    return {
        "min_rounds": 5,
        "max_time": 1.0,
        "warmup": True,
        "disable_gc": True,
    }
