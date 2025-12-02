# Training Service

The Training Service manages model training jobs and dataset registration for the O-RAG system. It provides a complete API for creating, monitoring, and managing training workflows with simulated execution (Week 1-7) that will be replaced with real GPU-based training in Week 8+.

**Status**: ✅ Week 2 Complete - Fixed and Enhanced
**Port**: 8015
**Tier**: Intelligence
**Dependencies**: Redis (DB 7), LLM Config Service (8014), Episodic Memory Service (8004)

---

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [API Endpoints](#api-endpoints)
- [Data Models](#data-models)
- [Configuration](#configuration)
- [Development](#development)
- [Testing](#testing)
- [Monitoring](#monitoring)
- [Integration](#integration)
- [Future Work](#future-work)

---

## ✨ Features

### Core Functionality
- **Training Job Management**: Create, list, monitor, and cancel training jobs
- **Dataset Management**: Register and track datasets with metadata
- **Realistic Simulation**: Loss decay, accuracy improvement, validation metrics
- **Status Tracking**: PENDING → RUNNING → COMPLETED/FAILED/CANCELLED
- **Metrics Collection**: Per-epoch training and validation metrics
- **Background Processing**: Async simulation with cancellation support

### Integration (Mock in Week 1-7, Real in Week 8+)
- **LLM Config Service**: Fetch user's LLM configuration for training
- **Episodic Memory Service**: Retrieve training examples from episodes

### Monitoring
- **Prometheus Metrics**: Job counts, durations, active jobs, dataset sizes
- **Structured Logging**: JSON logs with structlog
- **Health Checks**: Redis connection monitoring

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│           Training Service (8015)                │
├─────────────────────────────────────────────────┤
│                                                  │
│  ┌──────────────┐      ┌──────────────────┐    │
│  │   FastAPI    │─────▶│ TrainingManager  │    │
│  │   HTTP API   │      │  Business Logic  │    │
│  └──────────────┘      └──────────────────┘    │
│                               │                 │
│                               ▼                 │
│                        ┌────────────┐           │
│                        │   Redis    │           │
│                        │   DB 7     │           │
│                        └────────────┘           │
│                                                  │
│  ┌──────────────────────────────────────────┐  │
│  │      TrainingSimulator (Week 1-7)        │  │
│  │  • Realistic metric progression          │  │
│  │  • Loss decay & accuracy improvement     │  │
│  │  • Async background tasks                │  │
│  └──────────────────────────────────────────┘  │
│                                                  │
│  ┌─────────────── Mock Clients ──────────────┐ │
│  │ ⚠ Week 1-7: Placeholder implementations   │ │
│  │ ✓ Week 8+: Real HTTP clients with httpx  │ │
│  │                                            │ │
│  │ • MockLLMConfigClient → LLM Config (8014) │ │
│  │ • MockEpisodicMemoryClient → Episodic(8004)│ │
│  └─────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────┘
```

---

## 🌐 API Endpoints

### Health & Monitoring

#### `GET /health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "training-service",
  "version": "1.0.0",
  "dependencies": {
    "redis": "healthy"
  }
}
```

#### `GET /metrics`
Prometheus metrics endpoint.

---

### Job Management

#### `POST /api/v1/training/jobs`
Create a new training job.

**Request Body:**
```json
{
  "user_id": "user123",
  "dataset_id": "dataset_abc",
  "model_type": "transformer",
  "config": {
    "epochs": 10,
    "batch_size": 32,
    "learning_rate": 0.001,
    "validation_split": 0.2,
    "early_stopping_patience": 3,
    "model_architecture": "transformer_base"
  }
}
```

**Response (201):**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user123",
  "dataset_id": "dataset_abc",
  "model_type": "transformer",
  "config": { "epochs": 10, ... },
  "status": "running",
  "current_epoch": 0,
  "metrics": [],
  "created_at": "2025-11-25T10:00:00Z",
  "updated_at": "2025-11-25T10:00:00Z",
  "error_message": null
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:8015/api/v1/training/jobs \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "dataset_id": "dataset_abc",
    "model_type": "transformer"
  }'
```

---

#### `GET /api/v1/training/jobs`
List all training jobs (sorted by creation time, newest first).

**Response (200):**
```json
[
  {
    "job_id": "550e8400-...",
    "user_id": "user123",
    "status": "running",
    "current_epoch": 5,
    ...
  },
  ...
]
```

---

#### `GET /api/v1/training/jobs/{job_id}`
Get a specific training job with all metrics.

**Response (200):**
```json
{
  "job_id": "550e8400-...",
  "status": "running",
  "current_epoch": 5,
  "metrics": [
    {
      "epoch": 1,
      "loss": 2.3,
      "accuracy": 0.45,
      "val_loss": 2.5,
      "val_accuracy": 0.42,
      "timestamp": "2025-11-25T10:01:00Z"
    },
    ...
  ],
  ...
}
```

---

#### `POST /api/v1/training/jobs/{job_id}/cancel`
Cancel a running training job.

**Response (200):**
```json
{
  "status": "cancelled",
  "job_id": "550e8400-..."
}
```

---

#### `POST /api/v1/training/jobs/{job_id}/resume`
Resume a paused training job.

**Response (501):** Not implemented in Week 1-7 prototype. Will be available in Week 8+ with real training infrastructure.

---

### Dataset Management

#### `POST /api/v1/datasets`
Register a new dataset.

**Request Body:**
```json
{
  "name": "my_training_data",
  "description": "Dataset for model fine-tuning",
  "size_bytes": 1073741824,
  "example_count": 100000,
  "format": "jsonl",
  "path": "/data/training/my_data.jsonl",
  "version": "1.0",
  "metadata": {
    "source": "production_logs",
    "date_range": "2025-01-01 to 2025-11-01"
  }
}
```

**Response (201):**
```json
{
  "dataset_id": "ds_123abc",
  "name": "my_training_data",
  "created_at": "2025-11-25T10:00:00Z",
  ...
}
```

---

#### `GET /api/v1/datasets`
List all datasets (sorted by creation time, newest first).

---

#### `GET /api/v1/datasets/{dataset_id}`
Get a specific dataset by ID.

---

## 📊 Data Models

### TrainingJob
```python
{
  "job_id": str,              # Auto-generated UUID
  "user_id": str,             # User identifier
  "dataset_id": str,          # Dataset reference
  "model_type": str,          # Model architecture type
  "config": TrainingConfig,   # Training parameters
  "status": JobStatus,        # PENDING/RUNNING/COMPLETED/FAILED/CANCELLED
  "current_epoch": int,       # Current training epoch
  "metrics": [TrainingMetrics],  # Per-epoch metrics
  "created_at": datetime,
  "updated_at": datetime,
  "error_message": str | null
}
```

### TrainingConfig
```python
{
  "epochs": int = 10,
  "batch_size": int = 32,
  "learning_rate": float = 0.001,
  "validation_split": float = 0.2,
  "early_stopping_patience": int = 3,
  "model_architecture": str = "transformer_base"
}
```

### TrainingMetrics
```python
{
  "epoch": int,
  "loss": float,
  "accuracy": float,
  "val_loss": float,
  "val_accuracy": float,
  "timestamp": datetime
}
```

### Dataset
```python
{
  "dataset_id": str,          # Auto-generated UUID
  "name": str,
  "description": str | null,
  "size_bytes": int,
  "example_count": int,
  "format": str,              # jsonl, csv, parquet, etc.
  "version": str = "1.0",
  "metadata": dict,
  "created_at": datetime,
  "path": str                 # Storage path (mocked for now)
}
```

---

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `PORT` | HTTP server port | `8015` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `REDIS_HOST` | Redis hostname | `localhost` |
| `REDIS_PORT` | Redis port | `6379` |
| `REDIS_DB_TRAINING` | Redis DB index | `7` |
| `REDIS_PASSWORD` | Redis password | `""` |
| `MAX_CONCURRENT_JOBS` | Max concurrent training jobs | `5` |
| `ENABLE_SIMULATION` | Enable simulation (Week 1-7) | `true` |
| `SIMULATION_MIN_DELAY_SECONDS` | Min delay per epoch | `1.0` |
| `SIMULATION_MAX_DELAY_SECONDS` | Max delay per epoch | `3.0` |
| `ENABLE_MOCK_CLIENTS` | Use mock integration clients | `true` |
| `LLM_CONFIG_SERVICE_URL` | LLM Config Service URL | `http://llm-config-service:8014` |
| `EPISODIC_MEMORY_SERVICE_URL` | Episodic Memory Service URL | `http://episodic-memory-service:8004` |
| `ENABLE_METRICS` | Enable Prometheus metrics | `true` |

### Redis Key Structure

- **Jobs**: `training:job:{job_id}`
- **Datasets**: `training:dataset:{dataset_id}`
- **Metrics**: `training:metrics:{job_id}:{epoch}`

---

## 🔧 Development

### Running Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export REDIS_HOST=localhost
export REDIS_DB_TRAINING=7

# Run the service
python -m main
```

### Docker Build

```bash
# Build image
docker build -t orag-training-service -f services/training_service/Dockerfile .

# Run container
docker run -p 8015:8015 \
  -e REDIS_HOST=redis \
  -e REDIS_DB_TRAINING=7 \
  orag-training-service
```

---

## 🧪 Testing

### Run Tests

```bash
# Run all tests
pytest services/training_service/tests/

# Run with coverage
pytest services/training_service/tests/ --cov=services/training_service --cov-report=html

# Run specific test file
pytest services/training_service/tests/test_models.py
pytest services/training_service/tests/test_training_manager.py
pytest services/training_service/tests/test_main.py
```

### Test Structure

- **test_models.py**: Pydantic model validation tests (80+ tests)
- **test_training_manager.py**: Business logic tests with Redis (15+ tests)
- **test_main.py**: API endpoint integration tests (20+ tests)
- **conftest.py**: Shared fixtures and test infrastructure

### Test Coverage Target
**Goal**: 80%+ coverage across all modules

---

## 📈 Monitoring

### Prometheus Metrics

```python
# Request Metrics
training_service_requests_total{method, endpoint, status}
training_service_request_duration_seconds{method, endpoint}

# Job Metrics
training_jobs_total{user_id, model_type, status}
training_job_duration_seconds{model_type, status}
training_active_jobs{model_type}
training_job_epochs_total{model_type}

# Training Metrics
training_current_loss{job_id, model_type}
training_current_accuracy{job_id, model_type}
training_current_val_loss{job_id, model_type}
training_current_val_accuracy{job_id, model_type}

# Dataset Metrics
training_datasets_total{format, version}
training_dataset_size_bytes{format}
training_dataset_examples{format}

# Simulation Metrics (Week 1-7)
training_simulation_epochs_completed_total{job_id}
training_simulation_step_duration_seconds{job_id}

# Integration Metrics
training_mock_client_calls_total{client_type, method}
training_integration_errors_total{service, error_type}
```

### Example Queries

```promql
# Active training jobs
training_active_jobs

# Average job duration by model type
rate(training_job_duration_seconds_sum[5m]) / rate(training_job_duration_seconds_count[5m])

# Job success rate
sum(rate(training_jobs_total{status="completed"}[5m])) /
sum(rate(training_jobs_total[5m]))

# Current training accuracy for specific job
training_current_accuracy{job_id="550e8400-..."}
```

---

## 🔗 Integration

### Mock Clients (Week 1-7)

All integrations use **mock clients** with clear ⚠ MOCK warnings:

- **MockLLMConfigClient**: Simulates fetching LLM config from LLM Config Service
- **MockEpisodicMemoryClient**: Simulates fetching training examples from episodes

### Real Implementation (Week 8+)

In Week 8, mock clients will be replaced with real HTTP implementations:

```python
# Week 8+: Real LLM Config Client
class LLMConfigClient:
    async def get_config(self, user_id: str) -> Dict[str, Any]:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/api/v1/llm/config",
                params={"user_id": user_id}
            )
            return response.json()
```

### Integration Points

1. **LLM Config Service** (Port 8014):
   - Fetch user's LLM configuration before training
   - Get model parameters for training

2. **Episodic Memory Service** (Port 8004):
   - Retrieve training examples from stored episodes
   - Filter by reward threshold and time range

---

## 🚀 Future Work

### Week 8+ (Real Training Infrastructure)

- [ ] Replace TrainingSimulator with real PyTorch/TensorFlow training loops
- [ ] GPU resource management and allocation
- [ ] Distributed training support (multi-GPU, multi-node)
- [ ] Replace MockLLMConfigClient with real HTTP client
- [ ] Replace MockEpisodicMemoryClient with real HTTP client
- [ ] Implement resume functionality for paused jobs
- [ ] Add checkpoint management and model versioning
- [ ] Integrate with model registry for trained model storage

### Additional Features

- [ ] Hyperparameter tuning with Optuna/Ray Tune
- [ ] Training progress streaming (WebSocket)
- [ ] Automatic learning rate scheduling
- [ ] Early stopping based on validation metrics
- [ ] Training job priority queue
- [ ] Resource usage tracking (GPU memory, CPU, disk I/O)
- [ ] Model export to ONNX/TorchScript

---

## 📚 Additional Resources

- **Main Documentation**: `/documentation/COMPREHENSIVE_REFERENCE.md`
- **Architecture**: `/documentation/ARCHITECTURE.md`
- **Development Roadmap**: `/documentation/DEVELOPMENT_ROADMAP.md`
- **Monitoring Guide**: `/documentation/MONITORING_GUIDE.md`

---

**Version**: 1.0.0
**Last Updated**: 2025-11-25
**Maintainer**: O-RAG Development Team
