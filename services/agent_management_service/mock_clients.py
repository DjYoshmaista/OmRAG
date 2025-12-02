"""
Mock integration clients for Agent Management Service.

⚠ MOCK IMPLEMENTATIONS - Week 1-7
✓ Week 8+: Replace with real HTTP clients using httpx

This module provides mock clients for:
- Executor Service (Port 8010)
- LLM Config Service (Port 8014)
- Meta Planner Service (Port 8009)
"""
import asyncio
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime
import structlog

logger = structlog.get_logger(__name__)


class MockExecutorClient:
    """
    Mock client for Executor Service (Port 8010).

    ⚠ MOCK IMPLEMENTATION
    Week 8+: Replace with real HTTP client

    Real Implementation:
    ```python
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{EXECUTOR_SERVICE_URL}/api/v1/execute",
            json={"task": task, "tools": tools, "context": context}
        )
        return response.json()
    ```
    """

    def __init__(self, base_url: str):
        self.base_url = base_url
        logger.warning(
            "⚠ MOCK: MockExecutorClient initialized",
            base_url=base_url,
            week_8_note="Replace with real HTTP client using httpx"
        )

    async def execute_task(
        self,
        task: str,
        tools: Optional[List[str]] = None,
        context: Optional[Dict[str, Any]] = None,
        timeout: int = 300
    ) -> Dict[str, Any]:
        """
        Execute a task with specified tools.

        ⚠ MOCK: Returns simulated execution result
        Week 8+: POST to /api/v1/execute
        """
        logger.info(
            "⚠ MOCK: Executing task",
            task=task[:100],
            tools=tools,
            timeout=timeout
        )

        # Simulate execution delay
        await asyncio.sleep(0.1)

        # Simulate successful execution
        return {
            "execution_id": str(uuid.uuid4()),
            "status": "success",
            "output": f"Mock execution completed: {task[:50]}...",
            "tools_used": tools or ["mock_tool"],
            "steps": [
                {
                    "step": 1,
                    "action": "analyze_task",
                    "result": "Task analyzed successfully"
                },
                {
                    "step": 2,
                    "action": "execute",
                    "result": "Execution completed"
                }
            ],
            "iterations": 2,
            "tokens_used": 150,
            "duration_seconds": 0.1,
            "completed_at": datetime.utcnow().isoformat()
        }

    async def get_execution_status(self, execution_id: str) -> Dict[str, Any]:
        """
        Get status of a running execution.

        ⚠ MOCK: Returns simulated status
        Week 8+: GET to /api/v1/executions/{execution_id}
        """
        logger.info(
            "⚠ MOCK: Getting execution status",
            execution_id=execution_id
        )

        return {
            "execution_id": execution_id,
            "status": "completed",
            "progress": 100,
            "current_step": 2,
            "total_steps": 2
        }

    async def cancel_execution(self, execution_id: str) -> Dict[str, Any]:
        """
        Cancel a running execution.

        ⚠ MOCK: Returns simulated cancellation
        Week 8+: POST to /api/v1/executions/{execution_id}/cancel
        """
        logger.info(
            "⚠ MOCK: Canceling execution",
            execution_id=execution_id
        )

        return {
            "execution_id": execution_id,
            "status": "cancelled",
            "message": "Execution cancelled successfully"
        }

    async def close(self):
        """Close the client."""
        logger.info("⚠ MOCK: MockExecutorClient closed")


class MockLLMConfigClient:
    """
    Mock client for LLM Config Service (Port 8014).

    ⚠ MOCK IMPLEMENTATION
    Week 8+: Replace with real HTTP client

    Real Implementation:
    ```python
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{LLM_CONFIG_SERVICE_URL}/api/v1/configs/{config_id}"
        )
        return response.json()
    ```
    """

    def __init__(self, base_url: str):
        self.base_url = base_url
        logger.warning(
            "⚠ MOCK: MockLLMConfigClient initialized",
            base_url=base_url,
            week_8_note="Replace with real HTTP client using httpx"
        )

    async def get_config(self, config_id: str) -> Dict[str, Any]:
        """
        Get LLM configuration by ID.

        ⚠ MOCK: Returns simulated config
        Week 8+: GET to /api/v1/configs/{config_id}
        """
        logger.info(
            "⚠ MOCK: Getting LLM config",
            config_id=config_id
        )

        await asyncio.sleep(0.05)

        return {
            "config_id": config_id,
            "name": "default-gpt4",
            "model_type": "openai",
            "model_name": "gpt-4",
            "parameters": {
                "temperature": 0.7,
                "max_tokens": 2000,
                "top_p": 0.9,
                "frequency_penalty": 0.0,
                "presence_penalty": 0.0
            },
            "is_active": True,
            "created_at": datetime.utcnow().isoformat()
        }

    async def get_config_by_type(self, agent_type: str) -> Dict[str, Any]:
        """
        Get recommended LLM config for an agent type.

        ⚠ MOCK: Returns simulated config
        Week 8+: GET to /api/v1/configs/by-type/{agent_type}
        """
        logger.info(
            "⚠ MOCK: Getting LLM config by type",
            agent_type=agent_type
        )

        await asyncio.sleep(0.05)

        # Different configs for different agent types
        configs = {
            "planner": {
                "config_id": "planner-default",
                "model_name": "gpt-4",
                "temperature": 0.3,
                "max_tokens": 3000
            },
            "executor": {
                "config_id": "executor-default",
                "model_name": "gpt-3.5-turbo",
                "temperature": 0.2,
                "max_tokens": 1500
            },
            "memory": {
                "config_id": "memory-default",
                "model_name": "gpt-4",
                "temperature": 0.5,
                "max_tokens": 2000
            },
            "retrieval": {
                "config_id": "retrieval-default",
                "model_name": "gpt-3.5-turbo",
                "temperature": 0.1,
                "max_tokens": 1000
            }
        }

        config = configs.get(agent_type, configs["executor"])
        config["is_active"] = True
        config["created_at"] = datetime.utcnow().isoformat()

        return config

    async def validate_config(self, config_id: str) -> Dict[str, Any]:
        """
        Validate an LLM configuration.

        ⚠ MOCK: Returns simulated validation
        Week 8+: POST to /api/v1/configs/{config_id}/validate
        """
        logger.info(
            "⚠ MOCK: Validating LLM config",
            config_id=config_id
        )

        return {
            "config_id": config_id,
            "valid": True,
            "message": "Configuration is valid"
        }

    async def close(self):
        """Close the client."""
        logger.info("⚠ MOCK: MockLLMConfigClient closed")


