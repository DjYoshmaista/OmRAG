"""
Pytest configuration and fixtures for Agent Management Service tests.

✓ FUNCTIONAL - Comprehensive test infrastructure
"""
import pytest
import pytest_asyncio
from typing import AsyncGenerator
import redis.asyncio as redis
from httpx import AsyncClient

from services.agent_management_service.conf import confClass
from services.agent_management_service.main import app, manager as global_manager
from services.agent_management_service.agent_manager import AgentManager
from services.agent_management_service.models import (
    Agent, AgentType, AgentStatus, AgentPriority, CreateAgentRequest,
    AgentConfig, AgentCapability
)


# Test Configuration Override
@pytest.fixture(scope="session", autouse=True)
def configure_test_environment():
    """Configure test environment."""
    # Use test Redis DB
    confClass.REDIS_DB = 15  # Test DB
    confClass.ENABLE_MOCK_CLIENTS = True
    confClass.LOG_LEVEL = "INFO"


@pytest_asyncio.fixture
async def redis_client() -> AsyncGenerator[redis.Redis, None]:
    """Create test Redis client."""
    client = redis.Redis(
        host=confClass.REDIS_HOST,
        port=confClass.REDIS_PORT,
        db=confClass.REDIS_DB,
        password=confClass.REDIS_PASSWORD if confClass.REDIS_PASSWORD else None,
        decode_responses=False
    )

    # Clear test database
    await client.flushdb()

    yield client

    # Cleanup
    await client.flushdb()
    await client.aclose()

@pytest_asyncio.fixture
async def agent_manager(redis_client: redis.Redis) -> AsyncGenerator[AgentManager, None]:
    """Create test agent manager."""
    mgr = AgentManager(redis_client)
    await mgr.initialize_clients()

    yield mgr

    await mgr.close_clients()


@pytest_asyncio.fixture
async def http_client() -> AsyncGenerator[AsyncClient, None]:
    """Create test HTTP client for FastAPI app."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client


# Sample Agent Fixtures

@pytest.fixture
def sample_create_agent_request() -> CreateAgentRequest:
    """Sample agent creation request."""
    return CreateAgentRequest(
        user_id="test-user-123",
        agent_type=AgentType.EXECUTOR,
        name="Test Executor Agent",
        description="A test agent for execution tasks",
        priority=AgentPriority.NORMAL,
        tags=["test", "executor"],
        metadata={"test": True}
    )


@pytest.fixture
def sample_agent_config() -> AgentConfig:
    """Sample agent configuration."""
    return AgentConfig(
        llm_config_id="test-config-1",
        max_iterations=5,
        timeout_seconds=60,
        temperature=0.7,
        max_tokens=1000,
        memory_enabled=True,
        tools_enabled=True,
        capabilities=[
            AgentCapability(
                name="code_execution",
                version="1.0",
                description="Execute code",
                enabled=True
            ),
            AgentCapability(
                name="file_operations",
                version="1.0",
                description="File operations",
                enabled=True
            )
        ]
    )


@pytest_asyncio.fixture
async def sample_agent(
    agent_manager: AgentManager,
    sample_create_agent_request: CreateAgentRequest
) -> Agent:
    """Create a sample agent for testing."""
    agent = await agent_manager.create_agent(sample_create_agent_request)
    return agent


@pytest_asyncio.fixture
async def multiple_agents(
    agent_manager: AgentManager
) -> list[Agent]:
    """Create multiple agents for testing."""
    agents = []

    agent_types = [
        AgentType.PLANNER,
        AgentType.EXECUTOR,
        AgentType.MEMORY,
        AgentType.RETRIEVAL
    ]

    for i, agent_type in enumerate(agent_types):
        request = CreateAgentRequest(
            user_id="test-user-123",
            agent_type=agent_type,
            name=f"Test {agent_type.value.title()} Agent {i}",
            description=f"Test agent of type {agent_type.value}",
            priority=AgentPriority.NORMAL
        )
        agent = await agent_manager.create_agent(request)
        agents.append(agent)

    return agents


@pytest_asyncio.fixture
async def agent_different_user(agent_manager: AgentManager) -> Agent:
    """Create an agent for a different user."""
    request = CreateAgentRequest(
        user_id="test-user-456",
        agent_type=AgentType.PLANNER,
        name="Different User Agent",
        description="Agent owned by a different user"
    )
    return await agent_manager.create_agent(request)


# Mock Response Fixtures

@pytest.fixture
def mock_executor_response():
    """Mock executor service response."""
    return {
        "execution_id": "exec-123",
        "status": "success",
        "output": "Task completed successfully",
        "tools_used": ["code_exec"],
        "steps": [
            {"step": 1, "action": "analyze", "result": "Analysis complete"},
            {"step": 2, "action": "execute", "result": "Execution complete"}
        ],
        "iterations": 2,
        "tokens_used": 150,
        "duration_seconds": 5.2,
        "completed_at": "2025-11-26T10:00:00Z"
    }


@pytest.fixture
def mock_llm_config_response():
    """Mock LLM config service response."""
    return {
        "config_id": "config-123",
        "name": "executor-default",
        "model_type": "openai",
        "model_name": "gpt-4",
        "parameters": {
            "temperature": 0.7,
            "max_tokens": 2000
        },
        "is_active": True,
        "created_at": "2025-11-26T10:00:00Z"
    }


@pytest.fixture
def mock_meta_planner_response():
    """Mock meta planner service response."""
    return {
        "plan_id": "plan-123",
        "task": "Test task",
        "steps": [
            {
                "step": 1,
                "action": "analyze",
                "description": "Analyze requirements",
                "estimated_duration": 30,
                "tools": ["analysis_tool"]
            },
            {
                "step": 2,
                "action": "execute",
                "description": "Execute task",
                "estimated_duration": 60,
                "tools": ["execution_tool"]
            }
        ],
        "total_estimated_duration": 90,
        "confidence": 0.85,
        "created_at": "2025-11-26T10:00:00Z"
    }


# Utility Fixtures

@pytest.fixture
def valid_agent_id() -> str:
    """Sample valid agent ID."""
    return "550e8400-e29b-41d4-a716-446655440000"


@pytest.fixture
def invalid_agent_id() -> str:
    """Sample invalid agent ID."""
    return "invalid-id-123"


# Async Helper Functions

@pytest.fixture
def create_test_agents():
    """Helper function to create multiple test agents."""
    async def _create(agent_manager: AgentManager, count: int, user_id: str = "test-user") -> list[Agent]:
        agents = []
        for i in range(count):
            request = CreateAgentRequest(
                user_id=user_id,
                agent_type=AgentType.EXECUTOR,
                name=f"Test Agent {i}",
                description=f"Test agent number {i}"
            )
            agent = await agent_manager.create_agent(request)
            agents.append(agent)
        return agents
    return _create
