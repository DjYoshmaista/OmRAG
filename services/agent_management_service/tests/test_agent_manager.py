"""
Tests for Agent Manager business logic.

✓ FUNCTIONAL - Comprehensive business logic tests with Redis
"""
import pytest

from services.agent_management_service.models import (
    Agent, AgentStatus, AgentType, AgentPriority, CreateAgentRequest,
    UpdateAgentRequest, ExecuteAgentRequest, AgentListFilter
)


class TestAgentCRUD:
    """Test agent CRUD operations."""

    @pytest.mark.asyncio
    async def test_create_agent(self, agent_manager, sample_create_agent_request):
        """Test creating an agent."""
        agent = await agent_manager.create_agent(sample_create_agent_request)

        assert agent.agent_id is not None
        assert agent.user_id == sample_create_agent_request.user_id
        assert agent.agent_type == sample_create_agent_request.agent_type
        assert agent.name == sample_create_agent_request.name
        assert agent.status == AgentStatus.IDLE  # Should be IDLE after creation
        assert agent.priority == sample_create_agent_request.priority

    @pytest.mark.asyncio
    async def test_create_agent_with_llm_config(self, agent_manager, sample_create_agent_request):
        """Test creating agent gets LLM config."""
        agent = await agent_manager.create_agent(sample_create_agent_request)

        # Mock client should have provided a config ID
        assert agent.config.llm_config_id is not None

    @pytest.mark.asyncio
    async def test_create_multiple_agents(self, agent_manager):
        """Test creating multiple agents for the same user."""
        agents = []
        for i in range(5):
            request = CreateAgentRequest(
                user_id="test-user",
                agent_type=AgentType.EXECUTOR,
                name=f"Agent {i}"
            )
            agent = await agent_manager.create_agent(request)
            agents.append(agent)

        assert len(agents) == 5
        assert len(set(a.agent_id for a in agents)) == 5  # All unique IDs

    @pytest.mark.asyncio
    async def test_create_agent_exceeds_limit(self, agent_manager, create_test_agents):
        """Test creating agents exceeds user limit."""
        # Create max agents
        await create_test_agents(agent_manager, 100, "test-user")

        # Try to create one more
        request = CreateAgentRequest(
            user_id="test-user",
            agent_type=AgentType.EXECUTOR,
            name="Extra Agent"
        )

        with pytest.raises(ValueError, match="maximum agent limit"):
            await agent_manager.create_agent(request)

    @pytest.mark.asyncio
    async def test_get_agent(self, agent_manager, sample_agent):
        """Test getting an agent by ID."""
        retrieved = await agent_manager.get_agent(sample_agent.agent_id)

        assert retrieved is not None
        assert retrieved.agent_id == sample_agent.agent_id
        assert retrieved.name == sample_agent.name
        assert retrieved.user_id == sample_agent.user_id

    @pytest.mark.asyncio
    async def test_get_nonexistent_agent(self, agent_manager):
        """Test getting a non-existent agent."""
        agent = await agent_manager.get_agent("nonexistent-id")
        assert agent is None

    @pytest.mark.asyncio
    async def test_update_agent(self, agent_manager, sample_agent):
        """Test updating an agent."""
        update_request = UpdateAgentRequest(
            name="Updated Name",
            description="Updated description",
            priority=AgentPriority.HIGH,
            tags=["updated", "test"]
        )

        updated = await agent_manager.update_agent(
            sample_agent.agent_id,
            update_request
        )

        assert updated is not None
        assert updated.name == "Updated Name"
        assert updated.description == "Updated description"
        assert updated.priority == AgentPriority.HIGH
        assert "updated" in updated.tags

    @pytest.mark.asyncio
    async def test_update_nonexistent_agent(self, agent_manager):
        """Test updating a non-existent agent."""
        update_request = UpdateAgentRequest(name="New Name")
        updated = await agent_manager.update_agent("nonexistent-id", update_request)

        assert updated is None

    @pytest.mark.asyncio
    async def test_delete_agent(self, agent_manager, sample_agent):
        """Test deleting an agent."""
        deleted = await agent_manager.delete_agent(sample_agent.agent_id)
        assert deleted is True

        # Verify agent is gone
        agent = await agent_manager.get_agent(sample_agent.agent_id)
        assert agent is None

    @pytest.mark.asyncio
    async def test_delete_nonexistent_agent(self, agent_manager):
        """Test deleting a non-existent agent."""
        deleted = await agent_manager.delete_agent("nonexistent-id")
        assert deleted is False


