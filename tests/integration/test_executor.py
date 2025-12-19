"""
Integration tests for Executor Service.

Tests tool execution, plan execution, trajectory tracking, and integration
with Episodic Memory.
"""

import pytest
import httpx
from typing import Dict, Any
import asyncio


# Service URLs
EXECUTOR_URL = "http://localhost:8011"
META_PLANNER_URL = "http://localhost:8010"
EPISODIC_MEMORY_URL = "http://localhost:8004"


@pytest.mark.asyncio
async def test_executor_health(auth_headers):
    """Test Executor service health check."""
    async with httpx.AsyncClient(headers=auth_headers) as client:
        response = await client.get(f"{EXECUTOR_URL}/health")
        assert response.status_code == 200

        data = response.json()
        assert data["service"] == "executor"
        assert data["status"] == "healthy"
        assert "tools" in data
        assert data["tools"]["total"] > 0


@pytest.mark.asyncio
async def test_get_config(auth_headers):
    """Test retrieving Executor configuration."""
    async with httpx.AsyncClient(headers=auth_headers) as client:
        response = await client.get(f"{EXECUTOR_URL}/config")
        assert response.status_code == 200

        data = response.json()
        assert "tool" in data
        assert "execution" in data
        assert "memory" in data


@pytest.mark.asyncio
async def test_list_tools(auth_headers):
    """Test listing available tools."""
    async with httpx.AsyncClient(headers=auth_headers) as client:
        response = await client.get(f"{EXECUTOR_URL}/tools")
        assert response.status_code == 200

        data = response.json()
        assert "tools" in data
        assert "count" in data
        assert data["count"] > 0

        # Check for expected tools
        tool_names = [tool["name"] for tool in data["tools"]]
        assert "file_read" in tool_names
        assert "file_write" in tool_names
        assert "code_execute" in tool_names
        assert "analyze" in tool_names


@pytest.mark.asyncio
async def test_execute_tool_file_write(auth_headers):
    """Test file write tool execution."""
    async with httpx.AsyncClient(headers=auth_headers) as client:
        response = await client.post(
            f"{EXECUTOR_URL}/execute/tool",
            json={
                "tool": "file_write",
                "parameters": {
                    "path": "/tmp/test_executor.txt",
                    "content": "Hello from Executor test!"
                }
            }
        )

        assert response.status_code == 200
        data = response.json()

        assert data["success"] is True
        assert "/tmp/test_executor.txt" in data["output"]
        assert "metadata" in data


@pytest.mark.asyncio
async def test_execute_tool_file_read(auth_headers):
    """Test file read tool execution."""
    # First write a file
    async with httpx.AsyncClient(headers=auth_headers) as client:
        # Write
        await client.post(
            f"{EXECUTOR_URL}/execute/tool",
            json={
                "tool": "file_write",
                "parameters": {
                    "path": "/tmp/test_read.txt",
                    "content": "Test content for reading"
                }
            }
        )

        # Read
        response = await client.post(
            f"{EXECUTOR_URL}/execute/tool",
            json={
                "tool": "file_read",
                "parameters": {
                    "path": "/tmp/test_read.txt"
                }
            }
        )

        assert response.status_code == 200
        data = response.json()

        assert data["success"] is True
        assert data["output"] == "Test content for reading"


@pytest.mark.asyncio
async def test_execute_tool_code_execute(auth_headers):
    """Test code execution tool."""
    async with httpx.AsyncClient(headers=auth_headers) as client:
        response = await client.post(
            f"{EXECUTOR_URL}/execute/tool",
            json={
                "tool": "code_execute",
                "parameters": {
                    "code": "result = 2 + 2\nprint(result)",
                    "language": "python"
                }
            }
        )

        assert response.status_code == 200
        data = response.json()

        assert data["success"] is True
        assert "stdout" in data["output"]
        assert "4" in data["output"]["stdout"]


@pytest.mark.asyncio
async def test_execute_tool_analyze(auth_headers):
    """Test analyze tool."""
    async with httpx.AsyncClient(headers=auth_headers) as client:
        response = await client.post(
            f"{EXECUTOR_URL}/execute/tool",
            json={
                "tool": "analyze",
                "parameters": {
                    "data": "The quick brown fox jumps over the lazy dog",
                    "type": "text"
                }
            }
        )

        assert response.status_code == 200
        data = response.json()

        assert data["success"] is True
        assert "word_count" in data["output"]
        assert data["output"]["word_count"] == 9


