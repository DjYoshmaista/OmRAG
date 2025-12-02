"""
Business logic for Training Service.

✓ FUNCTIONAL - Complete training job and dataset management with Redis storage
"""
import json
import redis.asyncio as aioredis
from datetime import datetime
from typing import List, Optional, Dict
import structlog

from conf import confClass as Config
from models import (
    CreateJobRequest,
    Dataset,
    JobStatus,
    TrainingConfig,
    TrainingJob,
    TrainingMetrics,
)
from simulator import TrainingSimulator
from mock_clients import (
    MockEpisodicMemoryClient,
    MockLLMConfigClient,
)
from metrics import (
    metrics_active_jobs,
    metrics_dataset_examples,
    metrics_dataset_size_bytes,
    metrics_datasets_total,
    metrics_jobs_total,
)

logger = structlog.get_logger(__name__)


class TrainingManager:
    """Manages training jobs, datasets, and integration with other services."""

    def __init__(self, redis_client: aioredis.Redis):
        self.redis = redis_client
        self.conf = Config
        self.simulator = TrainingSimulator()

        # Initialize mock clients (will be replaced in Week 8)
        if Config.ENABLE_MOCK_CLIENTS:
            self.episodic_memory_client = MockEpisodicMemoryClient(Config.get_episodic_memory_url())
            self.llm_config_client = MockLLMConfigClient(Config.get_llm_config_url())
        else:
            # Real clients will be implemented in Week 8
            self.episodic_memory_client = None
            self.llm_config_client = None

        logger.info(
            "training_manager_initialized",
            redis_host=Config.REDIS_HOST,
            redis_db=Config.REDIS_DB,
            mock_clients=Config.ENABLE_MOCK_CLIENTS
        )

    async def create_dataset(self, dataset: Dataset) -> Dataset:
        """Create a new dataset."""
        key = f"{Config.REDIS_DATASET_PREFIX}{dataset.dataset_id}"
        await self.redis.set(key, dataset.model_dump_json())

        # Update metrics
        metrics_datasets_total.labels(format=dataset.format, version=dataset.version).inc()
        metrics_dataset_size_bytes.labels(format=dataset.format).observe(dataset.size_bytes)
        metrics_dataset_examples.labels(format=dataset.format).observe(dataset.example_count)

        logger.info("dataset_created", dataset_id=dataset.dataset_id, format=dataset.format)
        return dataset

    async def get_dataset(self, dataset_id: str) -> Optional[Dataset]:
        """Get a dataset by ID."""
        key = f"{Config.REDIS_DATASET_PREFIX}{dataset_id}"
        data = await self.redis.get(key)
        if data:
            return Dataset.model_validate_json(data)
        return None

    async def list_datasets(self) -> List[Dataset]:
        """List all datasets."""
        keys = await self.redis.keys(f"{Config.REDIS_DATASET_PREFIX}*")
        datasets = []
        for key in keys:
            data = await self.redis.get(key)
            if data:
                datasets.append(Dataset.model_validate_json(data))
        return sorted(datasets, key=lambda d: d.created_at, reverse=True)

    async def create_job(self, request: CreateJobRequest) -> TrainingJob:
        """Create a new training job."""
        dataset = await self.get_dataset(request.dataset_id)
        if not dataset:
            raise ValueError(f"Dataset {request.dataset_id} not found")

        config = request.config or TrainingConfig()
        job = TrainingJob(
            user_id=request.user_id,
            dataset_id=request.dataset_id,
            model_type=request.model_type,
            config=config
        )

        await self._save_job(job)

        # Update metrics
        metrics_jobs_total.labels(
            user_id=job.user_id,
            model_type=job.model_type,
            status="created"
        ).inc()

        # Start simulation immediately for this prototype
        job.status = JobStatus.RUNNING
        await self._save_job(job)

        metrics_active_jobs.labels(model_type=job.model_type).inc()

        await self.simulator.start_simulation(job.job_id, config.epochs, self._update_job_metrics)

        logger.info(
            "job_created",
            job_id=job.job_id,
            user_id=job.user_id,
            model_type=job.model_type,
            epochs=config.epochs
        )

        return job

    async def get_job(self, job_id: str) -> Optional[TrainingJob]:
        """Get a job by ID."""
        key = f"{Config.REDIS_JOB_PREFIX}{job_id}"
        data = await self.redis.get(key)
        if data:
            return TrainingJob.model_validate_json(data)
        return None

    async def list_jobs(self) -> List[TrainingJob]:
        """List all jobs."""
        keys = await self.redis.keys(f"{Config.REDIS_JOB_PREFIX}*")
        jobs = []
        for key in keys:
            data = await self.redis.get(key)
            if data:
                jobs.append(TrainingJob.model_validate_json(data))
        return sorted(jobs, key=lambda j: j.created_at, reverse=True)

    async def cancel_job(self, job_id: str) -> bool:
        """Cancel a running job."""
        job = await self.get_job(job_id)
        if not job:
            return False

        if job.status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED]:
            return False

        await self.simulator.cancel_simulation(job_id)

        job.status = JobStatus.CANCELLED
        job.updated_at = datetime.utcnow()
        await self._save_job(job)

        # Update metrics
        metrics_active_jobs.labels(model_type=job.model_type).dec()
        metrics_jobs_total.labels(
            user_id=job.user_id,
            model_type=job.model_type,
            status="cancelled"
        ).inc()

        logger.info("job_cancelled", job_id=job_id)
        return True
    
    # Resume not implemented in simulator for simplicity yet, but stub provided
    async def resume_job(self, job_id: str) -> bool:
        return False

    async def _save_job(self, job: TrainingJob):
        """Save job to Redis."""
        key = f"{Config.REDIS_JOB_PREFIX}{job.job_id}"
        await self.redis.set(key, job.model_dump_json())

    async def _update_job_metrics(self, job_id: str, metrics: TrainingMetrics):
        """Update job with new metrics from simulation."""
        job = await self.get_job(job_id)
        if not job:
            return  # Job might have been deleted

        job.metrics.append(metrics)
        job.current_epoch = metrics.epoch
        job.updated_at = datetime.utcnow()

        # Update Prometheus metrics
        from metrics import (
            metrics_training_loss,
            metrics_training_accuracy,
            metrics_validation_loss,
            metrics_validation_accuracy,
            metrics_simulation_epochs_completed
        )

        metrics_training_loss.labels(job_id=job_id, model_type=job.model_type).set(metrics.loss)
        metrics_training_accuracy.labels(job_id=job_id, model_type=job.model_type).set(metrics.accuracy)
        metrics_validation_loss.labels(job_id=job_id, model_type=job.model_type).set(metrics.val_loss)
        metrics_validation_accuracy.labels(job_id=job_id, model_type=job.model_type).set(metrics.val_accuracy)
        metrics_simulation_epochs_completed.labels(job_id=job_id).inc()

        if metrics.epoch >= job.config.epochs:
            job.status = JobStatus.COMPLETED
            metrics_active_jobs.labels(model_type=job.model_type).dec()
            metrics_jobs_total.labels(
                user_id=job.user_id,
                model_type=job.model_type,
                status="completed"
            ).inc()
            logger.info("job_completed", job_id=job_id, final_loss=metrics.loss, final_accuracy=metrics.accuracy)

        await self._save_job(job)

    async def close(self) -> None:
        """Clean up resources."""
        if self.episodic_memory_client:
            await self.episodic_memory_client.close()
        if self.llm_config_client:
            await self.llm_config_client.close()
        logger.info("training_manager_closed")
