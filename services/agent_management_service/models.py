"""
Data models for Agent Management Service.

✓ FUNCTIONAL - Comprehensive Pydantic models for agent lifecycle management
"""
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum
from pydantic import BaseModel, Field, ConfigDict
import uuid


class AgentStatus(str, Enum):
    """Agent instance status."""
    INITIALIZING = "initializing"
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    TERMINATED = "terminated"


class AgentType(str, Enum):
    """Types of agents in the system."""
    PLANNER = "planner"          # Meta-planning agent
    EXECUTOR = "executor"        # Task execution agent
    MEMORY = "memory"            # Memory management agent
    RETRIEVAL = "retrieval"      # Information retrieval agent
    CUSTOM = "custom"            # User-defined agent


class AgentPriority(str, Enum):
    """Agent execution priority."""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


class AgentCapability(BaseModel):
    """A capability that an agent possesses."""
    model_config = ConfigDict(protected_namespaces=())

    name: str = Field(..., description="Capability name")
    version: str = Field(default="1.0", description="Capability version")
    description: Optional[str] = Field(None, description="Capability description")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Capability parameters")
    enabled: bool = Field(default=True, description="Whether capability is enabled")


class AgentConfig(BaseModel):
    """Configuration for an agent instance."""
    model_config = ConfigDict(protected_namespaces=())

    llm_config_id: Optional[str] = Field(None, description="Reference to LLM configuration")
    max_iterations: int = Field(default=10, ge=1, le=100, description="Maximum execution iterations")
    timeout_seconds: int = Field(default=300, ge=10, le=3600, description="Execution timeout")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="LLM temperature")
    max_tokens: int = Field(default=2000, ge=1, le=32000, description="Maximum tokens per response")
    memory_enabled: bool = Field(default=True, description="Enable memory integration")
    tools_enabled: bool = Field(default=True, description="Enable tool usage")
    capabilities: List[AgentCapability] = Field(default_factory=list, description="Agent capabilities")
    custom_parameters: Dict[str, Any] = Field(default_factory=dict, description="Custom configuration")


class AgentMetrics(BaseModel):
    """Runtime metrics for an agent."""
    model_config = ConfigDict(protected_namespaces=())

    total_executions: int = Field(default=0, ge=0, description="Total execution count")
    successful_executions: int = Field(default=0, ge=0, description="Successful executions")
    failed_executions: int = Field(default=0, ge=0, description="Failed executions")
    average_duration_seconds: float = Field(default=0.0, ge=0.0, description="Average execution duration")
    total_tokens_used: int = Field(default=0, ge=0, description="Total LLM tokens consumed")
    last_execution_time: Optional[datetime] = Field(None, description="Last execution timestamp")
    error_rate: float = Field(default=0.0, ge=0.0, le=1.0, description="Error rate (0.0 to 1.0)")


class AgentState(BaseModel):
    """Current state of an agent instance."""
    model_config = ConfigDict(protected_namespaces=())

    current_task_id: Optional[str] = Field(None, description="Currently executing task ID")
    iteration_count: int = Field(default=0, ge=0, description="Current iteration count")
    context: Dict[str, Any] = Field(default_factory=dict, description="Agent context/memory")
    variables: Dict[str, Any] = Field(default_factory=dict, description="Runtime variables")
    last_output: Optional[str] = Field(None, description="Last agent output")
    last_error: Optional[str] = Field(None, description="Last error message")
    checkpoint_data: Optional[Dict[str, Any]] = Field(None, description="Checkpoint/resume data")


class Agent(BaseModel):
    """An agent instance."""
    model_config = ConfigDict(protected_namespaces=())

    agent_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique agent ID")
    user_id: str = Field(..., description="User who owns this agent")
    agent_type: AgentType = Field(..., description="Type of agent")
    name: str = Field(..., min_length=1, max_length=200, description="Agent name")
    description: Optional[str] = Field(None, max_length=1000, description="Agent description")
    status: AgentStatus = Field(default=AgentStatus.INITIALIZING, description="Current status")
    priority: AgentPriority = Field(default=AgentPriority.NORMAL, description="Execution priority")
    config: AgentConfig = Field(default_factory=AgentConfig, description="Agent configuration")
    state: AgentState = Field(default_factory=AgentState, description="Current state")
    metrics: AgentMetrics = Field(default_factory=AgentMetrics, description="Runtime metrics")
    tags: List[str] = Field(default_factory=list, description="Agent tags")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    started_at: Optional[datetime] = Field(None, description="Execution start time")
    completed_at: Optional[datetime] = Field(None, description="Execution completion time")


