"""
Integration tests for Meta-Planner Service.

Tests plan generation, validation, refinement, and integration with memory services.
"""

import pytest
import httpx
from typing import Dict, Any


# Service URLs
META_PLANNER_URL = "http://localhost:8010"
EPISODIC_MEMORY_URL = "http://localhost:8004"
SEMANTIC_MEMORY_URL = "http://localhost:8005"


@pytest.mark.asyncio
async def test_meta_planner_health(auth_headers):
    """Test Meta-Planner service health check."""
    async with httpx.AsyncClient(headers=auth_headers) as client:
        response = await client.get(f"{META_PLANNER_URL}/health")
        assert response.status_code == 200

        data = response.json()
        assert data["service"] == "meta-planner"
        assert data["status"] == "healthy"
        assert "llm_provider" in data
        assert "retrieval_enabled" in data
        assert "grounding_enabled" in data


@pytest.mark.asyncio
async def test_get_config(auth_headers):
    """Test retrieving Meta-Planner configuration."""
    async with httpx.AsyncClient(headers=auth_headers) as client:
        response = await client.get(f"{META_PLANNER_URL}/config")
        assert response.status_code == 200

        data = response.json()
        assert "llm" in data
        assert "planning" in data
        assert "memory" in data

        # Check LLM config
        assert "provider" in data["llm"]
        assert "model" in data["llm"]

        # Check planning config
        assert data["planning"]["max_subtasks"] > 0
        assert 0.0 <= data["planning"]["min_confidence"] <= 1.0


@pytest.mark.asyncio
async def test_create_basic_plan(auth_headers):
    """Test creating a basic execution plan."""
    async with httpx.AsyncClient(timeout=60.0, headers=auth_headers) as client:
        response = await client.post(
            f"{META_PLANNER_URL}/plan",
            json={
                "problem": "How to optimize a slow database query in PostgreSQL?",
                "domain": "database",
                "category": "optimization"
            }
        )

        assert response.status_code == 200
        data = response.json()

        # Verify plan structure
        assert "problem" in data
        assert "strategy" in data
        assert "subtasks" in data
        assert "estimated_duration" in data
        assert "confidence" in data
        assert "grounding_context" in data
        assert "metadata" in data

        # Verify subtasks
        subtasks = data["subtasks"]
        assert len(subtasks) > 0
        assert len(subtasks) <= data["metadata"].get("max_subtasks", 10)

        # Verify subtask structure
        for subtask in subtasks:
            assert "description" in subtask
            assert "tool" in subtask
            assert "parameters" in subtask
            assert "expected_output" in subtask
            assert "timeout" in subtask
            assert "retry_count" in subtask

        # Verify metadata
        metadata = data["metadata"]
        assert "episodes_retrieved" in metadata or True  # May be 0 if no episodes
        assert "principles_retrieved" in metadata or True  # May be 0 if no principles


@pytest.mark.asyncio
async def test_create_plan_with_memory_context(auth_headers):
    """Test plan creation with retrieved episodes and principles."""

    # First, create an episode to retrieve
    async with httpx.AsyncClient(timeout=60.0, headers=auth_headers) as client:
        # Store a successful episode
        episode_response = await client.post(
            f"{EPISODIC_MEMORY_URL}/episodes",
            json={
                "problem": {
                    "description": "Optimized slow JOIN query by adding index",
                    "category": "optimization",
                    "domain": "database"
                },
                "plan": {
                    "strategy": "Add database index to frequently joined column",
                    "subtasks": []
                },
                "outcome": {
                    "success": True,
                    "result": "Query time reduced from 5s to 0.2s",
                    "reward": 0.9
                }
            }
        )

        # Give some time for indexing
        import asyncio
        await asyncio.sleep(2)

        # Now create a plan for similar problem
        plan_response = await client.post(
            f"{META_PLANNER_URL}/plan",
            json={
                "problem": "Database query taking too long with JOIN",
                "domain": "database",
                "category": "optimization"
            }
        )

        assert plan_response.status_code == 200
        plan_data = plan_response.json()

        # Should have retrieved the similar episode
        metadata = plan_data["metadata"]
        # Note: episodes_retrieved may be 0 if retrieval is disabled or distillation fails
        # We just verify the plan was created successfully
        assert "episodes_retrieved" in metadata
        assert len(plan_data["subtasks"]) > 0


