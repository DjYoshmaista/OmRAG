"""
Tests for Agent Management Service models.

✓ FUNCTIONAL - Comprehensive Pydantic model validation tests
"""
import pytest
from datetime import datetime
from pydantic import ValidationError

from services.agent_management_service.models import (
    AgentStatus, AgentType, AgentPriority, AgentCapability, AgentConfig,
    AgentMetrics, AgentState, Agent, CreateAgentRequest, UpdateAgentRequest,
    ExecuteAgentRequest, ExecutionResult, AgentListFilter, AgentStatistics,
    AgentEvent, BulkAgentOperation, BulkOperationResult
)


class TestEnums:
    """Test enum definitions."""

    def test_agent_status_values(self):
        """Test AgentStatus enum values."""
        assert AgentStatus.INITIALIZING.value == "initializing"
        assert AgentStatus.IDLE.value == "idle"
        assert AgentStatus.RUNNING.value == "running"
        assert AgentStatus.PAUSED.value == "paused"
        assert AgentStatus.COMPLETED.value == "completed"
        assert AgentStatus.FAILED.value == "failed"
        assert AgentStatus.TERMINATED.value == "terminated"

    def test_agent_type_values(self):
        """Test AgentType enum values."""
        assert AgentType.PLANNER.value == "planner"
        assert AgentType.EXECUTOR.value == "executor"
        assert AgentType.MEMORY.value == "memory"
        assert AgentType.RETRIEVAL.value == "retrieval"
        assert AgentType.CUSTOM.value == "custom"

    def test_agent_priority_values(self):
        """Test AgentPriority enum values."""
        assert AgentPriority.LOW.value == "low"
        assert AgentPriority.NORMAL.value == "normal"
        assert AgentPriority.HIGH.value == "high"
        assert AgentPriority.CRITICAL.value == "critical"


class TestAgentCapability:
    """Test AgentCapability model."""

    def test_valid_capability(self):
        """Test valid capability creation."""
        capability = AgentCapability(
            name="code_execution",
            version="1.0",
            description="Execute code",
            parameters={"max_runtime": 300},
            enabled=True
        )

        assert capability.name == "code_execution"
        assert capability.version == "1.0"
        assert capability.description == "Execute code"
        assert capability.parameters["max_runtime"] == 300
        assert capability.enabled is True

    def test_capability_defaults(self):
        """Test capability default values."""
        capability = AgentCapability(name="test")

        assert capability.version == "1.0"
        assert capability.description is None
        assert capability.parameters == {}
        assert capability.enabled is True

    def test_capability_dict_serialization(self):
        """Test capability serialization."""
        capability = AgentCapability(name="test", version="2.0")
        data = capability.model_dump()

        assert data["name"] == "test"
        assert data["version"] == "2.0"


class TestAgentConfig:
    """Test AgentConfig model."""

    def test_valid_config(self):
        """Test valid config creation."""
        config = AgentConfig(
            llm_config_id="config-123",
            max_iterations=10,
            timeout_seconds=300,
            temperature=0.7,
            max_tokens=2000,
            memory_enabled=True,
            tools_enabled=True,
            capabilities=[
                AgentCapability(name="tool1"),
                AgentCapability(name="tool2")
            ],
            custom_parameters={"key": "value"}
        )

        assert config.llm_config_id == "config-123"
        assert config.max_iterations == 10
        assert config.timeout_seconds == 300
        assert config.temperature == 0.7
        assert config.max_tokens == 2000
        assert config.memory_enabled is True
        assert config.tools_enabled is True
        assert len(config.capabilities) == 2
        assert config.custom_parameters["key"] == "value"

    def test_config_defaults(self):
        """Test config default values."""
        config = AgentConfig()

        assert config.llm_config_id is None
        assert config.max_iterations == 10
        assert config.timeout_seconds == 300
        assert config.temperature == 0.7
        assert config.max_tokens == 2000
        assert config.memory_enabled is True
        assert config.tools_enabled is True
        assert config.capabilities == []
        assert config.custom_parameters == {}

    def test_config_validation_max_iterations(self):
        """Test max_iterations validation."""
        with pytest.raises(ValidationError):
            AgentConfig(max_iterations=0)

        with pytest.raises(ValidationError):
            AgentConfig(max_iterations=101)

    def test_config_validation_timeout(self):
        """Test timeout validation."""
        with pytest.raises(ValidationError):
            AgentConfig(timeout_seconds=5)

        with pytest.raises(ValidationError):
            AgentConfig(timeout_seconds=4000)

    def test_config_validation_temperature(self):
        """Test temperature validation."""
        with pytest.raises(ValidationError):
            AgentConfig(temperature=-0.1)

        with pytest.raises(ValidationError):
            AgentConfig(temperature=2.1)