class CreateAgentRequest(BaseModel):
    """Request to create a new agent."""
    model_config = ConfigDict(protected_namespaces=())

    user_id: str = Field(..., description="User ID")
    agent_type: AgentType = Field(..., description="Type of agent to create")
    name: str = Field(..., min_length=1, max_length=200, description="Agent name")
    description: Optional[str] = Field(None, max_length=1000, description="Agent description")
    priority: AgentPriority = Field(default=AgentPriority.NORMAL, description="Execution priority")
    config: Optional[AgentConfig] = None
    tags: List[str] = Field(default_factory=list, description="Agent tags")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class UpdateAgentRequest(BaseModel):
    """Request to update an agent."""
    model_config = ConfigDict(protected_namespaces=())

    name: Optional[str] = Field(None, min_length=1, max_length=200, description="New name")
    description: Optional[str] = Field(None, max_length=1000, description="New description")
    priority: Optional[AgentPriority] = None
    config: Optional[AgentConfig] = None
    tags: Optional[List[str]] = None
    metadata: Optional[Dict[str, Any]] = None


class ExecuteAgentRequest(BaseModel):
    """Request to execute an agent with a task."""
    model_config = ConfigDict(protected_namespaces=())

    task: str = Field(..., min_length=1, description="Task description")
    context: Dict[str, Any] = Field(default_factory=dict, description="Execution context")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Execution parameters")
    timeout_override: Optional[int] = Field(None, ge=10, le=3600, description="Override timeout")


class ExecutionResult(BaseModel):
    """Result of an agent execution."""
    model_config = ConfigDict(protected_namespaces=())

    execution_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Execution ID")
    agent_id: str = Field(..., description="Agent ID")
    task: str = Field(..., description="Task that was executed")
    status: str = Field(..., description="Execution status (success, failure, timeout)")
    output: Optional[str] = Field(None, description="Agent output")
    error: Optional[str] = Field(None, description="Error message if failed")
    iterations: int = Field(default=0, ge=0, description="Number of iterations executed")
    tokens_used: int = Field(default=0, ge=0, description="Total tokens consumed")
    duration_seconds: float = Field(default=0.0, ge=0.0, description="Execution duration")
    context_updates: Dict[str, Any] = Field(default_factory=dict, description="Updated context")
    started_at: datetime = Field(default_factory=datetime.utcnow, description="Start time")
    completed_at: Optional[datetime] = Field(None, description="Completion time")


class AgentListFilter(BaseModel):
    """Filters for listing agents."""
    model_config = ConfigDict(protected_namespaces=())

    user_id: Optional[str] = None
    agent_type: Optional[AgentType] = None
    status: Optional[AgentStatus] = None
    priority: Optional[AgentPriority] = None
    tags: Optional[List[str]] = None
    limit: int = Field(default=50, ge=1, le=500, description="Maximum results")
    offset: int = Field(default=0, ge=0, description="Result offset")


class AgentStatistics(BaseModel):
    """Statistics for agents."""
    model_config = ConfigDict(protected_namespaces=())

    total_agents: int = Field(default=0, ge=0, description="Total agents")
    by_type: Dict[str, int] = Field(default_factory=dict, description="Agents by type")
    by_status: Dict[str, int] = Field(default_factory=dict, description="Agents by status")
    total_executions: int = Field(default=0, ge=0, description="Total executions")
    success_rate: float = Field(default=0.0, ge=0.0, le=1.0, description="Overall success rate")
    average_duration: float = Field(default=0.0, ge=0.0, description="Average execution duration")


class AgentEvent(BaseModel):
    """An event in an agent's lifecycle."""
    model_config = ConfigDict(protected_namespaces=())

    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Event ID")
    agent_id: str = Field(..., description="Agent ID")
    event_type: str = Field(..., description="Event type (created, started, completed, failed, etc.)")
    description: str = Field(..., description="Event description")
    data: Dict[str, Any] = Field(default_factory=dict, description="Event data")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Event timestamp")


class BulkAgentOperation(BaseModel):
    """Bulk operation on multiple agents."""
    model_config = ConfigDict(protected_namespaces=())

    operation: str = Field(..., description="Operation type (start, pause, terminate, update)")
    agent_ids: List[str] = Field(..., min_length=1, description="Agent IDs to operate on")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Operation parameters")


class BulkOperationResult(BaseModel):
    """Result of a bulk operation."""
    model_config = ConfigDict(protected_namespaces=())

    total_requested: int = Field(..., ge=0, description="Total agents requested")
    successful: int = Field(..., ge=0, description="Successfully processed")
    failed: int = Field(..., ge=0, description="Failed to process")
    agent_ids_succeeded: List[str] = Field(default_factory=list, description="Successful agent IDs")
    errors: List[Dict[str, Any]] = Field(default_factory=list, description="Error details")