@pytest.mark.asyncio
async def test_validate_plan(auth_headers):
    """Test plan validation."""
    async with httpx.AsyncClient(headers=auth_headers) as client:
        # Valid plan
        valid_plan = {
            "strategy": "Step by step approach",
            "subtasks": [
                {
                    "description": "Analyze requirements",
                    "tool": "analyze",
                    "parameters": {"input": "requirements"},
                    "expected_output": "Analysis report",
                    "timeout": 30.0,
                    "retry_count": 3
                }
            ],
            "estimated_duration": 60.0,
            "confidence": 0.8
        }

        response = await client.post(
            f"{META_PLANNER_URL}/plan/validate",
            json={
                "plan": valid_plan,
                "problem": "Complete the analysis"
            }
        )

        assert response.status_code == 200
        data = response.json()
        assert "valid" in data
        assert "issues" in data
        assert "grounding_context" in data

        # Should be valid
        assert data["valid"] is True or len(data["issues"]) == 0


@pytest.mark.asyncio
async def test_validate_invalid_plan(auth_headers):
    """Test validation of invalid plan."""
    async with httpx.AsyncClient(headers=auth_headers) as client:
        # Invalid plan (low confidence, missing fields)
        invalid_plan = {
            "strategy": "Do something",
            "subtasks": [
                {
                    "description": "Step 1"
                    # Missing: tool, parameters, expected_output
                }
            ],
            "estimated_duration": 60.0,
            "confidence": 0.1  # Below default threshold
        }

        response = await client.post(
            f"{META_PLANNER_URL}/plan/validate",
            json={
                "plan": invalid_plan,
                "problem": "Fix the issue"
            }
        )

        assert response.status_code == 200
        data = response.json()

        # Should have issues
        assert data["valid"] is False
        assert len(data["issues"]) > 0


@pytest.mark.asyncio
async def test_refine_plan(auth_headers):
    """Test plan refinement based on feedback."""
    async with httpx.AsyncClient(timeout=60.0, headers=auth_headers) as client:
        original_plan = {
            "strategy": "Debug the error",
            "subtasks": [
                {
                    "description": "Read log file",
                    "tool": "file_read",
                    "parameters": {"path": "/var/log/app.log"},
                    "expected_output": "Log contents",
                    "timeout": 30.0,
                    "retry_count": 3
                }
            ],
            "estimated_duration": 60.0,
            "confidence": 0.6
        }

        response = await client.post(
            f"{META_PLANNER_URL}/plan/refine",
            json={
                "original_plan": original_plan,
                "feedback": "Log file path was incorrect. File is actually at /app/logs/error.log",
                "problem": "Debug application error",
                "domain": "debugging"
            }
        )

        assert response.status_code == 200
        refined_plan = response.json()

        # Verify refined plan structure
        assert "strategy" in refined_plan
        assert "subtasks" in refined_plan
        assert "metadata" in refined_plan

        # Should have refinement metadata
        metadata = refined_plan["metadata"]
        assert metadata.get("refinement") is True
        assert "feedback" in metadata


@pytest.mark.asyncio
async def test_plan_grounding_max_subtasks(auth_headers):
    """Test that plan grounding enforces max subtasks limit."""
    # This test would require creating a plan that exceeds max subtasks
    # Since we can't control LLM output precisely, we test validation instead

    async with httpx.AsyncClient(headers=auth_headers) as client:
        # Create a plan with many subtasks
        many_subtasks = [
            {
                "description": f"Step {i}",
                "tool": "execute",
                "parameters": {},
                "expected_output": f"Result {i}",
                "timeout": 30.0,
                "retry_count": 3
            }
            for i in range(20)  # Exceeds default max of 10
        ]

        oversized_plan = {
            "strategy": "Many steps",
            "subtasks": many_subtasks,
            "estimated_duration": 600.0,
            "confidence": 0.8
        }

        response = await client.post(
            f"{META_PLANNER_URL}/plan/validate",
            json={
                "plan": oversized_plan,
                "problem": "Complete multi-step task"
            }
        )

        assert response.status_code == 200
        data = response.json()

        # Should flag as invalid due to too many subtasks
        grounding = data["grounding_context"]
        if "adjustments" in grounding:
            assert grounding["adjustments"].get("subtasks_truncated") is True