class TestAgentMetrics:
    """Test AgentMetrics model."""

    def test_valid_metrics(self):
        """Test valid metrics creation."""
        metrics = AgentMetrics(
            total_executions=10,
            successful_executions=8,
            failed_executions=2,
            average_duration_seconds=45.5,
            total_tokens_used=5000,
            last_execution_time=datetime.utcnow(),
            error_rate=0.2
        )

        assert metrics.total_executions == 10
        assert metrics.successful_executions == 8
        assert metrics.failed_executions == 2
        assert metrics.average_duration_seconds == 45.5
        assert metrics.total_tokens_used == 5000
        assert metrics.error_rate == 0.2

    def test_metrics_defaults(self):
        """Test metrics default values."""
        metrics = AgentMetrics()

        assert metrics.total_executions == 0
        assert metrics.successful_executions == 0
        assert metrics.failed_executions == 0
        assert metrics.average_duration_seconds == 0.0
        assert metrics.total_tokens_used == 0
        assert metrics.last_execution_time is None
        assert metrics.error_rate == 0.0


class TestAgentState:
    """Test AgentState model."""

    def test_valid_state(self):
        """Test valid state creation."""
        state = AgentState(
            current_task_id="task-123",
            iteration_count=5,
            context={"key": "value"},
            variables={"var1": 100},
            last_output="Output text",
            last_error="Error text",
            checkpoint_data={"checkpoint": "data"}
        )

        assert state.current_task_id == "task-123"
        assert state.iteration_count == 5
        assert state.context["key"] == "value"
        assert state.variables["var1"] == 100
        assert state.last_output == "Output text"
        assert state.last_error == "Error text"
        assert state.checkpoint_data["checkpoint"] == "data"

    def test_state_defaults(self):
        """Test state default values."""
        state = AgentState()

        assert state.current_task_id is None
        assert state.iteration_count == 0
        assert state.context == {}
        assert state.variables == {}
        assert state.last_output is None
        assert state.last_error is None
        assert state.checkpoint_data is None


class TestAgent:
    """Test Agent model."""

    def test_valid_agent(self):
        """Test valid agent creation."""
        agent = Agent(
            user_id="user-123",
            agent_type=AgentType.EXECUTOR,
            name="Test Agent",
            description="A test agent",
            status=AgentStatus.IDLE,
            priority=AgentPriority.NORMAL,
            tags=["test", "executor"],
            metadata={"key": "value"}
        )

        assert agent.user_id == "user-123"
        assert agent.agent_type == AgentType.EXECUTOR
        assert agent.name == "Test Agent"
        assert agent.description == "A test agent"
        assert agent.status == AgentStatus.IDLE
        assert agent.priority == AgentPriority.NORMAL
        assert "test" in agent.tags
        assert agent.metadata["key"] == "value"

    def test_agent_defaults(self):
        """Test agent default values."""
        agent = Agent(
            user_id="user-123",
            agent_type=AgentType.EXECUTOR,
            name="Test Agent"
        )

        assert agent.agent_id is not None  # Auto-generated UUID
        assert agent.description is None
        assert agent.status == AgentStatus.INITIALIZING
        assert agent.priority == AgentPriority.NORMAL
        assert isinstance(agent.config, AgentConfig)
        assert isinstance(agent.state, AgentState)
        assert isinstance(agent.metrics, AgentMetrics)
        assert agent.tags == []
        assert agent.metadata == {}
        assert agent.started_at is None
        assert agent.completed_at is None

    def test_agent_name_validation(self):
        """Test agent name validation."""
        with pytest.raises(ValidationError):
            Agent(
                user_id="user-123",
                agent_type=AgentType.EXECUTOR,
                name=""
            )

        with pytest.raises(ValidationError):
            Agent(
                user_id="user-123",
                agent_type=AgentType.EXECUTOR,
                name="x" * 201
            )


class TestCreateAgentRequest:
    """Test CreateAgentRequest model."""

    def test_valid_request(self):
        """Test valid request creation."""
        request = CreateAgentRequest(
            user_id="user-123",
            agent_type=AgentType.PLANNER,
            name="My Agent",
            description="Test description",
            priority=AgentPriority.HIGH,
            tags=["tag1", "tag2"],
            metadata={"meta": "data"}
        )

        assert request.user_id == "user-123"
        assert request.agent_type == AgentType.PLANNER
        assert request.name == "My Agent"
        assert request.description == "Test description"
        assert request.priority == AgentPriority.HIGH
        assert request.tags == ["tag1", "tag2"]
        assert request.metadata["meta"] == "data"

    def test_request_defaults(self):
        """Test request default values."""
        request = CreateAgentRequest(
            user_id="user-123",
            agent_type=AgentType.EXECUTOR,
            name="Agent"
        )

        assert request.description is None
        assert request.priority == AgentPriority.NORMAL
        assert request.config is None
        assert request.tags == []
        assert request.metadata == {}


