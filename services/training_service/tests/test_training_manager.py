"""
Tests for TrainingManager business logic.

✓ FUNCTIONAL - Comprehensive manager tests with Redis
"""
import pytest
import asyncio
from services.training_service.models import JobStatus


@pytest.mark.asyncio
async def test_create_and_get_dataset(training_manager, sample_dataset):
    """Test creating and retrieving a dataset."""
    created = await training_manager.create_dataset(sample_dataset)

    assert created.dataset_id == sample_dataset.dataset_id
    assert created.name == sample_dataset.name

    retrieved = await training_manager.get_dataset(sample_dataset.dataset_id)
    assert retrieved is not None
    assert retrieved.dataset_id == created.dataset_id
    assert retrieved.name == sample_dataset.name


@pytest.mark.asyncio
async def test_list_datasets(training_manager, sample_dataset, large_dataset):
    """Test listing multiple datasets."""
    await training_manager.create_dataset(sample_dataset)
    await training_manager.create_dataset(large_dataset)

    datasets = await training_manager.list_datasets()
    assert len(datasets) >= 2

    names = [ds.name for ds in datasets]
    assert sample_dataset.name in names
    assert large_dataset.name in names


@pytest.mark.asyncio
async def test_get_nonexistent_dataset(training_manager):
    """Test getting a non-existent dataset."""
    result = await training_manager.get_dataset("nonexistent_id")
    assert result is None


@pytest.mark.asyncio
async def test_create_job(training_manager, sample_dataset, sample_create_job_request):
    """Test creating a training job."""
    # Create dataset first
    await training_manager.create_dataset(sample_dataset)

    # Allow some time for async simulation to start
    job = await training_manager.create_job(sample_create_job_request)

    assert job.job_id is not None
    assert job.user_id == sample_create_job_request.user_id
    assert job.dataset_id == sample_create_job_request.dataset_id
    assert job.model_type == sample_create_job_request.model_type
    assert job.status in [JobStatus.PENDING, JobStatus.RUNNING]


@pytest.mark.asyncio
async def test_create_job_without_dataset(training_manager, sample_create_job_request):
    """Test creating a job without a dataset (should fail)."""
    with pytest.raises(ValueError, match="not found"):
        await training_manager.create_job(sample_create_job_request)


@pytest.mark.asyncio
async def test_get_job(training_manager, sample_dataset, sample_create_job_request):
    """Test getting a job by ID."""
    await training_manager.create_dataset(sample_dataset)
    created_job = await training_manager.create_job(sample_create_job_request)

    retrieved_job = await training_manager.get_job(created_job.job_id)
    assert retrieved_job is not None
    assert retrieved_job.job_id == created_job.job_id
    assert retrieved_job.user_id == created_job.user_id


@pytest.mark.asyncio
async def test_list_jobs(training_manager, sample_dataset, sample_create_job_request, minimal_job_request):
    """Test listing multiple jobs."""
    await training_manager.create_dataset(sample_dataset)

    # Create dataset for minimal request
    minimal_dataset = sample_dataset.model_copy()
    minimal_dataset.dataset_id = minimal_job_request.dataset_id
    await training_manager.create_dataset(minimal_dataset)

    job1 = await training_manager.create_job(sample_create_job_request)
    job2 = await training_manager.create_job(minimal_job_request)

    jobs = await training_manager.list_jobs()
    assert len(jobs) >= 2

    job_ids = [j.job_id for j in jobs]
    assert job1.job_id in job_ids
    assert job2.job_id in job_ids


@pytest.mark.asyncio
async def test_cancel_job(training_manager, sample_dataset, sample_create_job_request):
    """Test cancelling a running job."""
    await training_manager.create_dataset(sample_dataset)
    job = await training_manager.create_job(sample_create_job_request)

    # Wait a bit to ensure job is running
    await asyncio.sleep(0.5)

    success = await training_manager.cancel_job(job.job_id)
    assert success is True

    # Verify job status changed
    cancelled_job = await training_manager.get_job(job.job_id)
    assert cancelled_job.status == JobStatus.CANCELLED


@pytest.mark.asyncio
async def test_cancel_nonexistent_job(training_manager):
    """Test cancelling a non-existent job."""
    success = await training_manager.cancel_job("nonexistent_job_id")
    assert success is False


@pytest.mark.asyncio
async def test_job_metrics_update(training_manager, sample_dataset, sample_create_job_request):
    """Test that job metrics are updated during simulation."""
    # Use very short epoch config
    sample_create_job_request.config.epochs = 2
    await training_manager.create_dataset(sample_dataset)

    job = await training_manager.create_job(sample_create_job_request)

    # Wait for at least one epoch to complete
    await asyncio.sleep(3)

    updated_job = await training_manager.get_job(job.job_id)
    assert len(updated_job.metrics) >= 1

    # Verify metrics structure
    if len(updated_job.metrics) > 0:
        metric = updated_job.metrics[0]
        assert metric.epoch >= 1
        assert metric.loss > 0
        assert 0 <= metric.accuracy <= 1