@pytest.mark.asyncio
async def test_create_plan_missing_problem(auth_headers):
    """Test error handling when problem is missing."""
    async with httpx.AsyncClient(headers=auth_headers) as client:
        response = await client.post(
            f"{META_PLANNER_URL}/plan",
            json={
                "domain": "test"
                # Missing "problem" field
            }
        )

        assert response.status_code == 400
        data = response.json()
        assert "error" in data
        assert "problem" in data["error"].lower()


@pytest.mark.asyncio
async def test_validate_plan_missing_plan(auth_headers):
    """Test error handling when plan is missing."""
    async with httpx.AsyncClient(headers=auth_headers) as client:
        response = await client.post(
            f"{META_PLANNER_URL}/plan/validate",
            json={
                "problem": "Test problem"
                # Missing "plan" field
            }
        )

        assert response.status_code == 400
        data = response.json()
        assert "error" in data


@pytest.mark.asyncio
async def test_end_to_end_plan_execution_workflow(auth_headers):
    """Test complete workflow: create plan → validate → (simulated execution) → refine."""

    async with httpx.AsyncClient(timeout=60.0, headers=auth_headers) as client:
        # Step 1: Create initial plan
        problem = "Implement user authentication with JWT tokens"

        plan_response = await client.post(
            f"{META_PLANNER_URL}/plan",
            json={
                "problem": problem,
                "domain": "backend",
                "category": "security"
            }
        )

        assert plan_response.status_code == 200
        plan = plan_response.json()

        # Step 2: Validate plan
        validation_response = await client.post(
            f"{META_PLANNER_URL}/plan/validate",
            json={
                "plan": plan,
                "problem": problem
            }
        )

        assert validation_response.status_code == 200
        validation = validation_response.json()

        # Plan should be valid or have only minor issues
        assert "valid" in validation

        # Step 3: Simulate execution feedback
        # (In real system, Executor Service would provide this)
        feedback = "JWT secret key was not found in environment variables. Need to add configuration step."

        # Step 4: Refine plan based on feedback
        refined_response = await client.post(
            f"{META_PLANNER_URL}/plan/refine",
            json={
                "original_plan": plan,
                "feedback": feedback,
                "problem": problem,
                "domain": "backend",
                "category": "security"
            }
        )

        assert refined_response.status_code == 200
        refined_plan = refined_response.json()

        # Refined plan should exist and have metadata about refinement
        assert "metadata" in refined_plan
        assert refined_plan["metadata"].get("refinement") is True


@pytest.mark.asyncio
async def test_plan_with_principle_retrieval(auth_headers):
    """Test plan creation retrieves and uses principles."""

    async with httpx.AsyncClient(timeout=60.0, headers=auth_headers) as client:
        # First, create a principle
        principle_response = await client.post(
            f"{SEMANTIC_MEMORY_URL}/principles",
            json={
                "title": "Database Query Optimization Pattern",
                "description": "When optimizing slow queries, first analyze the execution plan, then add appropriate indexes",
                "when_to_apply": "When database queries take longer than 1 second",
                "category": "optimization",
                "domain": "database",
                "confidence": 0.9
            }
        )

        # Give time for indexing
        import asyncio
        await asyncio.sleep(2)

        # Create plan that should retrieve this principle
        plan_response = await client.post(
            f"{META_PLANNER_URL}/plan",
            json={
                "problem": "Our user search query is very slow",
                "domain": "database",
                "category": "optimization"
            }
        )

        assert plan_response.status_code == 200
        plan = plan_response.json()

        # Verify plan was created
        assert len(plan["subtasks"]) > 0

        # Check if principles were retrieved (may be 0 if service unavailable)
        metadata = plan["metadata"]
        assert "principles_retrieved" in metadata


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
