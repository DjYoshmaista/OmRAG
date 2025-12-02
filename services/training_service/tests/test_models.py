"""
Tests for Pydantic models.

✓ FUNCTIONAL - Comprehensive model validation tests
"""
import pytest
from datetime import datetime
from pydantic import ValidationError

from services.training_service.models import (
    JobStatus,
    TrainingMetrics,
    TrainingConfig,
    TrainingJob,
    Dataset,
    CreateJobRequest
)


class TestJobStatus:
    """Tests for JobStatus enum."""

    def test_job_status_values(self):
        """Test job status enum values."""
        assert JobStatus.PENDING == "pending"
        assert JobStatus.RUNNING == "running"
        assert JobStatus.PAUSED == "paused"
        assert JobStatus.COMPLETED == "completed"
        assert JobStatus.FAILED == "failed"
        assert JobStatus.CANCELLED == "cancelled"


class TestTrainingMetrics:
    """Tests for TrainingMetrics model."""

    def test_valid_metrics(self):
        """Test creating valid metrics."""
        metrics = TrainingMetrics(
            epoch=1,
            loss=2.5,
            accuracy=0.75,
            val_loss=2.8,
            val_accuracy=0.72
        )

        assert metrics.epoch == 1
        assert metrics.loss == 2.5
        assert metrics.accuracy == 0.75
        assert metrics.val_loss == 2.8
        assert metrics.val_accuracy == 0.72
        assert isinstance(metrics.timestamp, datetime)

    def test_metrics_defaults(self):
        """Test metrics default timestamp."""
        metrics = TrainingMetrics(
            epoch=5,
            loss=0.5,
            accuracy=0.95,
            val_loss=0.6,
            val_accuracy=0.92
        )

        assert isinstance(metrics.timestamp, datetime)


class TestTrainingConfig:
    """Tests for TrainingConfig model."""

    def test_valid_config(self):
        """Test creating a valid configuration."""
        config = TrainingConfig(
            epochs=20,
            batch_size=64,
            learning_rate=0.0001,
            validation_split=0.3,
            early_stopping_patience=5,
            model_architecture="transformer_large"
        )

        assert config.epochs == 20
        assert config.batch_size == 64
        assert config.learning_rate == 0.0001
        assert config.validation_split == 0.3
        assert config.early_stopping_patience == 5
        assert config.model_architecture == "transformer_large"

    def test_config_defaults(self):
        """Test configuration default values."""
        config = TrainingConfig()

        assert config.epochs == 10
        assert config.batch_size == 32
        assert config.learning_rate == 0.001
        assert config.validation_split == 0.2
        assert config.early_stopping_patience == 3
        assert config.model_architecture == "transformer_base"


class TestTrainingJob:
    """Tests for TrainingJob model."""

    def test_valid_job(self):
        """Test creating a valid job."""
        config = TrainingConfig(epochs=5)
        job = TrainingJob(
            user_id="user123",
            dataset_id="dataset456",
            model_type="transformer",
            config=config
        )

        assert job.user_id == "user123"
        assert job.dataset_id == "dataset456"
        assert job.model_type == "transformer"
        assert job.config.epochs == 5
        assert job.status == JobStatus.PENDING
        assert job.current_epoch == 0
        assert job.metrics == []
        assert isinstance(job.created_at, datetime)
        assert isinstance(job.updated_at, datetime)
        assert job.error_message is None

    def test_job_with_metrics(self):
        """Test job with training metrics."""
        config = TrainingConfig(epochs=2)
        metrics1 = TrainingMetrics(epoch=1, loss=2.0, accuracy=0.7, val_loss=2.2, val_accuracy=0.68)
        metrics2 = TrainingMetrics(epoch=2, loss=1.5, accuracy=0.8, val_loss=1.7, val_accuracy=0.78)

        job = TrainingJob(
            user_id="user123",
            dataset_id="dataset456",
            model_type="lstm",
            config=config,
            status=JobStatus.RUNNING,
            current_epoch=2,
            metrics=[metrics1, metrics2]
        )

        assert len(job.metrics) == 2
        assert job.current_epoch == 2
        assert job.metrics[0].epoch == 1
        assert job.metrics[1].epoch == 2

    def test_job_auto_generated_id(self):
        """Test that job_id is auto-generated."""
        config = TrainingConfig()
        job1 = TrainingJob(
            user_id="user1",
            dataset_id="ds1",
            model_type="transformer",
            config=config
        )
        job2 = TrainingJob(
            user_id="user2",
            dataset_id="ds2",
            model_type="transformer",
            config=config
        )

        assert job1.job_id != job2.job_id
        assert len(job1.job_id) > 0
        assert len(job2.job_id) > 0


class TestDataset:
    """Tests for Dataset model."""

    def test_valid_dataset(self):
        """Test creating a valid dataset."""
        dataset = Dataset(
            name="my_dataset",
            description="Test dataset",
            size_bytes=1048576,
            example_count=10000,
            format="jsonl",
            path="/data/my_dataset.jsonl"
        )

        assert dataset.name == "my_dataset"
        assert dataset.description == "Test dataset"
        assert dataset.size_bytes == 1048576
        assert dataset.example_count == 10000
        assert dataset.format == "jsonl"
        assert dataset.path == "/data/my_dataset.jsonl"
        assert dataset.version == "1.0"
        assert dataset.metadata == {}
        assert isinstance(dataset.created_at, datetime)

    def test_dataset_with_metadata(self):
        """Test dataset with metadata."""
        dataset = Dataset(
            name="meta_dataset",
            size_bytes=2048,
            example_count=100,
            format="csv",
            path="/data/meta.csv",
            version="2.0",
            metadata={"source": "kaggle", "license": "MIT"}
        )

        assert dataset.metadata["source"] == "kaggle"
        assert dataset.metadata["license"] == "MIT"
        assert dataset.version == "2.0"

    def test_dataset_auto_generated_id(self):
        """Test that dataset_id is auto-generated."""
        ds1 = Dataset(
            name="ds1",
            size_bytes=100,
            example_count=10,
            format="txt",
            path="/data/ds1.txt"
        )
        ds2 = Dataset(
            name="ds2",
            size_bytes=200,
            example_count=20,
            format="txt",
            path="/data/ds2.txt"
        )

        assert ds1.dataset_id != ds2.dataset_id
        assert len(ds1.dataset_id) > 0


class TestCreateJobRequest:
    """Tests for CreateJobRequest model."""

    def test_valid_request(self):
        """Test creating a valid job request."""
        config = TrainingConfig(epochs=5)
        request = CreateJobRequest(
            user_id="user789",
            dataset_id="ds123",
            model_type="cnn",
            config=config
        )

        assert request.user_id == "user789"
        assert request.dataset_id == "ds123"
        assert request.model_type == "cnn"
        assert request.config.epochs == 5

    def test_request_without_config(self):
        """Test request without explicit config (should use None, not default)."""
        request = CreateJobRequest(
            user_id="user456",
            dataset_id="ds789",
            model_type="rnn"
        )

        assert request.config is None
