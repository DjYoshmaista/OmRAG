"""
Tests for FastAPI HTTP endpoints.

✓ FUNCTIONAL - Complete API endpoint tests
"""
import pytest
from fastapi.testclient import TestClient


def test_health_check(app_client):
    """Test health check endpoint."""
    response = app_client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["healthy", "degraded"]
    assert data["service"] == "training-service"
    assert "redis" in data["dependencies"]


def test_metrics_endpoint(app_client):
    """Test Prometheus metrics endpoint."""
    response = app_client.get("/metrics")
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/plain; version=0.0.4; charset=utf-8"


def test_create_dataset(app_client, sample_dataset):
    """Test creating a dataset via API."""
    response = app_client.post("/api/v1/datasets", json=sample_dataset.model_dump())
    assert response.status_code == 201

    data = response.json()
    assert data["name"] == sample_dataset.name
    assert data["format"] == sample_dataset.format
    assert data["example_count"] == sample_dataset.example_count


def test_list_datasets(app_client, sample_dataset, large_dataset):
    """Test listing datasets via API."""
    # Create datasets
    app_client.post("/api/v1/datasets", json=sample_dataset.model_dump())
    app_client.post("/api/v1/datasets", json=large_dataset.model_dump())

    # List datasets
    response = app_client.get("/api/v1/datasets")
    assert response.status_code == 200

    data = response.json()
    assert len(data) >= 2
    names = [ds["name"] for ds in data]
    assert sample_dataset.name in names
    assert large_dataset.name in names


def test_get_dataset(app_client, sample_dataset):
    """Test getting a specific dataset via API."""
    # Create dataset
    create_response = app_client.post("/api/v1/datasets", json=sample_dataset.model_dump())
    dataset_id = create_response.json()["dataset_id"]

    # Get dataset
    response = app_client.get(f"/api/v1/datasets/{dataset_id}")
    assert response.status_code == 200

    data = response.json()
    assert data["dataset_id"] == dataset_id
    assert data["name"] == sample_dataset.name


def test_get_nonexistent_dataset(app_client):
    """Test getting a non-existent dataset."""
    response = app_client.get("/api/v1/datasets/nonexistent_id")
    assert response.status_code == 404


def test_create_job(app_client, sample_dataset, sample_create_job_request):
    """Test creating a training job via API."""
    # Create dataset first
    app_client.post("/api/v1/datasets", json=sample_dataset.model_dump())

    # Create job
    response = app_client.post("/api/v1/training/jobs", json=sample_create_job_request.model_dump())
    assert response.status_code == 201

    data = response.json()
    assert data["user_id"] == sample_create_job_request.user_id
    assert data["dataset_id"] == sample_create_job_request.dataset_id
    assert data["model_type"] == sample_create_job_request.model_type
    assert data["status"] in ["pending", "running"]


def test_create_job_without_dataset(app_client, sample_create_job_request):
    """Test creating a job without dataset (should fail)."""
    response = app_client.post("/api/v1/training/jobs", json=sample_create_job_request.model_dump())
    assert response.status_code == 404


def test_list_jobs(app_client, sample_dataset, sample_create_job_request, minimal_job_request):
    """Test listing training jobs via API."""
    # Create datasets
    app_client.post("/api/v1/datasets", json=sample_dataset.model_dump())

    minimal_dataset = sample_dataset.model_copy()
    minimal_dataset.dataset_id = minimal_job_request.dataset_id
    app_client.post("/api/v1/datasets", json=minimal_dataset.model_dump())

    # Create jobs
    job1_response = app_client.post("/api/v1/training/jobs", json=sample_create_job_request.model_dump())
    job2_response = app_client.post("/api/v1/training/jobs", json=minimal_job_request.model_dump())

    job1_id = job1_response.json()["job_id"]
    job2_id = job2_response.json()["job_id"]

    # List jobs
    response = app_client.get("/api/v1/training/jobs")
    assert response.status_code == 200

    data = response.json()
    assert len(data) >= 2

    job_ids = [job["job_id"] for job in data]
    assert job1_id in job_ids
    assert job2_id in job_ids


def test_get_job(app_client, sample_dataset, sample_create_job_request):
    """Test getting a specific job via API."""
    # Create dataset and job
    app_client.post("/api/v1/datasets", json=sample_dataset.model_dump())
    create_response = app_client.post("/api/v1/training/jobs", json=sample_create_job_request.model_dump())
    job_id = create_response.json()["job_id"]

    # Get job
    response = app_client.get(f"/api/v1/training/jobs/{job_id}")
    assert response.status_code == 200

    data = response.json()
    assert data["job_id"] == job_id
    assert data["user_id"] == sample_create_job_request.user_id


def test_get_nonexistent_job(app_client):
    """Test getting a non-existent job."""
    response = app_client.get("/api/v1/training/jobs/nonexistent_id")
    assert response.status_code == 404


def test_cancel_job(app_client, sample_dataset, sample_create_job_request):
    """Test cancelling a job via API."""
    import time

    # Create dataset and job
    app_client.post("/api/v1/datasets", json=sample_dataset.model_dump())
    create_response = app_client.post("/api/v1/training/jobs", json=sample_create_job_request.model_dump())
    job_id = create_response.json()["job_id"]

    # Wait a bit to ensure job is running
    time.sleep(0.5)

    # Cancel job
    response = app_client.post(f"/api/v1/training/jobs/{job_id}/cancel")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "cancelled"
    assert data["job_id"] == job_id

    # Verify job is cancelled
    get_response = app_client.get(f"/api/v1/training/jobs/{job_id}")
    job_data = get_response.json()
    assert job_data["status"] == "cancelled"


def test_resume_job_not_implemented(app_client):
    """Test resume endpoint returns 501 Not Implemented."""
    response = app_client.post("/api/v1/training/jobs/some_id/resume")
    assert response.status_code == 501


def test_complete_workflow(app_client, sample_dataset, sample_create_job_request):
    """Test complete workflow: create dataset → create job → get job → list jobs → cancel."""
    # 1. Create dataset
    ds_response = app_client.post("/api/v1/datasets", json=sample_dataset.model_dump())
    assert ds_response.status_code == 201
    dataset_id = ds_response.json()["dataset_id"]

    # 2. Create job
    job_response = app_client.post("/api/v1/training/jobs", json=sample_create_job_request.model_dump())
    assert job_response.status_code == 201
    job_id = job_response.json()["job_id"]

    # 3. Get job
    get_response = app_client.get(f"/api/v1/training/jobs/{job_id}")
    assert get_response.status_code == 200
    assert get_response.json()["job_id"] == job_id

    # 4. List jobs
    list_response = app_client.get("/api/v1/training/jobs")
    assert list_response.status_code == 200
    assert any(j["job_id"] == job_id for j in list_response.json())

    # 5. Cancel job
    import time
    time.sleep(0.5)
    cancel_response = app_client.post(f"/api/v1/training/jobs/{job_id}/cancel")
    assert cancel_response.status_code == 200
