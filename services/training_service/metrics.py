"""
Prometheus Metrics for Training Service

✓ FUNCTIONAL - Comprehensive metrics collection
"""
from prometheus_client import Counter, Histogram, Gauge, Summary


# Request Metrics
metrics_request_count = Counter(
    'training_service_requests_total',
    'Total HTTP requests',
    ['method', 'endpoint', 'status']
)

metrics_request_duration = Histogram(
    'training_service_request_duration_seconds',
    'HTTP request duration',
    ['method', 'endpoint']
)

# Training Job Metrics
metrics_jobs_total = Counter(
    'training_jobs_total',
    'Total training jobs created',
    ['user_id', 'model_type', 'status']
)

metrics_job_duration = Histogram(
    'training_job_duration_seconds',
    'Duration of training jobs from start to completion',
    ['model_type', 'status'],
    buckets=[60, 300, 600, 1800, 3600, 7200, 14400, 28800]  # 1min to 8hrs
)

metrics_active_jobs = Gauge(
    'training_active_jobs',
    'Number of currently running training jobs',
    ['model_type']
)

metrics_job_epochs = Histogram(
    'training_job_epochs_total',
    'Total epochs per training job',
    ['model_type'],
    buckets=[1, 5, 10, 20, 50, 100, 200, 500]
)

# Training Metrics (Loss, Accuracy)
metrics_training_loss = Gauge(
    'training_current_loss',
    'Current training loss',
    ['job_id', 'model_type']
)

metrics_training_accuracy = Gauge(
    'training_current_accuracy',
    'Current training accuracy',
    ['job_id', 'model_type']
)

metrics_validation_loss = Gauge(
    'training_current_val_loss',
    'Current validation loss',
    ['job_id', 'model_type']
)

metrics_validation_accuracy = Gauge(
    'training_current_val_accuracy',
    'Current validation accuracy',
    ['job_id', 'model_type']
)

# Dataset Metrics
metrics_datasets_total = Counter(
    'training_datasets_total',
    'Total datasets registered',
    ['format', 'version']
)

metrics_dataset_size_bytes = Histogram(
    'training_dataset_size_bytes',
    'Size of datasets in bytes',
    ['format'],
    buckets=[1024, 10240, 102400, 1048576, 10485760, 104857600, 1073741824]  # 1KB to 1GB
)

metrics_dataset_examples = Histogram(
    'training_dataset_examples',
    'Number of examples per dataset',
    ['format'],
    buckets=[10, 100, 1000, 10000, 100000, 1000000]
)

# Simulation Metrics (Week 1-7 specific)
metrics_simulation_epochs_completed = Counter(
    'training_simulation_epochs_completed_total',
    'Total epochs completed by simulation',
    ['job_id']
)

metrics_simulation_step_duration = Summary(
    'training_simulation_step_duration_seconds',
    'Time taken per simulation step',
    ['job_id']
)

# Integration Metrics (for mock clients)
metrics_mock_client_calls = Counter(
    'training_mock_client_calls_total',
    'Total mock client calls (Week 1-7)',
    ['client_type', 'method']
)

metrics_integration_errors = Counter(
    'training_integration_errors_total',
    'Total integration errors',
    ['service', 'error_type']
)
