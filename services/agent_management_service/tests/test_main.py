"""
Tests for Agent Management Service FastAPI endpoints.

✓ FUNCTIONAL - Comprehensive API endpoint tests
"""
import pytest
from httpx import AsyncClient

from services.agent_management_service.models import AgentType, AgentPriority


class TestHealthEndpoint:
    """Test health check endpoint."""

    @pytest.mark.asyncio
    async def test_health_check(self, http_client):
        """Test health check returns healthy status."""
        response = await http_client.get("/health")

        assert response.status_code == 200
        data = response.json()

        assert data["status"] == "healthy"
        assert data["service"] == "agent-management-service"
        assert "version" in data
        assert "dependencies" in data
        assert data["dependencies"]["redis"] == "healthy"


class TestCreateAgentEndpoint:
    """Test create agent endpoint."""

    @pytest.mark.asyncio
    async def test_create_agent_success(self, http_client):
        """Test creating an agent successfully."""
        request_data = {
            "user_id": "test-user",
            "agent_type": "executor",
            "name": "Test Agent",
            "description": "A test agent",
            "priority": "normal"
        }

        response = await http_client.post("/api/v1/agents", json=request_data)

        assert response.status_code == 201
        data = response.json()

        assert data["user_id"] == "test-user"
        assert data["agent_type"] == "executor"
        assert data["name"] == "Test Agent"
        assert data["status"] == "idle"
        assert "agent_id" in data

    @pytest.mark.asyncio
    async def test_create_agent_invalid_data(self, http_client):
        """Test creating agent with invalid data."""
        request_data = {
            "user_id": "test-user",
            "agent_type": "invalid_type",
            "name": ""
        }

        response = await http_client.post("/api/v1/agents", json=request_data)

        assert response.status_code == 422  # Validation error


class TestListAgentsEndpoint:
    """Test list agents endpoint."""

    @pytest.mark.asyncio
    async def test_list_agents(self, http_client, sample_agent):
        """Test listing agents."""
        response = await http_client.get(
            "/api/v1/agents",
            params={"user_id": sample_agent.user_id}
        )

        assert response.status_code == 200
        data = response.json()

        assert isinstance(data, list)
        assert len(data) > 0

    @pytest.mark.asyncio
    async def test_list_agents_with_filters(self, http_client, sample_agent):
        """Test listing agents with filters."""
        response = await http_client.get(
            "/api/v1/agents",
            params={
                "user_id": sample_agent.user_id,
                "agent_type": "executor",
                "status": "idle",
                "limit": 10
            }
        )

        assert response.status_code == 200
        data = response.json()

        assert isinstance(data, list)


class TestGetAgentEndpoint:
    """Test get agent endpoint."""

    @pytest.mark.asyncio
    async def test_get_agent_success(self, http_client, sample_agent):
        """Test getting an agent by ID."""
        response = await http_client.get(f"/api/v1/agents/{sample_agent.agent_id}")

        assert response.status_code == 200
        data = response.json()

        assert data["agent_id"] == sample_agent.agent_id
        assert data["name"] == sample_agent.name

    @pytest.mark.asyncio
    async def test_get_nonexistent_agent(self, http_client):
        """Test getting a non-existent agent."""
        response = await http_client.get("/api/v1/agents/nonexistent-id")

        assert response.status_code == 404


class TestUpdateAgentEndpoint:
    """Test update agent endpoint."""

    @pytest.mark.asyncio
    async def test_update_agent_success(self, http_client, sample_agent):
        """Test updating an agent."""
        update_data = {
            "name": "Updated Name",
            "description": "Updated description",
            "priority": "high"
        }

        response = await http_client.put(
            f"/api/v1/agents/{sample_agent.agent_id}",
            json=update_data
        )

        assert response.status_code == 200
        data = response.json()

        assert data["name"] == "Updated Name"
        assert data["description"] == "Updated description"
        assert data["priority"] == "high"

    @pytest.mark.asyncio
    async def test_update_nonexistent_agent(self, http_client):
        """Test updating a non-existent agent."""
        update_data = {"name": "New Name"}

        response = await http_client.put(
            "/api/v1/agents/nonexistent-id",
            json=update_data
        )

        assert response.status_code == 404


class TestDeleteAgentEndpoint:
    """Test delete agent endpoint."""

    @pytest.mark.asyncio
    async def test_delete_agent_success(self, http_client, sample_agent):
        """Test deleting an agent."""
        response = await http_client.delete(f"/api/v1/agents/{sample_agent.agent_id}")

        assert response.status_code == 204

        # Verify agent is deleted
        get_response = await http_client.get(f"/api/v1/agents/{sample_agent.agent_id}")
        assert get_response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_nonexistent_agent(self, http_client):
        """Test deleting a non-existent agent."""
        response = await http_client.delete("/api/v1/agents/nonexistent-id")

        assert response.status_code == 404


