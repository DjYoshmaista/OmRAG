"""
Shared test fixtures for Training Service.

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

from services.training_service.conf import confClass as Config
from services.training_service.training_manager import TrainingManager
from services.training_service.models import (
    Dataset,
    TrainingJob,
    CreateJobRequest,
    TrainingConfig,
    JobStatus
)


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
async def training_manager(redis_client: aioredis.Redis) -> AsyncGenerator[TrainingManager, None]:
    """Create a TrainingManager instance for testing."""
    manager = TrainingManager(redis_client)

    yield manager

    await manager.close()


@pytest.fixture
def sample_dataset() -> Dataset:
    """Create a sample dataset for testing."""
    return Dataset(
        name="test_dataset",
        description="Test dataset for unit tests",
        size_bytes=1024000,
        example_count=1000,
        format="jsonl",
        path="/tmp/test_dataset.jsonl",
        metadata={"source": "test", "type": "synthetic"}
    )


@pytest.fixture
def sample_training_config() -> TrainingConfig:
    """Create a sample training configuration."""
    return TrainingConfig(
        epochs=5,
        batch_size=16,
        learning_rate=0.001,
        validation_split=0.2,
        early_stopping_patience=2,
        model_architecture="transformer_small"
    )


@pytest.fixture
def sample_create_job_request(sample_dataset: Dataset, sample_training_config: TrainingConfig) -> CreateJobRequest:
    """Create a sample job creation request."""
    return CreateJobRequest(
        user_id="test_user_123",
        dataset_id=sample_dataset.dataset_id,
        model_type="transformer",
        config=sample_training_config
    )


@pytest.fixture
def large_dataset() -> Dataset:
    """Create a large dataset for testing."""
    return Dataset(
        name="large_dataset",
        description="Large dataset for testing",
        size_bytes=1073741824,  # 1GB
        example_count=1000000,
        format="parquet",
        path="/tmp/large_dataset.parquet",
        version="2.0"
    )


@pytest.fixture
def minimal_job_request() -> CreateJobRequest:
    """Create a minimal job request (uses default config)."""
    return CreateJobRequest(
        user_id="test_user_456",
        dataset_id="dataset_456",
        model_type="lstm"
    )


@pytest_asyncio.fixture
async def app_client(training_manager: TrainingManager):
    """Create a test client for the FastAPI app."""
    from services.training_service.main import app
    from services.training_service import main as main_module

    # Override the global manager
    main_module.training_manager = training_manager
    main_module.redis_client = training_manager.redis

    with TestClient(app) as client:
        yield client
