"""
Pydantic data models for Training Service.

✓ FUNCTIONAL - Complete model definitions with validation
"""
from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, List, Optional, Any
from enum import Enum
from datetime import datetime
import uuid

class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class TrainingMetrics(BaseModel):
    """Training metrics for a single epoch."""
    model_config = ConfigDict(protected_namespaces=())

    epoch: int
    loss: float
    accuracy: float
    val_loss: float
    val_accuracy: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class TrainingConfig(BaseModel):
    """Configuration parameters for a training job."""
    model_config = ConfigDict(protected_namespaces=())

    epochs: int = 10
    batch_size: int = 32
    learning_rate: float = 0.001
    validation_split: float = 0.2
    early_stopping_patience: int = 3
    model_architecture: str = "transformer_base"

class TrainingJob(BaseModel):
    """A training job with status and metrics."""
    model_config = ConfigDict(protected_namespaces=())

    job_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    dataset_id: str
    model_type: str
    config: TrainingConfig
    status: JobStatus = JobStatus.PENDING
    current_epoch: int = 0
    metrics: List[TrainingMetrics] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    error_message: Optional[str] = None

class Dataset(BaseModel):
    """Dataset metadata and information."""
    model_config = ConfigDict(protected_namespaces=())

    dataset_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: Optional[str] = None
    size_bytes: int
    example_count: int
    format: str
    version: str = "1.0"
    metadata: Dict[str, Any] = {}
    created_at: datetime = Field(default_factory=datetime.utcnow)
    path: str  # Path to storage (mocked for now)

class CreateJobRequest(BaseModel):
    """Request to create a new training job."""
    model_config = ConfigDict(protected_namespaces=())

    user_id: str
    dataset_id: str
    model_type: str
    config: Optional[TrainingConfig] = None