class TestAgentListing:
    """Test agent listing with filters."""

    @pytest.mark.asyncio
    async def test_list_all_agents(self, agent_manager, multiple_agents):
        """Test listing all agents."""
        filter_params = AgentListFilter()
        agents = await agent_manager.list_agents(filter_params)

        assert len(agents) >= len(multiple_agents)

    @pytest.mark.asyncio
    async def test_list_agents_by_user(self, agent_manager, multiple_agents, agent_different_user):
        """Test listing agents by user ID."""
        filter_params = AgentListFilter(user_id="test-user-123")
        agents = await agent_manager.list_agents(filter_params)

        assert len(agents) == len(multiple_agents)
        assert all(a.user_id == "test-user-123" for a in agents)

    @pytest.mark.asyncio
    async def test_list_agents_by_type(self, agent_manager, multiple_agents):
        """Test listing agents by type."""
        filter_params = AgentListFilter(
            user_id="test-user-123",
            agent_type=AgentType.EXECUTOR
        )
        agents = await agent_manager.list_agents(filter_params)

        assert all(a.agent_type == AgentType.EXECUTOR for a in agents)

    @pytest.mark.asyncio
    async def test_list_agents_by_status(self, agent_manager, multiple_agents):
        """Test listing agents by status."""
        filter_params = AgentListFilter(
            user_id="test-user-123",
            status=AgentStatus.IDLE
        )
        agents = await agent_manager.list_agents(filter_params)

        assert all(a.status == AgentStatus.IDLE for a in agents)

    @pytest.mark.asyncio
    async def test_list_agents_with_pagination(self, agent_manager, create_test_agents):
        """Test agent pagination."""
        # Create 20 agents
        await create_test_agents(agent_manager, 20, "test-user")

        # Get first page
        filter_params = AgentListFilter(user_id="test-user", limit=10, offset=0)
        page1 = await agent_manager.list_agents(filter_params)

        # Get second page
        filter_params = AgentListFilter(user_id="test-user", limit=10, offset=10)
        page2 = await agent_manager.list_agents(filter_params)

        assert len(page1) == 10
        assert len(page2) == 10

        # Ensure no overlap
        page1_ids = {a.agent_id for a in page1}
        page2_ids = {a.agent_id for a in page2}
        assert len(page1_ids.intersection(page2_ids)) == 0


class TestAgentExecution:
    """Test agent execution."""

    @pytest.mark.asyncio
    async def test_execute_agent(self, agent_manager, sample_agent):
        """Test executing an agent."""
        request = ExecuteAgentRequest(
            task="Test task execution",
            context={"key": "value"},
            parameters={"param": "value"}
        )

        result = await agent_manager.execute_agent(sample_agent.agent_id, request)

        assert result is not None
        assert result.execution_id is not None
        assert result.agent_id == sample_agent.agent_id
        assert result.task == request.task
        assert result.status == "success"
        assert result.iterations > 0
        assert result.tokens_used > 0

    @pytest.mark.asyncio
    async def test_execute_updates_agent_metrics(self, agent_manager, sample_agent):
        """Test execution updates agent metrics."""
        request = ExecuteAgentRequest(task="Test task")

        await agent_manager.execute_agent(sample_agent.agent_id, request)

        # Get updated agent
        updated_agent = await agent_manager.get_agent(sample_agent.agent_id)

        assert updated_agent.metrics.total_executions == 1
        assert updated_agent.metrics.successful_executions == 1
        assert updated_agent.metrics.total_tokens_used > 0
        assert updated_agent.metrics.last_execution_time is not None

    @pytest.mark.asyncio
    async def test_execute_nonexistent_agent(self, agent_manager):
        """Test executing a non-existent agent."""
        request = ExecuteAgentRequest(task="Test task")

        with pytest.raises(ValueError, match="not found"):
            await agent_manager.execute_agent("nonexistent-id", request)

    @pytest.mark.asyncio
    async def test_execute_running_agent(self, agent_manager, sample_agent):
        """Test cannot execute an already running agent."""
        # Manually set agent to RUNNING status
        sample_agent.status = AgentStatus.RUNNING
        await agent_manager._update_agent_data(sample_agent)

        request = ExecuteAgentRequest(task="Test task")

        with pytest.raises(ValueError, match="cannot execute"):
            await agent_manager.execute_agent(sample_agent.agent_id, request)