class MockMetaPlannerClient:
    """
    Mock client for Meta Planner Service (Port 8009).

    ⚠ MOCK IMPLEMENTATION
    Week 8+: Replace with real HTTP client

    Real Implementation:
    ```python
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{META_PLANNER_SERVICE_URL}/api/v1/plan",
            json={"task": task, "context": context}
        )
        return response.json()
    ```
    """

    def __init__(self, base_url: str):
        self.base_url = base_url
        logger.warning(
            "⚠ MOCK: MockMetaPlannerClient initialized",
            base_url=base_url,
            week_8_note="Replace with real HTTP client using httpx"
        )

    async def create_plan(
        self,
        task: str,
        context: Optional[Dict[str, Any]] = None,
        agent_capabilities: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Create an execution plan for a task.

        ⚠ MOCK: Returns simulated plan
        Week 8+: POST to /api/v1/plan
        """
        logger.info(
            "⚠ MOCK: Creating plan",
            task=task[:100],
            capabilities=agent_capabilities
        )

        await asyncio.sleep(0.15)

        # Simulate plan generation
        return {
            "plan_id": str(uuid.uuid4()),
            "task": task,
            "steps": [
                {
                    "step": 1,
                    "action": "analyze_requirements",
                    "description": "Analyze task requirements and constraints",
                    "estimated_duration": 30,
                    "tools": ["analysis_tool"]
                },
                {
                    "step": 2,
                    "action": "execute_task",
                    "description": "Execute the main task logic",
                    "estimated_duration": 120,
                    "tools": ["execution_tool", "data_tool"]
                },
                {
                    "step": 3,
                    "action": "verify_results",
                    "description": "Verify task completion and results",
                    "estimated_duration": 30,
                    "tools": ["verification_tool"]
                }
            ],
            "total_estimated_duration": 180,
            "confidence": 0.85,
            "created_at": datetime.utcnow().isoformat()
        }

    async def refine_plan(
        self,
        plan_id: str,
        feedback: str,
        execution_results: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Refine an existing plan based on feedback.

        ⚠ MOCK: Returns simulated refined plan
        Week 8+: POST to /api/v1/plans/{plan_id}/refine
        """
        logger.info(
            "⚠ MOCK: Refining plan",
            plan_id=plan_id,
            feedback=feedback[:100]
        )

        await asyncio.sleep(0.1)

        return {
            "plan_id": plan_id,
            "refined": True,
            "changes": [
                "Adjusted step 2 duration based on feedback",
                "Added error handling step"
            ],
            "updated_at": datetime.utcnow().isoformat()
        }

    async def get_plan_status(self, plan_id: str) -> Dict[str, Any]:
        """
        Get status of a plan.

        ⚠ MOCK: Returns simulated status
        Week 8+: GET to /api/v1/plans/{plan_id}
        """
        logger.info(
            "⚠ MOCK: Getting plan status",
            plan_id=plan_id
        )

        return {
            "plan_id": plan_id,
            "status": "active",
            "steps_completed": 0,
            "total_steps": 3,
            "progress": 0.0
        }

    async def close(self):
        """Close the client."""
        logger.info("⚠ MOCK: MockMetaPlannerClient closed")


# Factory function for creating clients
def create_executor_client(base_url: str) -> MockExecutorClient:
    """
    Create an Executor Service client.

    ⚠ MOCK: Returns mock client
    Week 8+: Return real HTTP client
    """
    return MockExecutorClient(base_url)


def create_llm_config_client(base_url: str) -> MockLLMConfigClient:
    """
    Create an LLM Config Service client.

    ⚠ MOCK: Returns mock client
    Week 8+: Return real HTTP client
    """
    return MockLLMConfigClient(base_url)


def create_meta_planner_client(base_url: str) -> MockMetaPlannerClient:
    """
    Create a Meta Planner Service client.

    ⚠ MOCK: Returns mock client
    Week 8+: Return real HTTP client
    """
    return MockMetaPlannerClient(base_url)