class TestExecuteAgentEndpoint:
    """Test execute agent endpoint."""

    @pytest.mark.asyncio
    async def test_execute_agent_success(self, http_client, sample_agent):
        """Test executing an agent."""
        execute_data = {
            "task": "Test task for execution",
            "context": {"key": "value"},
            "parameters": {"param": "value"}
        }

        response = await http_client.post(
            f"/api/v1/agents/{sample_agent.agent_id}/execute",
            json=execute_data
        )

        assert response.status_code == 200
        data = response.json()

        assert data["agent_id"] == sample_agent.agent_id
        assert data["task"] == execute_data["task"]
        assert data["status"] == "success"
        assert "execution_id" in data
        assert data["iterations"] > 0

    @pytest.mark.asyncio
    async def test_execute_agent_invalid_state(self, http_client, agent_manager, sample_agent):
        """Test executing agent in invalid state."""
        # Set agent to RUNNING
        sample_agent.status = "running"
        await agent_manager._update_agent_data(sample_agent)

        execute_data = {"task": "Test task"}

        response = await http_client.post(
            f"/api/v1/agents/{sample_agent.agent_id}/execute",
            json=execute_data
        )

        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_execute_nonexistent_agent(self, http_client):
        """Test executing a non-existent agent."""
        execute_data = {"task": "Test task"}

        response = await http_client.post(
            "/api/v1/agents/nonexistent-id/execute",
            json=execute_data
        )

        assert response.status_code == 400


class TestAgentLifecycleEndpoints:
    """Test agent lifecycle endpoints."""

    @pytest.mark.asyncio
    async def test_pause_agent(self, http_client, agent_manager, sample_agent):
        """Test pausing an agent."""
        # Set agent to RUNNING
        from services.agent_management_service.models import AgentStatus
        sample_agent.status = AgentStatus.RUNNING
        await agent_manager._update_agent_data(sample_agent)

        response = await http_client.post(
            f"/api/v1/agents/{sample_agent.agent_id}/pause"
        )

        assert response.status_code == 200
        data = response.json()

        assert data["status"] == "paused"

    @pytest.mark.asyncio
    async def test_resume_agent(self, http_client, agent_manager, sample_agent):
        """Test resuming an agent."""
        # Set agent to PAUSED
        from services.agent_management_service.models import AgentStatus
        sample_agent.status = AgentStatus.PAUSED
        await agent_manager._update_agent_data(sample_agent)

        response = await http_client.post(
            f"/api/v1/agents/{sample_agent.agent_id}/resume"
        )

        assert response.status_code == 200
        data = response.json()

        assert data["status"] == "idle"

    @pytest.mark.asyncio
    async def test_terminate_agent(self, http_client, sample_agent):
        """Test terminating an agent."""
        response = await http_client.post(
            f"/api/v1/agents/{sample_agent.agent_id}/terminate"
        )

        assert response.status_code == 200
        data = response.json()

        assert data["status"] == "terminated"
        assert "completed_at" in data


class TestStatisticsEndpoint:
    """Test statistics endpoint."""

    @pytest.mark.asyncio
    async def test_get_statistics(self, http_client, multiple_agents):
        """Test getting agent statistics."""
        response = await http_client.get(
            "/api/v1/agents/stats",
            params={"user_id": "test-user-123"}
        )

        assert response.status_code == 200
        data = response.json()

        assert "total_agents" in data
        assert "by_type" in data
        assert "by_status" in data
        assert "total_executions" in data
        assert "success_rate" in data
        assert "average_duration" in data

        assert data["total_agents"] > 0

    @pytest.mark.asyncio
    async def test_get_global_statistics(self, http_client, multiple_agents):
        """Test getting global statistics (no user filter)."""
        response = await http_client.get("/api/v1/agents/stats")

        assert response.status_code == 200
        data = response.json()

        assert "total_agents" in data


class TestMetricsEndpoint:
    """Test Prometheus metrics endpoint."""

    @pytest.mark.asyncio
    async def test_metrics_endpoint(self, http_client):
        """Test metrics endpoint returns Prometheus format."""
        response = await http_client.get("/metrics")

        assert response.status_code == 200
        # Prometheus metrics should be plain text
        assert "text/plain" in response.headers.get("content-type", "")