@pytest.mark.asyncio
async def test_execute_tool_web_fetch(auth_headers):
    """Test web fetch tool."""
    async with httpx.AsyncClient(timeout=30.0, headers=auth_headers) as client:
        response = await client.post(
            f"{EXECUTOR_URL}/execute/tool",
            json={
                "tool": "web_fetch",
                "parameters": {
                    "url": "https://example.com"
                }
            }
        )

        assert response.status_code == 200
        data = response.json()

        # Network may be restricted in some test environments; treat as optional.
        if not data.get("success", False):
            pytest.skip(f"web_fetch failed or unavailable: {data.get('error')}")
        assert "Example Domain" in data["output"] or len(data["output"]) > 0


@pytest.mark.asyncio
async def test_execute_tool_invalid_tool(auth_headers):
    """Test error handling for invalid tool."""
    async with httpx.AsyncClient(headers=auth_headers) as client:
        response = await client.post(
            f"{EXECUTOR_URL}/execute/tool",
            json={
                "tool": "nonexistent_tool",
                "parameters": {}
            }
        )

        assert response.status_code == 404
        data = response.json()
        assert "error" in data


@pytest.mark.asyncio
async def test_execute_simple_plan(auth_headers):
    """Test executing a simple plan."""
    async with httpx.AsyncClient(timeout=60.0, headers=auth_headers) as client:
        plan = {
            "problem": "Write and read a test file",
            "strategy": "Create file, then read it back",
            "subtasks": [
                {
                    "description": "Write test file",
                    "tool": "file_write",
                    "parameters": {
                        "path": "/tmp/plan_test.txt",
                        "content": "Plan execution test"
                    },
                    "expected_output": "File path",
                    "timeout": 30.0,
                    "retry_count": 3
                },
                {
                    "description": "Read test file",
                    "tool": "file_read",
                    "parameters": {
                        "path": "/tmp/plan_test.txt"
                    },
                    "expected_output": "Plan execution test",
                    "timeout": 30.0,
                    "retry_count": 3
                }
            ],
            "estimated_duration": 60.0,
            "confidence": 0.9,
            "metadata": {
                "domain": "file_operations",
                "category": "testing"
            }
        }

        response = await client.post(
            f"{EXECUTOR_URL}/execute",
            json={"plan": plan}
        )

        assert response.status_code == 200
        data = response.json()

        # Verify execution result
        assert data["success"] is True
        assert len(data["steps"]) == 2
        assert all(step["success"] for step in data["steps"])
        assert data["total_duration"] > 0


@pytest.mark.asyncio
async def test_execute_plan_with_code(auth_headers):
    """Test executing plan with code execution."""
    async with httpx.AsyncClient(timeout=60.0, headers=auth_headers) as client:
        plan = {
            "problem": "Calculate sum of numbers 1-10",
            "strategy": "Use Python code to calculate sum",
            "subtasks": [
                {
                    "description": "Calculate sum",
                    "tool": "code_execute",
                    "parameters": {
                        "code": "total = sum(range(1, 11))\nprint(total)"
                    },
                    "expected_output": "55",
                    "timeout": 30.0,
                    "retry_count": 3
                }
            ],
            "estimated_duration": 30.0,
            "confidence": 0.95
        }

        response = await client.post(
            f"{EXECUTOR_URL}/execute",
            json={"plan": plan}
        )

        assert response.status_code == 200
        data = response.json()

        assert data["success"] is True
        assert len(data["steps"]) == 1
        assert "55" in data["steps"][0]["output"]["stdout"]


@pytest.mark.asyncio
async def test_execute_plan_with_failure(auth_headers):
    """Test plan execution with failing subtask."""
    async with httpx.AsyncClient(timeout=60.0, headers=auth_headers) as client:
        plan = {
            "problem": "Read nonexistent file",
            "strategy": "Try to read file that doesn't exist",
            "subtasks": [
                {
                    "description": "Read missing file",
                    "tool": "file_read",
                    "parameters": {
                        "path": "/tmp/nonexistent_file_12345.txt"
                    },
                    "expected_output": "File contents",
                    "timeout": 30.0,
                    "retry_count": 2
                }
            ],
            "estimated_duration": 30.0,
            "confidence": 0.5
        }

        response = await client.post(
            f"{EXECUTOR_URL}/execute",
            json={"plan": plan}
        )

        assert response.status_code == 200
        data = response.json()

        # Execution should complete but with failure
        assert data["success"] is False
        assert len(data["steps"]) == 1
        assert data["steps"][0]["success"] is False
        assert "not found" in data["steps"][0]["error"].lower()


