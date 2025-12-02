"""
Training Service - Model training jobs and dataset management.

✓ FUNCTIONAL - Complete FastAPI HTTP server with 9 endpoints

Port: 8015
Tier: Intelligence
"""
import structlog
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI, HTTPException, Depends, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
import redis.asyncio as aioredis
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

from conf import confClass as Config
from models import (
    CreateJobRequest,
    Dataset,
    JobStatus,
    TrainingJob,
)
from training_manager import TrainingManager
from metrics import (
    metrics_active_jobs,
    metrics_datasets_total,
    metrics_jobs_total,
    metrics_request_count,
    metrics_request_duration,
)

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger(__name__)

# Global state
redis_client: aioredis.Redis = None
training_manager: TrainingManager = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle."""
    global redis_client, training_manager

    logger.info(
        "service_starting",
        service=Config.SERVICE_NAME,
        version=Config.SERVICE_VERSION,
        port=Config.PORT
    )

    # Initialize Redis
    redis_client = aioredis.from_url(
        Config.get_redis_url(),
        max_connections=Config.REDIS_MAX_CONNECTIONS,
        decode_responses=True
    )

    # Initialize Training Manager
    training_manager = TrainingManager(redis_client)

    logger.info("service_ready", port=Config.PORT)

    yield

    # Cleanup
    logger.info("service_shutting_down")
    if training_manager:
        await training_manager.close()
    if redis_client:
        await redis_client.close()
    logger.info("service_stopped")


# Create FastAPI app
app = FastAPI(
    title="Training Service",
    description="Model training jobs and dataset management",
    version=Config.SERVICE_VERSION,
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_training_manager() -> TrainingManager:
    """Dependency to get training manager."""
    if training_manager is None:
        raise HTTPException(status_code=503, detail="Service not ready")
    return training_manager


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Check Redis connection
        redis_status = "healthy"
        try:
            await redis_client.ping()
        except Exception as e:
            redis_status = f"unhealthy: {str(e)}"

        overall_status = "healthy" if redis_status == "healthy" else "degraded"

        return {
            "status": overall_status,
            "service": Config.SERVICE_NAME,
            "version": Config.SERVICE_VERSION,
            "dependencies": {"redis": redis_status}
        }

    except Exception as e:
        logger.error("health_check_failed", error=str(e))
        return {
            "status": "unhealthy",
            "service": Config.SERVICE_NAME,
            "version": Config.SERVICE_VERSION,
            "dependencies": {"redis": "unknown"}
        }


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    if not Config.ENABLE_METRICS:
        raise HTTPException(status_code=404, detail="Metrics disabled")

    # Update gauge metrics
    try:
        jobs = await training_manager.list_jobs()
        active_count_by_type = {}
        for job in jobs:
            if job.status == JobStatus.RUNNING:
                active_count_by_type[job.model_type] = active_count_by_type.get(job.model_type, 0) + 1

        # Reset and set active jobs
        for model_type, count in active_count_by_type.items():
            metrics_active_jobs.labels(model_type=model_type).set(count)

    except Exception as e:
        logger.warning("metrics_update_failed", error=str(e))

    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


# ===== Job Endpoints =====

@app.post("/api/v1/training/jobs", response_model=TrainingJob, status_code=status.HTTP_201_CREATED)
async def create_job(
    request: CreateJobRequest,
    manager: TrainingManager = Depends(get_training_manager)
) -> TrainingJob:
    """
    Create a new training job.

    Args:
        request: Job creation request with user_id, dataset_id, model_type, config

    Returns:
        Created training job with job_id and status
    """
    try:
        logger.info(
            "creating_job",
            user_id=request.user_id,
            dataset_id=request.dataset_id,
            model_type=request.model_type
        )

        with metrics_request_duration.labels(method="POST", endpoint="/api/v1/training/jobs").time():
            job = await manager.create_job(request)

        metrics_request_count.labels(
            method="POST",
            endpoint="/api/v1/training/jobs",
            status="success"
        ).inc()

        return job

    except ValueError as e:
        logger.error("job_creation_failed_validation", error=str(e))
        metrics_request_count.labels(
            method="POST",
            endpoint="/api/v1/training/jobs",
            status="error"
        ).inc()
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error("job_creation_failed", error=str(e))
        metrics_request_count.labels(
            method="POST",
            endpoint="/api/v1/training/jobs",
            status="error"
        ).inc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/training/jobs", response_model=List[TrainingJob])
async def list_jobs(manager: TrainingManager = Depends(get_training_manager)) -> List[TrainingJob]:
    """
    List all training jobs.

    Returns:
        List of all training jobs, sorted by creation time (newest first)
    """
    try:
        logger.debug("listing_jobs")
        jobs = await manager.list_jobs()

        metrics_request_count.labels(
            method="GET",
            endpoint="/api/v1/training/jobs",
            status="success"
        ).inc()

        return jobs

    except Exception as e:
        logger.error("list_jobs_failed", error=str(e))
        metrics_request_count.labels(
            method="GET",
            endpoint="/api/v1/training/jobs",
            status="error"
        ).inc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/training/jobs/{job_id}", response_model=TrainingJob)
async def get_job(
    job_id: str,
    manager: TrainingManager = Depends(get_training_manager)
) -> TrainingJob:
    """
    Get a specific training job by ID.

    Args:
        job_id: Job identifier

    Returns:
        Training job with all metrics
    """
    try:
        logger.debug("getting_job", job_id=job_id)
        job = await manager.get_job(job_id)

        if not job:
            raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

        metrics_request_count.labels(
            method="GET",
            endpoint="/api/v1/training/jobs/{job_id}",
            status="success"
        ).inc()

        return job

    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_job_failed", job_id=job_id, error=str(e))
        metrics_request_count.labels(
            method="GET",
            endpoint="/api/v1/training/jobs/{job_id}",
            status="error"
        ).inc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/training/jobs/{job_id}/cancel", status_code=status.HTTP_200_OK)
async def cancel_job(
    job_id: str,
    manager: TrainingManager = Depends(get_training_manager)
):
    """
    Cancel a running training job.

    Args:
        job_id: Job identifier

    Returns:
        Success message with job_id
    """
    try:
        logger.info("cancelling_job", job_id=job_id)
        success = await manager.cancel_job(job_id)

        if not success:
            raise HTTPException(
                status_code=400,
                detail="Could not cancel job (might be completed or not found)"
            )

        metrics_request_count.labels(
            method="POST",
            endpoint="/api/v1/training/jobs/{job_id}/cancel",
            status="success"
        ).inc()

        return {"status": "cancelled", "job_id": job_id}

    except HTTPException:
        raise
    except Exception as e:
        logger.error("cancel_job_failed", job_id=job_id, error=str(e))
        metrics_request_count.labels(
            method="POST",
            endpoint="/api/v1/training/jobs/{job_id}/cancel",
            status="error"
        ).inc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/training/jobs/{job_id}/resume", status_code=status.HTTP_501_NOT_IMPLEMENTED)
async def resume_job(job_id: str):
    """
    Resume a paused training job.

    ⚠️ NOT IMPLEMENTED: Resume functionality not available in Week 1-7 prototype.
    Will be implemented with real training infrastructure in Week 8+.
    """
    raise HTTPException(
        status_code=501,
        detail="Resume functionality not implemented in prototype (Week 1-7)"
    )


# ===== Dataset Endpoints =====

@app.post("/api/v1/datasets", response_model=Dataset, status_code=status.HTTP_201_CREATED)
async def create_dataset(
    dataset: Dataset,
    manager: TrainingManager = Depends(get_training_manager)
) -> Dataset:
    """
    Register a new dataset.

    Args:
        dataset: Dataset metadata and information

    Returns:
        Created dataset with dataset_id
    """
    try:
        logger.info("creating_dataset", name=dataset.name, format=dataset.format)
        created = await manager.create_dataset(dataset)

        metrics_request_count.labels(
            method="POST",
            endpoint="/api/v1/datasets",
            status="success"
        ).inc()

        return created

    except Exception as e:
        logger.error("create_dataset_failed", error=str(e))
        metrics_request_count.labels(
            method="POST",
            endpoint="/api/v1/datasets",
            status="error"
        ).inc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/datasets", response_model=List[Dataset])
async def list_datasets(manager: TrainingManager = Depends(get_training_manager)) -> List[Dataset]:
    """
    List all datasets.

    Returns:
        List of all datasets, sorted by creation time (newest first)
    """
    try:
        logger.debug("listing_datasets")
        datasets = await manager.list_datasets()

        metrics_request_count.labels(
            method="GET",
            endpoint="/api/v1/datasets",
            status="success"
        ).inc()

        return datasets

    except Exception as e:
        logger.error("list_datasets_failed", error=str(e))
        metrics_request_count.labels(
            method="GET",
            endpoint="/api/v1/datasets",
            status="error"
        ).inc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/datasets/{dataset_id}", response_model=Dataset)
async def get_dataset(
    dataset_id: str,
    manager: TrainingManager = Depends(get_training_manager)
) -> Dataset:
    """
    Get a specific dataset by ID.

    Args:
        dataset_id: Dataset identifier

    Returns:
        Dataset metadata and information
    """
    try:
        logger.debug("getting_dataset", dataset_id=dataset_id)
        dataset = await manager.get_dataset(dataset_id)

        if not dataset:
            raise HTTPException(status_code=404, detail=f"Dataset not found: {dataset_id}")

        metrics_request_count.labels(
            method="GET",
            endpoint="/api/v1/datasets/{dataset_id}",
            status="success"
        ).inc()

        return dataset

    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_dataset_failed", dataset_id=dataset_id, error=str(e))
        metrics_request_count.labels(
            method="GET",
            endpoint="/api/v1/datasets/{dataset_id}",
            status="error"
        ).inc()
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=Config.HOST,
        port=Config.PORT,
        log_level=Config.LOG_LEVEL.lower(),
        reload=False
    )
