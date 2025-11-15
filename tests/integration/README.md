# Integration Tests

Integration tests for Omega-RAG service-to-service communication.

## Overview

These tests verify that services can communicate correctly and that the complete memory workflow functions as expected.

## Test Coverage

### Memory Workflow Tests (`test_memory_workflow.py`)

- **Working Memory Operations**: Set, get, delete, TTL management
- **Episodic Memory**: Episode storage, retrieval, similarity search
- **Semantic Memory**: Principle storage, retrieval, search
- **Caching Service**: Basic operations, batch operations
- **Memory Manager**: State updates, action prediction
- **End-to-End Workflow**: Complete memory lifecycle test
- **Health Checks**: Verify all services are responsive

### Caching Integration Tests (`test_caching_integration.py`)

- **Embedding Caching**: Cache embedding results
- **Search Result Caching**: Cache vector search results
- **Cache Warming**: Batch cache population
- **Hot Key Detection**: Identify frequently accessed keys
- **Compression**: Large value compression/decompression
- **TTL Behavior**: Time-based expiration
- **L1-Only Mode**: In-memory only caching
- **Statistics**: Metrics and hit rate tracking

## Prerequisites

### Required Services

All integration tests require the following services to be running:

1. **Working Memory Service** (port 8003)
2. **Episodic Memory Service** (port 8004)
3. **Semantic Memory Service** (port 8005)
4. **Caching Service** (port 8006)
5. **Memory Manager Service** (port 8007)

### Infrastructure Dependencies

- **Redis** (port 6379) - Required for caching and working memory
- **Milvus** (port 19530) - Required for episodic and semantic memory

## Running Tests

### Quick Start with Docker Compose

```bash
# Start all services
docker-compose -f docker-compose.test.yml up -d

# Wait for services to be ready
sleep 10

# Run integration tests
pytest tests/integration/ -v

# Stop services
docker-compose -f docker-compose.test.yml down
```

### Manual Service Startup

```bash
# Terminal 1: Start Redis
docker run -d --name redis -p 6379:6379 redis:7-alpine

# Terminal 2: Start Milvus
docker-compose -f milvus-docker-compose.yml up -d

# Terminal 3-7: Start each service
cd services/working_memory_service && python main.py
cd services/episodic_memory_service && python main.py
cd services/semantic_memory_service && python main.py
cd services/caching_service && python main.py
cd services/memory_manager_service && python main.py

# Terminal 8: Run tests
pytest tests/integration/ -v
```

### Run Specific Test Files

```bash
# Memory workflow tests only
pytest tests/integration/test_memory_workflow.py -v

# Caching integration tests only
pytest tests/integration/test_caching_integration.py -v

# Run with coverage
pytest tests/integration/ -v --cov=services --cov-report=html

# Run with detailed output
pytest tests/integration/ -vv -s
```

## Test Configuration

Tests use the following service URLs (configurable in `conftest.py`):

```python
SERVICE_URLS = {
    "working_memory": "http://localhost:8003",
    "episodic_memory": "http://localhost:8004",
    "semantic_memory": "http://localhost:8005",
    "caching": "http://localhost:8006",
    "memory_manager": "http://localhost:8007",
}
```

## Fixtures

### Shared Fixtures (`conftest.py`)

- `http_client`: Async HTTP client for requests
- `check_services`: Verify services are running
- `service_url`: Service URL dictionary
- `clean_test_data`: Cleanup before/after tests
- `sample_episode`: Sample episode data
- `sample_principle`: Sample principle data
- `sample_embedding`: Sample embedding vector

## Expected Results

### Successful Test Run

```
tests/integration/test_memory_workflow.py::test_working_memory_basic_operations PASSED
tests/integration/test_memory_workflow.py::test_episodic_memory_episode_storage PASSED
tests/integration/test_memory_workflow.py::test_semantic_memory_principle_storage PASSED
tests/integration/test_memory_workflow.py::test_caching_service_basic_operations PASSED
tests/integration/test_memory_workflow.py::test_caching_service_batch_operations PASSED
tests/integration/test_memory_workflow.py::test_memory_manager_state_update PASSED
tests/integration/test_memory_workflow.py::test_memory_manager_action_prediction PASSED
tests/integration/test_memory_workflow.py::test_end_to_end_memory_workflow PASSED
tests/integration/test_memory_workflow.py::test_service_health_checks PASSED
tests/integration/test_caching_integration.py::test_cache_embedding_results PASSED
tests/integration/test_caching_integration.py::test_cache_search_results PASSED
tests/integration/test_caching_integration.py::test_cache_warming_workflow PASSED
tests/integration/test_caching_integration.py::test_hot_key_detection PASSED
tests/integration/test_caching_integration.py::test_cache_compression PASSED
tests/integration/test_caching_integration.py::test_cache_ttl_behavior PASSED
tests/integration/test_caching_integration.py::test_cache_l1_only_mode PASSED
tests/integration/test_caching_integration.py::test_cache_statistics PASSED

========================= 17 passed in 45.23s =========================
```

## Troubleshooting

### Services Not Running

If tests fail with connection errors:

```
ConnectionError: Cannot connect to http://localhost:8003/health
```

**Solution**: Ensure all required services are started.

### Redis Connection Issues

```
redis.exceptions.ConnectionError: Error connecting to Redis
```

**Solution**: Start Redis:
```bash
docker run -d --name redis -p 6379:6379 redis:7-alpine
```

### Milvus Connection Issues

```
MilvusException: Cannot connect to Milvus
```

**Solution**: Start Milvus:
```bash
docker-compose -f milvus-docker-compose.yml up -d
```

### Test Timeouts

If tests timeout:

```
asyncio.TimeoutError
```

**Solution**: Increase timeout in `conftest.py` or check service performance.

## Continuous Integration

### GitHub Actions Example

```yaml
name: Integration Tests

on: [push, pull_request]

jobs:
  integration-tests:
    runs-on: ubuntu-latest

    services:
      redis:
        image: redis:7-alpine
        ports:
          - 6379:6379

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-asyncio httpx

      - name: Start Milvus
        run: docker-compose -f milvus-docker-compose.yml up -d

      - name: Start services
        run: |
          ./scripts/start-all-services.sh

      - name: Run integration tests
        run: pytest tests/integration/ -v

      - name: Stop services
        run: ./scripts/stop-all-services.sh
```

## Best Practices

1. **Isolation**: Each test should be independent and not rely on others
2. **Cleanup**: Use `clean_test_data` fixture to clean up after tests
3. **Timeouts**: Set reasonable timeouts for async operations
4. **Error Handling**: Tests should handle service unavailability gracefully
5. **Idempotency**: Tests should be repeatable without side effects

## Adding New Tests

To add a new integration test:

1. Create test file in `tests/integration/`
2. Import necessary fixtures from `conftest.py`
3. Use `@pytest.mark.asyncio` for async tests
4. Follow naming convention: `test_<feature>_<scenario>.py`
5. Add cleanup if test creates persistent data
6. Document the test purpose in docstring

Example:

```python
@pytest.mark.asyncio
async def test_new_feature(http_client, service_url, clean_test_data):
    """Test description."""
    response = await http_client.post(
        f"{service_url['service_name']}/endpoint",
        json={"data": "value"}
    )
    assert response.status_code == 200
```

## Metrics

Track integration test metrics:

- **Test Coverage**: Aim for >80% service interaction coverage
- **Execution Time**: Tests should complete in <2 minutes
- **Flakiness**: <1% flaky test rate
- **Maintenance**: Update tests when API changes

---

**Last Updated**: 2025-11-13
**Maintained By**: OmRAG Development Team