class TestAgentLifecycle:
    """Test agent lifecycle operations."""

    @pytest.mark.asyncio
    async def test_pause_running_agent(self, agent_manager, sample_agent):
        """Test pausing a running agent."""
        # Set agent to RUNNING
        sample_agent.status = AgentStatus.RUNNING
        await agent_manager._update_agent_data(sample_agent)

        paused = await agent_manager.pause_agent(sample_agent.agent_id)

        assert paused is not None
        assert paused.status == AgentStatus.PAUSED

    @pytest.mark.asyncio
    async def test_pause_idle_agent(self, agent_manager, sample_agent):
        """Test cannot pause an idle agent."""
        paused = await agent_manager.pause_agent(sample_agent.agent_id)
        assert paused is None

    @pytest.mark.asyncio
    async def test_resume_paused_agent(self, agent_manager, sample_agent):
        """Test resuming a paused agent."""
        # Set agent to PAUSED
        sample_agent.status = AgentStatus.PAUSED
        await agent_manager._update_agent_data(sample_agent)

        resumed = await agent_manager.resume_agent(sample_agent.agent_id)

        assert resumed is not None
        assert resumed.status == AgentStatus.IDLE

    @pytest.mark.asyncio
    async def test_terminate_agent(self, agent_manager, sample_agent):
        """Test terminating an agent."""
        terminated = await agent_manager.terminate_agent(sample_agent.agent_id)

        assert terminated is not None
        assert terminated.status == AgentStatus.TERMINATED
        assert terminated.completed_at is not None

    @pytest.mark.asyncio
    async def test_terminate_nonexistent_agent(self, agent_manager):
        """Test terminating a non-existent agent."""
        terminated = await agent_manager.terminate_agent("nonexistent-id")
        assert terminated is None


class TestStatistics:
    """Test statistics calculations."""

    @pytest.mark.asyncio
    async def test_get_statistics(self, agent_manager, multiple_agents):
        """Test getting statistics."""
        stats = await agent_manager.get_statistics(user_id="test-user-123")

        assert stats.total_agents == len(multiple_agents)
        assert sum(stats.by_type.values()) == len(multiple_agents)
        assert sum(stats.by_status.values()) == len(multiple_agents)

    @pytest.mark.asyncio
    async def test_statistics_by_type(self, agent_manager, multiple_agents):
        """Test statistics breakdown by type."""
        stats = await agent_manager.get_statistics(user_id="test-user-123")

        assert "planner" in stats.by_type
        assert "executor" in stats.by_type
        assert "memory" in stats.by_type
        assert "retrieval" in stats.by_type

    @pytest.mark.asyncio
    async def test_statistics_empty(self, agent_manager):
        """Test statistics with no agents."""
        stats = await agent_manager.get_statistics(user_id="nonexistent-user")

        assert stats.total_agents == 0
        assert stats.total_executions == 0
        assert stats.success_rate == 0.0
        assert stats.average_duration == 0.0


class TestIntegrationClients:
    """Test integration client interactions."""

    @pytest.mark.asyncio
    async def test_executor_client_initialized(self, agent_manager):
        """Test executor client is initialized."""
        assert agent_manager.executor_client is not None

    @pytest.mark.asyncio
    async def test_llm_config_client_initialized(self, agent_manager):
        """Test LLM config client is initialized."""
        assert agent_manager.llm_config_client is not None

    @pytest.mark.asyncio
    async def test_meta_planner_client_initialized(self, agent_manager):
        """Test meta planner client is initialized."""
        assert agent_manager.meta_planner_client is not None

    @pytest.mark.asyncio
    async def test_close_clients(self, agent_manager):
        """Test closing integration clients."""
        await agent_manager.close_clients()
        # No error should be raised