class TestExecuteAgentRequest:
    """Test ExecuteAgentRequest model."""

    def test_valid_request(self):
        """Test valid request creation."""
        request = ExecuteAgentRequest(
            task="Test task",
            context={"key": "value"},
            parameters={"param": "value"},
            timeout_override=600
        )

        assert request.task == "Test task"
        assert request.context["key"] == "value"
        assert request.parameters["param"] == "value"
        assert request.timeout_override == 600

    def test_request_defaults(self):
        """Test request default values."""
        request = ExecuteAgentRequest(task="Test")

        assert request.context == {}
        assert request.parameters == {}
        assert request.timeout_override is None

    def test_task_validation(self):
        """Test task validation."""
        with pytest.raises(ValidationError):
            ExecuteAgentRequest(task="")

    def test_timeout_validation(self):
        """Test timeout validation."""
        with pytest.raises(ValidationError):
            ExecuteAgentRequest(task="Test", timeout_override=5)

        with pytest.raises(ValidationError):
            ExecuteAgentRequest(task="Test", timeout_override=4000)


class TestExecutionResult:
    """Test ExecutionResult model."""

    def test_valid_result(self):
        """Test valid result creation."""
        result = ExecutionResult(
            agent_id="agent-123",
            task="Test task",
            status="success",
            output="Result output",
            iterations=5,
            tokens_used=500,
            duration_seconds=10.5
        )

        assert result.agent_id == "agent-123"
        assert result.task == "Test task"
        assert result.status == "success"
        assert result.output == "Result output"
        assert result.iterations == 5
        assert result.tokens_used == 500
        assert result.duration_seconds == 10.5

    def test_result_defaults(self):
        """Test result default values."""
        result = ExecutionResult(
            agent_id="agent-123",
            task="Test",
            status="success"
        )

        assert result.execution_id is not None  # Auto-generated
        assert result.output is None
        assert result.error is None
        assert result.iterations == 0
        assert result.tokens_used == 0
        assert result.duration_seconds == 0.0
        assert result.context_updates == {}
        assert result.completed_at is None


class TestAgentListFilter:
    """Test AgentListFilter model."""

    def test_valid_filter(self):
        """Test valid filter creation."""
        filter_obj = AgentListFilter(
            user_id="user-123",
            agent_type=AgentType.EXECUTOR,
            status=AgentStatus.IDLE,
            priority=AgentPriority.HIGH,
            tags=["tag1", "tag2"],
            limit=100,
            offset=10
        )

        assert filter_obj.user_id == "user-123"
        assert filter_obj.agent_type == AgentType.EXECUTOR
        assert filter_obj.status == AgentStatus.IDLE
        assert filter_obj.priority == AgentPriority.HIGH
        assert filter_obj.tags == ["tag1", "tag2"]
        assert filter_obj.limit == 100
        assert filter_obj.offset == 10

    def test_filter_defaults(self):
        """Test filter default values."""
        filter_obj = AgentListFilter()

        assert filter_obj.user_id is None
        assert filter_obj.agent_type is None
        assert filter_obj.status is None
        assert filter_obj.priority is None
        assert filter_obj.tags is None
        assert filter_obj.limit == 50
        assert filter_obj.offset == 0

    def test_limit_validation(self):
        """Test limit validation."""
        with pytest.raises(ValidationError):
            AgentListFilter(limit=0)

        with pytest.raises(ValidationError):
            AgentListFilter(limit=501)


class TestAgentStatistics:
    """Test AgentStatistics model."""

    def test_valid_statistics(self):
        """Test valid statistics creation."""
        stats = AgentStatistics(
            total_agents=10,
            by_type={"executor": 5, "planner": 3, "memory": 2},
            by_status={"idle": 7, "running": 2, "completed": 1},
            total_executions=100,
            success_rate=0.95,
            average_duration=45.5
        )

        assert stats.total_agents == 10
        assert stats.by_type["executor"] == 5
        assert stats.by_status["idle"] == 7
        assert stats.total_executions == 100
        assert stats.success_rate == 0.95
        assert stats.average_duration == 45.5

    def test_statistics_defaults(self):
        """Test statistics default values."""
        stats = AgentStatistics()

        assert stats.total_agents == 0
        assert stats.by_type == {}
        assert stats.by_status == {}
        assert stats.total_executions == 0
        assert stats.success_rate == 0.0
        assert stats.average_duration == 0.0


class TestBulkAgentOperation:
    """Test BulkAgentOperation model."""

    def test_valid_operation(self):
        """Test valid operation creation."""
        operation = BulkAgentOperation(
            operation="start",
            agent_ids=["agent-1", "agent-2", "agent-3"],
            parameters={"param": "value"}
        )

        assert operation.operation == "start"
        assert len(operation.agent_ids) == 3
        assert operation.parameters["param"] == "value"

    def test_operation_validation(self):
        """Test operation validation."""
        with pytest.raises(ValidationError):
            BulkAgentOperation(operation="test", agent_ids=[])


class TestBulkOperationResult:
    """Test BulkOperationResult model."""

    def test_valid_result(self):
        """Test valid result creation."""
        result = BulkOperationResult(
            total_requested=10,
            successful=8,
            failed=2,
            agent_ids_succeeded=["agent-1", "agent-2"],
            errors=[{"agent_id": "agent-3", "error": "Failed"}]
        )

        assert result.total_requested == 10
        assert result.successful == 8
        assert result.failed == 2
        assert len(result.agent_ids_succeeded) == 2
        assert len(result.errors) == 1
