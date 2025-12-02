"""
Agent Management Service - Main FastAPI application.

✓ FUNCTIONAL - Complete HTTP API for agent lifecycle management

Port: 8017
Tier: Orchestration
Dependencies: Redis (DB 9), Executor (8010), LLM Config (8014), Meta Planner (8009)
"""
from contextlib import asynccontextmanager
from typing import List, Optional
import redis.asyncio as redis
import structlog
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse
from prometheus_client import make_asgi_app

from conf import confClass
from agent_manager import AgentManager
from models import (
    Agent,
    AgentListFilter,
    AgentPriority,
    AgentStatus,
    AgentStatistics,
    AgentType,
    CreateAgentRequest,
    ExecuteAgentRequest,
    ExecutionResult,
    UpdateAgentRequest,
)
import metrics

# Configure logging
structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger(__name__)

# Global manager instance
manager: Optional[AgentManager] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup/shutdown."""
    global manager

    # Startup
    logger.info(
        "agent_management_service_starting",
        version=confClass.SERVICE_VERSION,
        port=confClass.PORT
    )

    # Validate configuration
    try:
        confClass.validate()
        logger.info("configuration_validated")
    except Exception as e:
        logger.error("configuration_validation_failed", error=str(e))
        raise

    # Initialize metrics
    metrics.init_metrics()

    # Connect to Redis
    try:
        redis_client = redis.Redis(
            host=confClass.REDIS_HOST,
            port=confClass.REDIS_PORT,
            db=confClass.REDIS_DB,
            password=confClass.REDIS_PASSWORD if confClass.REDIS_PASSWORD else None,
            decode_responses=False,
            max_connections=confClass.REDIS_MAX_CONNECTIONS,
            socket_timeout=confClass.REDIS_SOCKET_TIMEOUT
        )

        # Test connection
        await redis_client.ping()
        logger.info(
            "redis_connected",
            host=confClass.REDIS_HOST,
            port=confClass.REDIS_PORT,
            db=confClass.REDIS_DB
        )
    except Exception as e:
        logger.error("redis_connection_failed", error=str(e))
        raise

    # Initialize manager
    manager = AgentManager(redis_client)
    await manager.initialize_clients()

    logger.info("agent_management_service_started")

    yield

    # Shutdown
    logger.info("agent_management_service_shutting_down")

    if manager:
        await manager.close_clients()

    await redis_client.close()
    logger.info("agent_management_service_stopped")


# Create FastAPI app
app = FastAPI(
    title="Agent Management Service",
    description="Manages agent lifecycle and execution",
    version=confClass.SERVICE_VERSION,
    lifespan=lifespan
)

# Mount Prometheus metrics
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)


# Health Check

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Check Redis
        await manager.redis.ping()
        redis_status = "healthy"
    except Exception as e:
        logger.error("redis_health_check_failed", error=str(e))
        redis_status = "unhealthy"

    status = "healthy" if redis_status == "healthy" else "degraded"

    return {
        "status": status,
        "service": confClass.SERVICE_NAME,
        "version": confClass.SERVICE_VERSION,
        "dependencies": {
            "redis": redis_status
        }
    }


# Agent Management Endpoints

@app.post("/api/v1/agents", response_model=Agent, status_code=201)
async def create_agent(request: CreateAgentRequest):
    """
    Create a new agent.

    Creates and initializes an agent instance with the specified configuration.
    The agent will be in IDLE status and ready for execution.

    Args:
        request: Agent creation request

    Returns:
        Created agent

    Raises:
        400: Invalid request or user exceeds agent limit
    """
    try:
        start_time = __import__('time').time()

        agent = await manager.create_agent(request)

        duration = __import__('time').time() - start_time
        metrics.api_requests_total.labels(
            method="POST",
            endpoint="/api/v1/agents",
            status="201"
        ).inc()
        metrics.api_request_duration.labels(
            method="POST",
            endpoint="/api/v1/agents"
        ).observe(duration)

        return agent

    except ValueError as e:
        metrics.api_requests_total.labels(
            method="POST",
            endpoint="/api/v1/agents",
            status="400"
        ).inc()
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("create_agent_failed", error=str(e))
        metrics.api_requests_total.labels(
            method="POST",
            endpoint="/api/v1/agents",
            status="500"
        ).inc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/v1/agents", response_model=List[Agent])
async def list_agents(
    user_id: Optional[str] = Query(None, description="Filter by user ID"),
    agent_type: Optional[AgentType] = Query(None, description="Filter by agent type"),
    status: Optional[AgentStatus] = Query(None, description="Filter by status"),
    priority: Optional[AgentPriority] = Query(None, description="Filter by priority"),
    limit: int = Query(50, ge=1, le=500, description="Maximum results"),
    offset: int = Query(0, ge=0, description="Result offset")
):
    """
    List agents with optional filters.

    Args:
        user_id: Filter by user ID
        agent_type: Filter by agent type
        status: Filter by status
        priority: Filter by priority
        limit: Maximum results (1-500)
        offset: Result offset

    Returns:
        List of agents
    """
    try:
        start_time = __import__('time').time()

        filter_params = AgentListFilter(
            user_id=user_id,
            agent_type=agent_type,
            status=status,
            priority=priority,
            limit=limit,
            offset=offset
        )

        agents = await manager.list_agents(filter_params)

        duration = __import__('time').time() - start_time
        metrics.api_requests_total.labels(
            method="GET",
            endpoint="/api/v1/agents",
            status="200"
        ).inc()
        metrics.api_request_duration.labels(
            method="GET",
            endpoint="/api/v1/agents"
        ).observe(duration)

        return agents

    except Exception as e:
        logger.error("list_agents_failed", error=str(e))
        metrics.api_requests_total.labels(
            method="GET",
            endpoint="/api/v1/agents",
            status="500"
        ).inc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/v1/agents/{agent_id}", response_model=Agent)
async def get_agent(agent_id: str):
    """
    Get an agent by ID.

    Args:
        agent_id: Agent ID

    Returns:
        Agent details

    Raises:
        404: Agent not found
    """
    try:
        start_time = __import__('time').time()

        agent = await manager.get_agent(agent_id)

        if not agent:
            metrics.api_requests_total.labels(
                method="GET",
                endpoint="/api/v1/agents/{agent_id}",
                status="404"
            ).inc()
            raise HTTPException(status_code=404, detail="Agent not found")

        duration = __import__('time').time() - start_time
        metrics.api_requests_total.labels(
            method="GET",
            endpoint="/api/v1/agents/{agent_id}",
            status="200"
        ).inc()
        metrics.api_request_duration.labels(
            method="GET",
            endpoint="/api/v1/agents/{agent_id}"
        ).observe(duration)

        return agent

    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_agent_failed", error=str(e))
        metrics.api_requests_total.labels(
            method="GET",
            endpoint="/api/v1/agents/{agent_id}",
            status="500"
        ).inc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.put("/api/v1/agents/{agent_id}", response_model=Agent)
async def update_agent(agent_id: str, request: UpdateAgentRequest):
    """
    Update an agent's configuration.

    Args:
        agent_id: Agent ID
        request: Update request

    Returns:
        Updated agent

    Raises:
        404: Agent not found
    """
    try:
        start_time = __import__('time').time()

        agent = await manager.update_agent(agent_id, request)

        if not agent:
            metrics.api_requests_total.labels(
                method="PUT",
                endpoint="/api/v1/agents/{agent_id}",
                status="404"
            ).inc()
            raise HTTPException(status_code=404, detail="Agent not found")

        duration = __import__('time').time() - start_time
        metrics.api_requests_total.labels(
            method="PUT",
            endpoint="/api/v1/agents/{agent_id}",
            status="200"
        ).inc()
        metrics.api_request_duration.labels(
            method="PUT",
            endpoint="/api/v1/agents/{agent_id}"
        ).observe(duration)

        return agent

    except HTTPException:
        raise
    except Exception as e:
        logger.error("update_agent_failed", error=str(e))
        metrics.api_requests_total.labels(
            method="PUT",
            endpoint="/api/v1/agents/{agent_id}",
            status="500"
        ).inc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.delete("/api/v1/agents/{agent_id}", status_code=204)
async def delete_agent(agent_id: str):
    """
    Delete an agent.

    Deletes the agent and all its associated data (events, executions).

    Args:
        agent_id: Agent ID

    Raises:
        404: Agent not found
    """
    try:
        start_time = __import__('time').time()

        deleted = await manager.delete_agent(agent_id)

        if not deleted:
            metrics.api_requests_total.labels(
                method="DELETE",
                endpoint="/api/v1/agents/{agent_id}",
                status="404"
            ).inc()
            raise HTTPException(status_code=404, detail="Agent not found")

        duration = __import__('time').time() - start_time
        metrics.api_requests_total.labels(
            method="DELETE",
            endpoint="/api/v1/agents/{agent_id}",
            status="204"
        ).inc()
        metrics.api_request_duration.labels(
            method="DELETE",
            endpoint="/api/v1/agents/{agent_id}"
        ).observe(duration)

        return JSONResponse(status_code=204, content=None)

    except HTTPException:
        raise
    except Exception as e:
        logger.error("delete_agent_failed", error=str(e))
        metrics.api_requests_total.labels(
            method="DELETE",
            endpoint="/api/v1/agents/{agent_id}",
            status="500"
        ).inc()
        raise HTTPException(status_code=500, detail="Internal server error")


# Agent Execution Endpoints

@app.post("/api/v1/agents/{agent_id}/execute", response_model=ExecutionResult)
async def execute_agent(agent_id: str, request: ExecuteAgentRequest):
    """
    Execute an agent with a task.

    The agent must be in IDLE or PAUSED status to execute.
    Execution involves:
    1. Getting an execution plan from Meta Planner Service
    2. Executing the task using Executor Service
    3. Updating agent state and metrics

    Args:
        agent_id: Agent ID
        request: Execution request

    Returns:
        Execution result

    Raises:
        404: Agent not found
        400: Agent in invalid state for execution
    """
    try:
        start_time = __import__('time').time()

        result = await manager.execute_agent(agent_id, request)

        duration = __import__('time').time() - start_time
        metrics.api_requests_total.labels(
            method="POST",
            endpoint="/api/v1/agents/{agent_id}/execute",
            status="200"
        ).inc()
        metrics.api_request_duration.labels(
            method="POST",
            endpoint="/api/v1/agents/{agent_id}/execute"
        ).observe(duration)

        return result

    except ValueError as e:
        metrics.api_requests_total.labels(
            method="POST",
            endpoint="/api/v1/agents/{agent_id}/execute",
            status="400"
        ).inc()
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("execute_agent_failed", error=str(e), agent_id=agent_id)
        metrics.api_requests_total.labels(
            method="POST",
            endpoint="/api/v1/agents/{agent_id}/execute",
            status="500"
        ).inc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.post("/api/v1/agents/{agent_id}/pause", response_model=Agent)
async def pause_agent(agent_id: str):
    """
    Pause a running agent.

    Args:
        agent_id: Agent ID

    Returns:
        Updated agent

    Raises:
        404: Agent not found
        400: Agent not in RUNNING status
    """
    try:
        agent = await manager.pause_agent(agent_id)

        if not agent:
            raise HTTPException(
                status_code=400,
                detail="Agent not found or not in RUNNING status"
            )

        metrics.api_requests_total.labels(
            method="POST",
            endpoint="/api/v1/agents/{agent_id}/pause",
            status="200"
        ).inc()

        return agent

    except HTTPException:
        raise
    except Exception as e:
        logger.error("pause_agent_failed", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@app.post("/api/v1/agents/{agent_id}/resume", response_model=Agent)
async def resume_agent(agent_id: str):
    """
    Resume a paused agent.

    Args:
        agent_id: Agent ID

    Returns:
        Updated agent

    Raises:
        404: Agent not found
        400: Agent not in PAUSED status
    """
    try:
        agent = await manager.resume_agent(agent_id)

        if not agent:
            raise HTTPException(
                status_code=400,
                detail="Agent not found or not in PAUSED status"
            )

        metrics.api_requests_total.labels(
            method="POST",
            endpoint="/api/v1/agents/{agent_id}/resume",
            status="200"
        ).inc()

        return agent

    except HTTPException:
        raise
    except Exception as e:
        logger.error("resume_agent_failed", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@app.post("/api/v1/agents/{agent_id}/terminate", response_model=Agent)
async def terminate_agent(agent_id: str):
    """
    Terminate an agent.

    Sets agent status to TERMINATED. The agent cannot be used after termination.

    Args:
        agent_id: Agent ID

    Returns:
        Updated agent

    Raises:
        404: Agent not found
    """
    try:
        agent = await manager.terminate_agent(agent_id)

        if not agent:
            raise HTTPException(status_code=404, detail="Agent not found")

        metrics.api_requests_total.labels(
            method="POST",
            endpoint="/api/v1/agents/{agent_id}/terminate",
            status="200"
        ).inc()

        return agent

    except HTTPException:
        raise
    except Exception as e:
        logger.error("terminate_agent_failed", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


# Statistics Endpoint

@app.get("/api/v1/agents/stats", response_model=AgentStatistics)
async def get_statistics(
    user_id: Optional[str] = Query(None, description="Filter by user ID")
):
    """
    Get agent statistics.

    Returns aggregate statistics including:
    - Total agents
    - Agents by type
    - Agents by status
    - Total executions
    - Success rate
    - Average execution duration

    Args:
        user_id: Optional user ID filter

    Returns:
        Agent statistics
    """
    try:
        start_time = __import__('time').time()

        stats = await manager.get_statistics(user_id)

        duration = __import__('time').time() - start_time
        metrics.api_requests_total.labels(
            method="GET",
            endpoint="/api/v1/agents/stats",
            status="200"
        ).inc()
        metrics.api_request_duration.labels(
            method="GET",
            endpoint="/api/v1/agents/stats"
        ).observe(duration)

        return stats

    except Exception as e:
        logger.error("get_statistics_failed", error=str(e))
        metrics.api_requests_total.labels(
            method="GET",
            endpoint="/api/v1/agents/stats",
            status="500"
        ).inc()
        raise HTTPException(status_code=500, detail="Internal server error")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host=confClass.HOST,
        port=confClass.PORT,
        log_level=confClass.LOG_LEVEL.lower()
    )
