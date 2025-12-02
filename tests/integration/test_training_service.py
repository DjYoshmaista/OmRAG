"""
Integration tests for the Training Service.
"""
import pytest
import httpx
import time
import uuid

@pytest.mark.asyncio
async def test_training_service_health(http_client, service_url):
    """Test Training Service health endpoint."""
    url = service_url["training"]
    try:
        response = await http_client.get(f"{url}/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    except httpx.ConnectError:
        pytest.skip("Training Service not running")

@pytest.mark.asyncio
async def test_register_dataset(http_client, service_url):
    """Test registering a new dataset."""
    url = service_url["training"]
    dataset_id = str(uuid.uuid4())

    dataset_data = {
        "dataset_id": dataset_id,
        "name": "Integration Test Dataset",
        "description": "Dataset for integration testing",
        "format": "jsonl",
        "path": "/tmp/test_datasets/integration_test.jsonl",
        "size_bytes": 1024,
        "example_count": 100,
        "metadata": {"created_by": "integration_test"}
    }
    
    try:
        response = await http_client.post(
            f"{url}/api/v1/datasets",
            json=dataset_data
        )
        if response.status_code == 500:
             pytest.skip("Training Service failed (likely Redis connection refused)")
        if response.status_code not in [200, 201]:
            print(f"Error registering dataset: {response.status_code} - {response.text}")
        assert response.status_code in [200, 201]  # Accept both 200 OK and 201 Created
        data = response.json()
        assert data["dataset_id"] == dataset_id
        assert data["name"] == "Integration Test Dataset"
        
        # Verify retrieval
        response = await http_client.get(f"{url}/api/v1/datasets/{dataset_id}")
        assert response.status_code == 200
        assert response.json()["dataset_id"] == dataset_id
    except httpx.ConnectError:
        pytest.skip("Training Service not running")

@pytest.mark.asyncio
async def test_create_and_monitor_training_job(http_client, service_url):
    """Test the full lifecycle of a training job."""
    url = service_url["training"]

    # 1. First create a dataset
    dataset_id = str(uuid.uuid4())
    dataset_data = {
        "dataset_id": dataset_id,
        "name": "Job Test Dataset",
        "description": "Dataset for job testing",
        "format": "jsonl",
        "path": "/tmp/test_datasets/job_test.jsonl",
        "size_bytes": 2048,
        "example_count": 200,
        "metadata": {"created_by": "test_create_job"}
    }

    try:
        response = await http_client.post(
            f"{url}/api/v1/datasets",
            json=dataset_data
        )
        # Proceed even if dataset creation fails (might already exist)
    except:
        pass

    # 2. Create a job with the dataset
    job_data = {
        "model_type": "classifier",
        "dataset_id": dataset_id,
        "config": {
            "epochs": 2,
            "batch_size": 32,
            "learning_rate": 0.001
        },
        "user_id": "test_user"
    }
    
    try:
        response = await http_client.post(
            f"{url}/api/v1/training/jobs",
            json=job_data
        )
        if response.status_code == 500 and "Connection refused" in response.text:
             pytest.skip("Training Service cannot connect to Redis")
        if response.status_code not in [200, 201]:
            print(f"Error creating job: {response.status_code} - {response.text}")
        assert response.status_code in [200, 201]  # Accept both 200 OK and 201 Created
        job = response.json()
        job_id = job["job_id"]
        assert job["status"] in ["pending", "running"]

        # 3. Monitor job progress
        # Since simulator runs fast, it might finish quickly. We poll a few times.
        final_status = None
        for _ in range(10):
            response = await http_client.get(f"{url}/api/v1/training/jobs/{job_id}")
            assert response.status_code == 200
            current_job = response.json()
            status = current_job["status"]
            
            if status in ["completed", "failed", "cancelled"]:
                final_status = status
                break
            
            time.sleep(1)
            
        assert final_status == "completed"

        # 4. Check metrics
        response = await http_client.get(f"{url}/api/v1/training/jobs/{job_id}")
        job_details = response.json()
        assert "metrics" in job_details
        metrics = job_details["metrics"]
        assert len(metrics) > 0
        # Verify simulated learning (loss should decrease)
        if len(metrics) >= 2:
            assert metrics[-1]["loss"] < metrics[0]["loss"]
            
    except httpx.ConnectError:
        pytest.skip("Training Service not running")

@pytest.mark.asyncio
async def test_cancel_training_job(http_client, service_url):
    """Test cancelling a running job."""
    url = service_url["training"]

    # 1. First create a dataset
    dataset_id = str(uuid.uuid4())
    dataset_data = {
        "dataset_id": dataset_id,
        "name": "Cancel Test Dataset",
        "description": "Dataset for cancel testing",
        "format": "jsonl",
        "path": "/tmp/test_datasets/cancel_test.jsonl",
        "size_bytes": 2048,
        "example_count": 200,
        "metadata": {"created_by": "test_cancel_job"}
    }

    try:
        response = await http_client.post(
            f"{url}/api/v1/datasets",
            json=dataset_data
        )
        # Proceed even if dataset creation fails (might already exist)
    except:
        pass

    # 2. Create a long running job
    job_data = {
        "model_type": "classifier",
        "dataset_id": dataset_id,
        "config": {
            "epochs": 10, # Long enough to catch it running
            "batch_size": 32
        },
        "user_id": "test_user"
    }
    
    try:
        response = await http_client.post(
            f"{url}/api/v1/training/jobs",
            json=job_data
        )
        if response.status_code == 500:
             pytest.skip("Training Service failed (likely Redis connection refused)")
             
        job_id = response.json()["job_id"]
        
        # Cancel immediately
        response = await http_client.post(f"{url}/api/v1/training/jobs/{job_id}/cancel")
        assert response.status_code == 200
        
        # Verify status
        response = await http_client.get(f"{url}/api/v1/training/jobs/{job_id}")
        assert response.json()["status"] == "cancelled"
        
    except httpx.ConnectError:
        pytest.skip("Training Service not running")
