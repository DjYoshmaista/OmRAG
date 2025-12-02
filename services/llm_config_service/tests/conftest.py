"""
Shared test fixtures for LLM Config Service.

✓ FUNCTIONAL - Complete test infrastructure
"""
import pytest
import pytest_asyncio
from typing import AsyncGenerator
import redis.asyncio as aioredis
from fastapi.testclient import TestClient

# Import service components
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from services.llm_config_service.conf import confClass as Config
from services.llm_config_service.llm_manager import LLMManager
from services.llm_config_service.models import LLMConfig, LLMConfigParameters


@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for async tests."""
    import asyncio
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def redis_client() -> AsyncGenerator[aioredis.Redis, None]:
    """Create a Redis client for testing."""
    client = aioredis.from_url(
        Config.get_redis_url(),
        max_connections=10,
        decode_responses=True
    )

    # Clean up any existing test data
    await client.flushdb()

    yield client

    # Cleanup after tests
    await client.flushdb()
    await client.close()


@pytest_asyncio.fixture
async def llm_manager(redis_client: aioredis.Redis) -> AsyncGenerator[LLMManager, None]:
    """Create an LLMManager instance for testing."""
    manager = LLMManager(redis_client)
    await manager.initialize_providers()

    yield manager

    await manager.close()


@pytest.fixture
def sample_config() -> LLMConfig:
    """Create a sample LLM configuration for testing."""
    return LLMConfig(
        user_id="test_user_123",
        provider_id="openai",
        model_id="gpt-4",
        api_key="sk-test-key-123",
        parameters=LLMConfigParameters(
            temperature=0.7,
            top_p=0.9,
            max_tokens=2048
        )
    )


@pytest.fixture
def anthropic_config() -> LLMConfig:
    """Create an Anthropic configuration for testing."""
    return LLMConfig(
        user_id="test_user_456",
        provider_id="anthropic",
        model_id="claude-3-sonnet",
        api_key="sk-ant-test-key-456",
        parameters=LLMConfigParameters(
            temperature=0.5,
            top_p=0.95,
            max_tokens=4096
        )
    )


@pytest.fixture
def local_config() -> LLMConfig:
    """Create a local model configuration for testing."""
    return LLMConfig(
        user_id="test_user_789",
        provider_id="local",
        model_id="llama-2-7b",
        custom_endpoint="http://localhost:11434",
        parameters=LLMConfigParameters(
            temperature=0.8,
            max_tokens=1024
        )
    )


@pytest_asyncio.fixture
async def app_client(llm_manager: LLMManager):
    """Create a test client for the FastAPI app."""
    from services.llm_config_service.main import app
    from services.llm_config_service import main as main_module

    # Override the global manager
    main_module.llm_manager = llm_manager
    main_module.redis_client = llm_manager.redis

    with TestClient(app) as client:
        yield client