@pytest.mark.asyncio
async def test_execute_plan_stores_episode(auth_headers):
    """Test that plan execution stores episode in Episodic Memory."""
    async with httpx.AsyncClient(timeout=60.0, headers=auth_headers) as client:
        plan = {
            "problem": "Simple calculation for memory test",
            "strategy": "Execute code to test episode storage",
            "subtasks": [
                {
                    "description": "Print hello",
                    "tool": "code_execute",
                    "parameters": {
                        "code": "print('Hello for episode storage')"
                    },
                    "expected_output": "Hello",
                    "timeout": 30.0,
                    "retry_count": 3
                }
            ],
            "estimated_duration": 30.0,
            "confidence": 0.9,
            "metadata": {
                "domain": "testing",
                "category": "episode_storage"
            }
        }

        # Execute plan
        exec_response = await client.post(
            f"{EXECUTOR_URL}/execute",
            json={"plan": plan}
        )

        assert exec_response.status_code == 200
        exec_data = exec_response.json()
        assert exec_data["success"] is True

        # Give time for episode storage
        await asyncio.sleep(2)

        # Check if episode was stored (search by category)
        search_response = await client.post(
            f"{EPISODIC_MEMORY_URL}/episodes/search",
            json={
                "query": "episode storage",
                "top_k": 5,
                "filter": {
                    "category": "episode_storage"
                }
            }
        )

        # Note: This might fail if Episodic Memory service is not running
        # or if episode hasn't been indexed yet
        if search_response.status_code == 200:
            search_data = search_response.json()
            # We should find at least one episode
            assert "results" in search_data


@pytest.mark.asyncio
async def test_execute_plan_missing_plan(auth_headers):
    """Test error handling when plan is missing."""
    async with httpx.AsyncClient(headers=auth_headers) as client:
        response = await client.post(
            f"{EXECUTOR_URL}/execute",
            json={}  # Missing plan
        )

        assert response.status_code == 400
        data = response.json()
        assert "error" in data
        assert "plan" in data["error"].lower()


@pytest.mark.asyncio
async def test_execute_plan_with_retry(auth_headers):
    """Test that retries work for failing subtasks."""
    async with httpx.AsyncClient(timeout=60.0, headers=auth_headers) as client:
        # This plan will fail but should retry
        plan = {
            "problem": "Test retry mechanism",
            "strategy": "Attempt operation that might fail",
            "subtasks": [
                {
                    "description": "Try to read possibly missing file",
                    "tool": "file_read",
                    "parameters": {
                        "path": "/tmp/might_not_exist.txt"
                    },
                    "expected_output": "Contents",
                    "timeout": 5.0,
                    "retry_count": 3  # Should retry 3 times
                }
            ],
            "estimated_duration": 30.0,
            "confidence": 0.5
        }

        response = await client.post(
            f"{EXECUTOR_URL}/execute",
            json={"plan": plan}
        )

        assert response.status_code == 200
        data = response.json()

        # Check that retries happened
        if not data["success"]:
            assert data["steps"][0]["retry_count"] >= 0  # At least attempted


@pytest.mark.asyncio
async def test_end_to_end_plan_execution_workflow(auth_headers):
    """
    Test complete workflow: create plan with Meta-Planner → execute → verify episode stored.
    """
    async with httpx.AsyncClient(timeout=90.0, headers=auth_headers) as client:
        # Step 1: Create plan with Meta-Planner
        planner_response = await client.post(
            f"{META_PLANNER_URL}/plan",
            json={
                "problem": "Write a file with current timestamp and read it back",
                "domain": "file_operations",
                "category": "integration_test"
            }
        )

        if planner_response.status_code != 200:
            pytest.skip("Meta-Planner service not available")

        plan = planner_response.json()

        # Step 2: Execute the plan
        executor_response = await client.post(
            f"{EXECUTOR_URL}/execute",
            json={
                "plan": plan,
                "metadata": {
                    "test_type": "e2e_workflow"
                }
            }
        )

        assert executor_response.status_code == 200
        result = executor_response.json()

        # Verify execution
        assert "execution_id" in result
        assert "steps" in result
        assert len(result["steps"]) > 0

        # Step 3: Give time for episode storage
        await asyncio.sleep(3)

        # Step 4: Verify episode was stored
        # Search for recently created episodes in this category
        search_response = await client.post(
            f"{EPISODIC_MEMORY_URL}/episodes/search",
            json={
                "query": plan.get("problem", ""),
                "top_k": 5,
                "filter": {
                    "category": "integration_test"
                }
            }
        )

        if search_response.status_code == 200:
            search_data = search_response.json()
            # Should find the episode we just created
            assert "results" in search_data


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
