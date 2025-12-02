"""
Agent Manager - Core business logic for Agent Management Service.

✓ FUNCTIONAL - Complete agent lifecycle management with Redis storage
"""
import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import redis.asyncio as redis
import structlog

from conf import confClass
from models import (
    Agent,
    AgentEvent,
    AgentListFilter,
    AgentStatistics,
    AgentStatus,
    AgentType,
    BulkAgentOperation,
    BulkOperationResult,
    CreateAgentRequest,
    ExecuteAgentRequest,
    ExecutionResult,
    UpdateAgentRequest,
)
from mock_clients import (
    MockExecutorClient,
    MockLLMConfigClient,
    MockMetaPlannerClient,
)
import metrics

logger = structlog.get_logger(__name__)


class AgentManager:
    """Manages agent lifecycle and execution."""

    def __init__(self, redis_client: redis.Redis):
        """
        Initialize Agent Manager.

        Args:
            redis_client: Redis client for storage
        """
        self.redis = redis_client
        self.executor_client: Optional[MockExecutorClient] = None
        self.llm_config_client: Optional[MockLLMConfigClient] = None
        self.meta_planner_client: Optional[MockMetaPlannerClient] = None

        logger.info(
            "agent_manager_initialized",
            redis_db=confClass.REDIS_DB
        )

    async def initialize_clients(self):
        """Initialize integration clients."""
        if confClass.ENABLE_MOCK_CLIENTS:
            self.executor_client = MockExecutorClient(
                confClass.get_executor_url()
            )
            self.llm_config_client = MockLLMConfigClient(
                confClass.get_llm_config_url()
            )
            self.meta_planner_client = MockMetaPlannerClient(
                confClass.get_meta_planner_url()
            )

            logger.info(
                "mock_clients_initialized",
                executor_url=confClass.get_executor_url(),
                llm_config_url=confClass.get_llm_config_url(),
                meta_planner_url=confClass.get_meta_planner_url()
            )

    async def close_clients(self):
        """Close integration clients."""
        if self.executor_client:
            await self.executor_client.close()
        if self.llm_config_client:
            await self.llm_config_client.close()
        if self.meta_planner_client:
            await self.meta_planner_client.close()

        logger.info("integration_clients_closed")

    # Agent CRUD Operations

    async def create_agent(self, request: CreateAgentRequest) -> Agent:
        """
        Create a new agent.

        Args:
            request: Agent creation request

        Returns:
            Created agent

        Raises:
            ValueError: If user exceeds agent limit
        """
        start_time = time.time()

        # Check user agent limit
        user_agents_key = f"{confClass.REDIS_USER_AGENTS_PREFIX}{request.user_id}"
        user_agent_count = await self.redis.scard(user_agents_key)

        if user_agent_count >= confClass.MAX_AGENTS_PER_USER:
            raise ValueError(
                f"User {request.user_id} has reached maximum agent limit "
                f"({confClass.MAX_AGENTS_PER_USER})"
            )

        # Create agent instance
        agent = Agent(
            user_id=request.user_id,
            agent_type=request.agent_type,
            name=request.name,
            description=request.description,
            priority=request.priority,
            config=request.config or {},
            tags=request.tags,
            metadata=request.metadata
        )

        # Get recommended LLM config if not provided
        if not agent.config.llm_config_id and self.llm_config_client:
            try:
                llm_config = await self.llm_config_client.get_config_by_type(
                    agent.agent_type.value
                )
                agent.config.llm_config_id = llm_config.get("config_id")
            except Exception as e:
                logger.warning(
                    "failed_to_get_llm_config",
                    error=str(e),
                    agent_type=agent.agent_type
                )

        # Store agent
        agent_key = f"{confClass.REDIS_AGENT_PREFIX}{agent.agent_id}"
        await self.redis.set(
            agent_key,
            agent.model_dump_json(),
            ex=86400 * confClass.MAX_AGENT_HISTORY_DAYS
        )

        # Add to user's agent set
        await self.redis.sadd(user_agents_key, agent.agent_id)

        # Add to type index
        type_key = f"{confClass.REDIS_TYPE_AGENTS_PREFIX}{agent.agent_type.value}"
        await self.redis.sadd(type_key, agent.agent_id)

        # Update status to IDLE
        agent.status = AgentStatus.IDLE
        agent.updated_at = datetime.utcnow()
        await self._update_agent_data(agent)

        # Log event
        await self._log_event(
            agent.agent_id,
            "created",
            f"Agent '{agent.name}' created",
            {"agent_type": agent.agent_type.value}
        )

        # Metrics
        duration = time.time() - start_time
        metrics.agents_total.labels(
            user_id=request.user_id,
            agent_type=request.agent_type.value,
            priority=request.priority.value
        ).inc()

        metrics.agents_active.labels(
            agent_type=request.agent_type.value,
            status=agent.status.value
        ).inc()

        metrics.agent_creation_duration.labels(
            agent_type=request.agent_type.value
        ).observe(duration)

        logger.info(
            "agent_created",
            agent_id=agent.agent_id,
            agent_type=agent.agent_type,
            user_id=agent.user_id,
            duration=duration
        )

        return agent

    async def get_agent(self, agent_id: str) -> Optional[Agent]:
        """
        Get agent by ID.

        Args:
            agent_id: Agent ID

        Returns:
            Agent or None if not found
        """
        agent_key = f"{confClass.REDIS_AGENT_PREFIX}{agent_id}"
        data = await self.redis.get(agent_key)

        if not data:
            return None

        return Agent.model_validate_json(data)

    async def update_agent(
        self,
        agent_id: str,
        request: UpdateAgentRequest
    ) -> Optional[Agent]:
        """
        Update agent configuration.

        Args:
            agent_id: Agent ID
            request: Update request

        Returns:
            Updated agent or None if not found
        """
        agent = await self.get_agent(agent_id)
        if not agent:
            return None

        # Update fields
        update_data = request.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            if hasattr(agent, field):
                setattr(agent, field, value)

        agent.updated_at = datetime.utcnow()

        # Store updated agent
        await self._update_agent_data(agent)

        # Log event
        await self._log_event(
            agent_id,
            "updated",
            "Agent configuration updated",
            update_data
        )

        # Metrics
        metrics.agent_config_updates.labels(
            agent_id=agent_id,
            update_type="manual"
        ).inc()

        logger.info(
            "agent_updated",
            agent_id=agent_id,
            updates=list(update_data.keys())
        )

        return agent

    async def delete_agent(self, agent_id: str) -> bool:
        """
        Delete an agent.

        Args:
            agent_id: Agent ID

        Returns:
            True if deleted, False if not found
        """
        agent = await self.get_agent(agent_id)
        if not agent:
            return False

        # Remove from Redis
        agent_key = f"{confClass.REDIS_AGENT_PREFIX}{agent_id}"
        await self.redis.delete(agent_key)

        # Remove from user's agent set
        user_agents_key = f"{confClass.REDIS_USER_AGENTS_PREFIX}{agent.user_id}"
        await self.redis.srem(user_agents_key, agent_id)

        # Remove from type index
        type_key = f"{confClass.REDIS_TYPE_AGENTS_PREFIX}{agent.agent_type.value}"
        await self.redis.srem(type_key, agent_id)

        # Delete events
        events_pattern = f"{confClass.REDIS_EVENT_PREFIX}{agent_id}:*"
        cursor = 0
        while True:
            cursor, keys = await self.redis.scan(
                cursor,
                match=events_pattern,
                count=100
            )
            if keys:
                await self.redis.delete(*keys)
            if cursor == 0:
                break

        # Metrics
        metrics.agents_active.labels(
            agent_type=agent.agent_type.value,
            status=agent.status.value
        ).dec()

        logger.info(
            "agent_deleted",
            agent_id=agent_id,
            agent_type=agent.agent_type
        )

        return True

    async def list_agents(
        self,
        filter_params: AgentListFilter
    ) -> List[Agent]:
        """
        List agents with filters.

        Args:
            filter_params: Filter parameters

        Returns:
            List of agents
        """
        # Get agent IDs based on filters
        if filter_params.user_id:
            user_agents_key = f"{confClass.REDIS_USER_AGENTS_PREFIX}{filter_params.user_id}"
            agent_ids = await self.redis.smembers(user_agents_key)
            agent_ids = [aid.decode('utf-8') if isinstance(aid, bytes) else aid for aid in agent_ids]
        elif filter_params.agent_type:
            type_key = f"{confClass.REDIS_TYPE_AGENTS_PREFIX}{filter_params.agent_type.value}"
            agent_ids = await self.redis.smembers(type_key)
            agent_ids = [aid.decode('utf-8') if isinstance(aid, bytes) else aid for aid in agent_ids]
        else:
            # Get all agents (scan pattern)
            pattern = f"{confClass.REDIS_AGENT_PREFIX}*"
            agent_ids = []
            cursor = 0
            while True:
                cursor, keys = await self.redis.scan(
                    cursor,
                    match=pattern,
                    count=100
                )
                for key in keys:
                    key_str = key.decode('utf-8') if isinstance(key, bytes) else key
                    agent_id = key_str.replace(confClass.REDIS_AGENT_PREFIX, "")
                    agent_ids.append(agent_id)
                if cursor == 0:
                    break

        # Fetch agents
        agents = []
        for agent_id in agent_ids:
            agent = await self.get_agent(agent_id)
            if agent:
                # Apply filters
                if filter_params.status and agent.status != filter_params.status:
                    continue
                if filter_params.priority and agent.priority != filter_params.priority:
                    continue
                if filter_params.tags:
                    if not any(tag in agent.tags for tag in filter_params.tags):
                        continue

                agents.append(agent)

        # Sort by creation time (newest first)
        agents.sort(key=lambda a: a.created_at, reverse=True)

        # Apply pagination
        start = filter_params.offset
        end = start + filter_params.limit
        return agents[start:end]

    # Agent Execution

    async def execute_agent(
        self,
        agent_id: str,
        request: ExecuteAgentRequest
    ) -> ExecutionResult:
        """
        Execute an agent with a task.

        Args:
            agent_id: Agent ID
            request: Execution request

        Returns:
            Execution result

        Raises:
            ValueError: If agent not found or not in valid state
        """
        start_time = time.time()

        agent = await self.get_agent(agent_id)
        if not agent:
            raise ValueError(f"Agent {agent_id} not found")

        if agent.status not in [AgentStatus.IDLE, AgentStatus.PAUSED]:
            raise ValueError(
                f"Agent {agent_id} is {agent.status.value}, "
                f"cannot execute (must be idle or paused)"
            )

        # Update agent status
        await self._update_agent_status(
            agent,
            AgentStatus.RUNNING
        )
        agent.state.current_task_id = request.task
        agent.started_at = datetime.utcnow()
        await self._update_agent_data(agent)

        # Log event
        await self._log_event(
            agent_id,
            "execution_started",
            f"Started execution: {request.task[:100]}",
            {"task": request.task}
        )

        try:
            # Get execution plan from Meta Planner
            plan = None
            if self.meta_planner_client:
                try:
                    capabilities = [c.name for c in agent.config.capabilities]
                    plan = await self.meta_planner_client.create_plan(
                        task=request.task,
                        context=request.context,
                        agent_capabilities=capabilities
                    )
                    logger.info(
                        "plan_created",
                        agent_id=agent_id,
                        plan_id=plan.get("plan_id"),
                        steps=len(plan.get("steps", []))
                    )
                except Exception as e:
                    logger.warning(
                        "failed_to_create_plan",
                        error=str(e),
                        agent_id=agent_id
                    )

            # Execute task
            execution_output = None
            iterations = 0
            tokens_used = 0

            if self.executor_client:
                try:
                    timeout = request.timeout_override or agent.config.timeout_seconds
                    execution_output = await self.executor_client.execute_task(
                        task=request.task,
                        tools=[c.name for c in agent.config.capabilities],
                        context=request.context,
                        timeout=timeout
                    )

                    iterations = execution_output.get("iterations", 0)
                    tokens_used = execution_output.get("tokens_used", 0)

                    logger.info(
                        "task_executed",
                        agent_id=agent_id,
                        iterations=iterations,
                        tokens=tokens_used
                    )
                except Exception as e:
                    logger.error(
                        "execution_failed",
                        error=str(e),
                        agent_id=agent_id
                    )
                    raise

            # Update agent state
            agent.state.iteration_count += iterations
            agent.state.last_output = execution_output.get("output") if execution_output else None
            agent.completed_at = datetime.utcnow()

            # Update metrics
            agent.metrics.total_executions += 1
            agent.metrics.successful_executions += 1
            agent.metrics.total_tokens_used += tokens_used
            agent.metrics.last_execution_time = datetime.utcnow()

            # Calculate average duration
            if agent.metrics.total_executions > 0:
                total_duration = agent.metrics.average_duration_seconds * (agent.metrics.total_executions - 1)
                new_duration = time.time() - start_time
                agent.metrics.average_duration_seconds = (total_duration + new_duration) / agent.metrics.total_executions

            # Update status
            await self._update_agent_status(agent, AgentStatus.COMPLETED)
            await self._update_agent_data(agent)

            # Create execution result
            result = ExecutionResult(
                agent_id=agent_id,
                task=request.task,
                status="success",
                output=execution_output.get("output") if execution_output else "No output",
                iterations=iterations,
                tokens_used=tokens_used,
                duration_seconds=time.time() - start_time,
                completed_at=datetime.utcnow()
            )

            # Store execution result
            exec_key = f"{confClass.REDIS_EXECUTION_PREFIX}{result.execution_id}"
            await self.redis.set(
                exec_key,
                result.model_dump_json(),
                ex=86400 * 7  # Keep for 7 days
            )

            # Log event
            await self._log_event(
                agent_id,
                "execution_completed",
                "Execution completed successfully",
                {
                    "execution_id": result.execution_id,
                    "iterations": iterations,
                    "tokens": tokens_used
                }
            )

            # Metrics
            metrics.agent_executions_total.labels(
                agent_id=agent_id,
                agent_type=agent.agent_type.value,
                status="success"
            ).inc()

            metrics.record_agent_execution(
                agent_type=agent.agent_type.value,
                status="success",
                duration=result.duration_seconds,
                iterations=iterations,
                tokens_used=tokens_used
            )

            logger.info(
                "agent_execution_completed",
                agent_id=agent_id,
                execution_id=result.execution_id,
                duration=result.duration_seconds
            )

            return result

        except Exception as e:
            # Update agent state with error
            agent.state.last_error = str(e)
            agent.metrics.failed_executions += 1

            # Update status
            await self._update_agent_status(agent, AgentStatus.FAILED)
            await self._update_agent_data(agent)

            # Log event
            await self._log_event(
                agent_id,
                "execution_failed",
                f"Execution failed: {str(e)}",
                {"error": str(e)}
            )

            # Create error result
            result = ExecutionResult(
                agent_id=agent_id,
                task=request.task,
                status="failure",
                error=str(e),
                iterations=0,
                tokens_used=0,
                duration_seconds=time.time() - start_time,
                completed_at=datetime.utcnow()
            )

            # Metrics
            metrics.agent_executions_total.labels(
                agent_id=agent_id,
                agent_type=agent.agent_type.value,
                status="failure"
            ).inc()

            logger.error(
                "agent_execution_failed",
                agent_id=agent_id,
                error=str(e)
            )

            return result

    async def pause_agent(self, agent_id: str) -> Optional[Agent]:
        """Pause a running agent."""
        agent = await self.get_agent(agent_id)
        if not agent or agent.status != AgentStatus.RUNNING:
            return None

        await self._update_agent_status(agent, AgentStatus.PAUSED)
        await self._update_agent_data(agent)

        await self._log_event(agent_id, "paused", "Agent paused")

        return agent

    async def resume_agent(self, agent_id: str) -> Optional[Agent]:
        """Resume a paused agent."""
        agent = await self.get_agent(agent_id)
        if not agent or agent.status != AgentStatus.PAUSED:
            return None

        await self._update_agent_status(agent, AgentStatus.IDLE)
        await self._update_agent_data(agent)

        await self._log_event(agent_id, "resumed", "Agent resumed")

        return agent

    async def terminate_agent(self, agent_id: str) -> Optional[Agent]:
        """Terminate an agent."""
        agent = await self.get_agent(agent_id)
        if not agent:
            return None

        old_status = agent.status
        await self._update_agent_status(agent, AgentStatus.TERMINATED)
        agent.completed_at = datetime.utcnow()
        await self._update_agent_data(agent)

        await self._log_event(
            agent_id,
            "terminated",
            f"Agent terminated from {old_status.value} status"
        )

        return agent

    # Statistics

    async def get_statistics(self, user_id: Optional[str] = None) -> AgentStatistics:
        """Get agent statistics."""
        filter_params = AgentListFilter(user_id=user_id, limit=1000)
        agents = await self.list_agents(filter_params)

        by_type: Dict[str, int] = {}
        by_status: Dict[str, int] = {}
        total_executions = 0
        total_successful = 0
        total_duration = 0.0
        count_with_duration = 0

        for agent in agents:
            # Count by type
            type_val = agent.agent_type.value
            by_type[type_val] = by_type.get(type_val, 0) + 1

            # Count by status
            status_val = agent.status.value
            by_status[status_val] = by_status.get(status_val, 0) + 1

            # Aggregate metrics
            total_executions += agent.metrics.total_executions
            total_successful += agent.metrics.successful_executions

            if agent.metrics.average_duration_seconds > 0:
                total_duration += agent.metrics.average_duration_seconds
                count_with_duration += 1

        success_rate = (
            total_successful / total_executions if total_executions > 0 else 0.0
        )
        avg_duration = (
            total_duration / count_with_duration if count_with_duration > 0 else 0.0
        )

        return AgentStatistics(
            total_agents=len(agents),
            by_type=by_type,
            by_status=by_status,
            total_executions=total_executions,
            success_rate=success_rate,
            average_duration=avg_duration
        )

    # Helper Methods

    async def _update_agent_data(self, agent: Agent):
        """Update agent data in Redis."""
        agent_key = f"{confClass.REDIS_AGENT_PREFIX}{agent.agent_id}"
        await self.redis.set(
            agent_key,
            agent.model_dump_json(),
            ex=86400 * confClass.MAX_AGENT_HISTORY_DAYS
        )

    async def _update_agent_status(
        self,
        agent: Agent,
        new_status: AgentStatus
    ):
        """Update agent status and log transition."""
        old_status = agent.status
        agent.status = new_status
        agent.updated_at = datetime.utcnow()

        # Metrics
        metrics.agent_status_changes.labels(
            agent_type=agent.agent_type.value,
            from_status=old_status.value,
            to_status=new_status.value
        ).inc()

        logger.info(
            "agent_status_changed",
            agent_id=agent.agent_id,
            from_status=old_status.value,
            to_status=new_status.value
        )

    async def _log_event(
        self,
        agent_id: str,
        event_type: str,
        description: str,
        data: Optional[Dict[str, Any]] = None
    ):
        """Log an agent event."""
        event = AgentEvent(
            agent_id=agent_id,
            event_type=event_type,
            description=description,
            data=data or {}
        )

        # Store event
        event_key = f"{confClass.REDIS_EVENT_PREFIX}{agent_id}:{event.event_id}"
        await self.redis.set(
            event_key,
            event.model_dump_json(),
            ex=86400 * confClass.MAX_AGENT_HISTORY_DAYS
        )

        # Metrics
        if confClass.ENABLE_EVENT_LOGGING:
            metrics.agent_events_total.labels(
                agent_id=agent_id,
                event_type=event_type
            ).inc()

        logger.info(
            "agent_event_logged",
            agent_id=agent_id,
            event_type=event_type,
            event_id=event.event_id
        )
