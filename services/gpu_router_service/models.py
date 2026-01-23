"""GPU Router Service data models."""
from pydantic import BaseModel, Field
from typing import Literal, Optional, Dict, Any
from datetime import datetime


class GPUDevice(BaseModel):
    """Represents a GPU device with current state."""

    device_id: str = Field(..., description="Device identifier (e.g., arc-a770, tesla-p4)")
    device_type: Literal["intel_arc", "nvidia_tesla", "cpu"] = Field(
        ..., description="GPU type or CPU fallback"
    )
    total_memory_gb: float = Field(..., description="Total GPU memory in GB")
    available_memory_gb: float = Field(..., description="Currently available memory in GB")
    utilization_percent: float = Field(
        default=0.0, ge=0.0, le=100.0, description="GPU utilization percentage"
    )
    status: Literal["online", "offline", "busy", "error"] = Field(
        default="online", description="Device status"
    )
    current_tasks: int = Field(default=0, ge=0, description="Number of active tasks")
    temperature_celsius: Optional[float] = Field(
        None, ge=0.0, le=150.0, description="GPU temperature"
    )
    power_draw_watts: Optional[float] = Field(
        None, ge=0.0, description="Current power consumption"
    )


class TaskRequirements(BaseModel):
    """LLM task requirements for routing decision."""

    task_id: str = Field(..., description="Unique task identifier")
    task_type: Literal["embedding", "llm_generation", "training"] = Field(
        ..., description="Type of task"
    )
    model_name: str = Field(..., description="Model name (e.g., llama-3-8b, mistral-7b)")
    model_size_gb: float = Field(..., ge=0.0, description="Estimated model size in GB")
    context_length: int = Field(..., ge=128, le=32768, description="Context window size")
    estimated_memory_gb: float = Field(
        ..., ge=0.0, description="Total estimated memory needed (model + context + overhead)"
    )
    priority: Literal["low", "normal", "high"] = Field(
        default="normal", description="Task priority"
    )
    prefer_device: Optional[str] = Field(
        None, description="Preferred device if any (e.g., 'arc-a770')"
    )
    metadata: Optional[Dict[str, Any]] = Field(
        default_factory=dict, description="Additional task metadata"
    )


class RouteDecision(BaseModel):
    """GPU routing decision with justification."""

    task_id: str = Field(..., description="Original task ID")
    assigned_device: str = Field(..., description="Assigned GPU device ID or 'cpu'")
    device_type: str = Field(..., description="Type of assigned device")
    estimated_latency_ms: float = Field(
        ..., ge=0.0, description="Estimated task latency in milliseconds"
    )
    confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Routing confidence score (0.0-1.0)"
    )
    fallback_device: Optional[str] = Field(
        None, description="Fallback device if primary fails"
    )
    reason: str = Field(..., description="Human-readable routing decision rationale")
    timestamp: datetime = Field(
        default_factory=datetime.utcnow, description="Decision timestamp"
    )
    scoring_details: Optional[Dict[str, float]] = Field(
        None, description="Detailed scoring breakdown for debugging"
    )


class TaskRelease(BaseModel):
    """Request to release GPU resources after task completion."""

    task_id: str = Field(..., description="Task ID to release")
    device_id: str = Field(..., description="Device to release resources from")
    memory_gb: float = Field(..., ge=0.0, description="Memory to release in GB")
    success: bool = Field(default=True, description="Whether task completed successfully")
    execution_time_ms: Optional[float] = Field(
        None, ge=0.0, description="Actual execution time"
    )
    tokens_generated: Optional[int] = Field(
        None, ge=0, description="Number of tokens generated (for LLM tasks)"
    )


class GPUMetrics(BaseModel):
    """GPU metrics for monitoring and adaptive routing."""

    device_id: str = Field(..., description="Device identifier")
    timestamp: datetime = Field(
        default_factory=datetime.utcnow, description="Metrics timestamp"
    )
    memory_used_gb: float = Field(..., ge=0.0, description="Memory currently used")
    memory_total_gb: float = Field(..., ge=0.0, description="Total memory capacity")
    utilization_percent: float = Field(
        ..., ge=0.0, le=100.0, description="GPU utilization percentage"
    )
    temperature_celsius: Optional[float] = Field(
        None, ge=0.0, le=150.0, description="GPU temperature"
    )
    power_draw_watts: Optional[float] = Field(
        None, ge=0.0, description="Power consumption"
    )
    tasks_completed: int = Field(default=0, ge=0, description="Cumulative tasks completed")
    tasks_failed: int = Field(default=0, ge=0, description="Cumulative tasks failed")
    avg_latency_ms: float = Field(
        default=0.0, ge=0.0, description="Average task latency"
    )
    tokens_per_second: Optional[float] = Field(
        None, ge=0.0, description="Average throughput (for LLM tasks)"
    )


class HealthResponse(BaseModel):
    """Health check response."""

    status: Literal["healthy", "degraded", "unhealthy"] = Field(
        ..., description="Service health status"
    )
    service: str = Field(default="gpu-router", description="Service name")
    devices: int = Field(..., ge=0, description="Number of registered devices")
    devices_online: int = Field(..., ge=0, description="Number of online devices")
    uptime_seconds: float = Field(..., ge=0.0, description="Service uptime")
    version: str = Field(default="1.0.0", description="Service version")


class DeviceListResponse(BaseModel):
    """Response containing all device states."""

    devices: Dict[str, GPUDevice] = Field(..., description="Map of device_id to device state")
    timestamp: datetime = Field(
        default_factory=datetime.utcnow, description="Response timestamp"
    )


class ErrorResponse(BaseModel):
    """Standard error response."""

    error: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(None, description="Machine-readable error code")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
