# GPU Router Service

**Port:** 8015
**Base Image:** omrag-base-standard:latest
**Purpose:** Intelligent GPU task routing with adaptive performance optimization

## Overview

The GPU Router Service is a critical infrastructure component that intelligently routes LLM inference tasks between available GPU devices (Intel Arc A770 16GB and NVIDIA Tesla P4 8GB) based on a multi-factor scoring algorithm. It provides real-time device monitoring, adaptive performance tracking, and comprehensive metrics for measuring routing efficacy.

## Architecture

### Routing Algorithm

The router uses a **3-phase algorithm** for task assignment:

1. **Phase 1: Memory Filtering**
   - Filters devices by available memory vs. task requirements
   - Ensures tasks only route to devices with sufficient capacity
   - Includes 1GB safety margin for memory overhead

2. **Phase 2: Multi-Factor Scoring**
   - **Memory Headroom (30%)**: Prefers devices with more available memory
   - **Current Load (20%)**: Favors devices with fewer active tasks
   - **Performance Benchmarks (40%)**: Routes based on tokens/sec for model type
   - **Priority Preferences (10%)**: Honors explicit device preferences

3. **Phase 3: Selection & Allocation**
   - Selects highest-scoring device
   - Allocates memory and increments task counter
   - Records decision with scoring details for debugging
   - Provides CPU fallback if no GPU available

### Performance Benchmarks

Built-in benchmarks for adaptive routing:

| Device | Model | Tokens/Sec | Startup (ms) |
|--------|-------|------------|--------------|
| Intel Arc A770 | llama-3-8b | 45 | 2000 |
| Intel Arc A770 | mistral-7b | 50 | 1800 |
| NVIDIA Tesla P4 | llama-3-8b | 32 | 2500 |
| NVIDIA Tesla P4 | mistral-7b | 35 | 2200 |

These benchmarks are updated dynamically based on actual task execution metrics.

## API Reference

### POST /route

Route a task to the optimal GPU device.

**Request Body** (`TaskRequirements`):
```json
{
  "task_id": "task-12345",
  "task_type": "llm_generation",
  "model_name": "llama-3-8b",
  "model_size_gb": 5.0,
  "context_length": 4096,
  "estimated_memory_gb": 7.0,
  "priority": "normal",
  "prefer_device": null,
  "metadata": {}
}
```

**Response** (`RouteDecision`):
```json
{
  "task_id": "task-12345",
  "assigned_device": "arc-a770",
  "device_type": "intel_arc",
  "estimated_latency_ms": 2044.4,
  "confidence": 0.85,
  "fallback_device": "tesla-p4",
  "reason": "Assigned to arc-a770: Sufficient memory (9.0GB available), moderate load (2 tasks), excellent performance (45.0 t/s)",
  "timestamp": "2026-01-15T14:30:00Z",
  "scoring_details": {
    "memory_score": 0.563,
    "load_score": 0.333,
    "performance_score": 0.750,
    "preference_score": 0.0,
    "total_score": 0.646
  }
}
```

**Status Codes:**
- `200 OK`: Task routed successfully
- `400 Bad Request`: Invalid task requirements
- `500 Internal Server Error`: Routing error
- `503 Service Unavailable`: No devices available

**Example:**
```bash
curl -X POST http://localhost:8015/route \
  -H "Content-Type: application/json" \
  -d '{
    "task_id": "inference-001",
    "task_type": "llm_generation",
    "model_name": "llama-3-8b",
    "model_size_gb": 5.0,
    "context_length": 4096,
    "estimated_memory_gb": 7.0,
    "priority": "high"
  }'
```

---

### POST /release

Release GPU resources after task completion.

**Request Body** (`TaskRelease`):
```json
{
  "task_id": "task-12345",
  "device_id": "arc-a770",
  "memory_gb": 7.0,
  "success": true,
  "execution_time_ms": 2156.3,
  "tokens_generated": 512
}
```

**Response:**
```json
{
  "status": "released",
  "device_id": "arc-a770",
  "available_memory_gb": 16.0,
  "current_tasks": 1
}
```

**Status Codes:**
- `200 OK`: Resources released successfully
- `400 Bad Request`: Invalid release request
- `500 Internal Server Error`: Release error

**Example:**
```bash
curl -X POST http://localhost:8015/release \
  -H "Content-Type: application/json" \
  -d '{
    "task_id": "inference-001",
    "device_id": "arc-a770",
    "memory_gb": 7.0,
    "success": true,
    "execution_time_ms": 2100,
    "tokens_generated": 512
  }'
```

---

### GET /devices

Get status of all GPU devices.

**Response** (`DeviceListResponse`):
```json
{
  "devices": {
    "arc-a770": {
      "device_id": "arc-a770",
      "device_type": "intel_arc",
      "total_memory_gb": 16.0,
      "available_memory_gb": 9.0,
      "utilization_percent": 65.0,
      "status": "online",
      "current_tasks": 2,
      "temperature_celsius": 72.5,
      "power_draw_watts": 185.0
    },
    "tesla-p4": {
      "device_id": "tesla-p4",
      "device_type": "nvidia_tesla",
      "total_memory_gb": 8.0,
      "available_memory_gb": 6.0,
      "utilization_percent": 45.0,
      "status": "online",
      "current_tasks": 1,
      "temperature_celsius": 68.0,
      "power_draw_watts": 70.0
    }
  },
  "timestamp": "2026-01-15T14:30:00Z"
}
```

**Example:**
```bash
curl http://localhost:8015/devices
```

---

### GET /devices/{device_id}

Get status of a specific GPU device.

**Parameters:**
- `device_id` (path): Device identifier (e.g., "arc-a770", "tesla-p4")

**Response** (`GPUDevice`):
```json
{
  "device_id": "arc-a770",
  "device_type": "intel_arc",
  "total_memory_gb": 16.0,
  "available_memory_gb": 9.0,
  "utilization_percent": 65.0,
  "status": "online",
  "current_tasks": 2,
  "temperature_celsius": 72.5,
  "power_draw_watts": 185.0
}
```

**Status Codes:**
- `200 OK`: Device found
- `404 Not Found`: Device not found

**Example:**
```bash
curl http://localhost:8015/devices/arc-a770
```

---

### POST /metrics/update

Update device metrics (called by monitoring agents or GPU services).

**Request Body** (`GPUMetrics`):
```json
{
  "device_id": "arc-a770",
  "timestamp": "2026-01-15T14:30:00Z",
  "memory_used_gb": 7.0,
  "memory_total_gb": 16.0,
  "utilization_percent": 65.0,
  "temperature_celsius": 72.5,
  "power_draw_watts": 185.0,
  "tasks_completed": 157,
  "tasks_failed": 3,
  "avg_latency_ms": 2145.6,
  "tokens_per_second": 44.8
}
```

**Response:**
```json
{
  "status": "updated"
}
```

**Example:**
```bash
curl -X POST http://localhost:8015/metrics/update \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "arc-a770",
    "memory_used_gb": 7.0,
    "memory_total_gb": 16.0,
    "utilization_percent": 65.0,
    "temperature_celsius": 72.5,
    "power_draw_watts": 185.0
  }'
```

---

### GET /stats

Get routing statistics.

**Response:**
```json
{
  "total_tasks_routed": 1543,
  "total_tasks_failed": 12,
  "active_tasks": 5,
  "devices_total": 2,
  "devices_online": 2,
  "uptime_seconds": 86400.5,
  "avg_routing_latency_ms": 15.3,
  "device_stats": {
    "arc-a770": {
      "tasks_routed": 987,
      "tasks_active": 3,
      "avg_latency_ms": 2050.4,
      "utilization_percent": 65.0
    },
    "tesla-p4": {
      "tasks_routed": 556,
      "tasks_active": 2,
      "avg_latency_ms": 2580.1,
      "utilization_percent": 45.0
    }
  }
}
```

**Example:**
```bash
curl http://localhost:8015/stats
```

---

### GET /health

Health check endpoint.

**Response** (`HealthResponse`):
```json
{
  "status": "healthy",
  "service": "gpu-router",
  "devices": 2,
  "devices_online": 2,
  "uptime_seconds": 86400.5,
  "version": "1.0.0"
}
```

**Status Values:**
- `healthy`: All devices online
- `degraded`: Some devices offline
- `unhealthy`: No devices online

**Status Codes:**
- `200 OK`: Service healthy
- `503 Service Unavailable`: Service degraded or unhealthy

**Example:**
```bash
curl http://localhost:8015/health
```

---

### GET /metrics

Prometheus metrics endpoint.

**Response:** Prometheus text format

**Metrics Exposed:**
- `gpu_router_tasks_routed_total{device, task_type, model}` - Counter of routed tasks
- `gpu_router_tasks_failed_total` - Counter of routing failures
- `gpu_router_device_memory_available_gb{device}` - Gauge of available memory
- `gpu_router_device_utilization_percent{device}` - Gauge of GPU utilization
- `gpu_router_device_tasks_active{device}` - Gauge of active tasks
- `gpu_router_routing_latency_seconds` - Histogram of routing decision latency
- `gpu_router_task_estimated_latency_seconds{device, task_type}` - Histogram of estimated task latency

**Example:**
```bash
curl http://localhost:8015/metrics
```

---

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `GPU_ROUTER_HOST` | `0.0.0.0` | Host to bind HTTP server |
| `GPU_ROUTER_PORT` | `8015` | Port to listen on |
| `LOG_LEVEL` | `INFO` | Logging level (DEBUG, INFO, WARNING, ERROR) |

### Device Configuration

Devices are currently hard-coded in `router.py`:
```python
self.devices = {
    "arc-a770": GPUDevice(
        device_id="arc-a770",
        device_type="intel_arc",
        total_memory_gb=16.0,
        available_memory_gb=16.0,
        status="online",
    ),
    "tesla-p4": GPUDevice(
        device_id="tesla-p4",
        device_type="nvidia_tesla",
        total_memory_gb=8.0,
        available_memory_gb=8.0,
        status="online",
    ),
}
```

**Future Enhancement:** Load from environment variables or configuration file.

---

## Monitoring & Observability

### Prometheus Integration

The service exposes comprehensive metrics on `/metrics`:

**Routing Metrics:**
- Task routing rate (per device, model, task type)
- Routing failure rate
- Routing decision latency (histogram with buckets)
- Estimated task execution latency

**Device Metrics:**
- Available memory per device
- Utilization percentage per device
- Active task count per device

**Example Prometheus Queries:**
```promql
# Routing rate by device
rate(gpu_router_tasks_routed_total[5m])

# P95 routing latency
histogram_quantile(0.95, rate(gpu_router_routing_latency_seconds_bucket[5m]))

# Device utilization
gpu_router_device_utilization_percent

# Task distribution
sum by (device) (gpu_router_tasks_routed_total)
```

### Structured Logging

All operations are logged with structured JSON:

```json
{
  "event": "route_task",
  "timestamp": "2026-01-15T14:30:00.123Z",
  "level": "info",
  "task_id": "task-12345",
  "assigned_device": "arc-a770",
  "routing_latency_ms": 12.5,
  "scoring_details": {
    "total_score": 0.646,
    "memory_score": 0.563,
    "load_score": 0.333,
    "performance_score": 0.750
  }
}
```

**Key Events:**
- `route_task`: Task routing decision
- `release_task`: Resource release
- `update_metrics`: Device metrics update
- `device_status_change`: Device online/offline transitions
- `routing_error`: Routing failures

---

## Performance Characteristics

### Routing Latency

- **Target:** <100ms (P95)
- **Typical:** 10-20ms (P50)
- **Algorithm complexity:** O(n) where n = number of devices (2-3 in practice)

### Task History Tracking

- Last 1000 tasks per device tracked for adaptive routing
- Historical data used to update performance benchmarks
- Deque-based storage with automatic eviction (no memory growth)

### Concurrent Operations

- Async/await pattern for non-blocking operations
- aiohttp handles multiple concurrent routing requests
- No locking required (atomic operations on device state)

---

## Integration Guide

### For LLM Services (llama.cpp)

1. **Before Task Execution:**
   ```python
   # Request GPU allocation
   response = await httpx.post("http://gpu-router:8015/route", json={
       "task_id": task_id,
       "task_type": "llm_generation",
       "model_name": "llama-3-8b",
       "model_size_gb": 5.0,
       "context_length": 4096,
       "estimated_memory_gb": 7.0,
       "priority": "normal"
   })
   decision = response.json()
   assigned_device = decision["assigned_device"]
   ```

2. **During Execution:**
   - Use assigned device for inference
   - Monitor execution time and tokens generated

3. **After Task Completion:**
   ```python
   # Release GPU resources
   await httpx.post("http://gpu-router:8015/release", json={
       "task_id": task_id,
       "device_id": assigned_device,
       "memory_gb": 7.0,
       "success": True,
       "execution_time_ms": execution_time,
       "tokens_generated": num_tokens
   })
   ```

### For Monitoring Agents

Periodically update device metrics:

```python
import httpx
import asyncio

async def update_gpu_metrics():
    while True:
        # Collect metrics from nvidia-smi or Intel GPU tools
        metrics = collect_device_metrics("arc-a770")

        await httpx.post("http://gpu-router:8015/metrics/update", json={
            "device_id": "arc-a770",
            "memory_used_gb": metrics.memory_used,
            "memory_total_gb": metrics.memory_total,
            "utilization_percent": metrics.utilization,
            "temperature_celsius": metrics.temperature,
            "power_draw_watts": metrics.power_draw
        })

        await asyncio.sleep(30)  # Update every 30 seconds
```

---

## Troubleshooting

### Issue: No devices available

**Symptoms:**
- `/route` returns 503 with "No devices available"
- `/devices` shows all devices offline or busy

**Solutions:**
1. Check device status: `curl http://localhost:8015/devices`
2. Verify GPU drivers are loaded on host
3. Check device metrics are being updated
4. Review logs for device errors

### Issue: Tasks always route to one device

**Symptoms:**
- One GPU handles all tasks while other is idle
- Unbalanced device utilization

**Possible Causes:**
- Performance benchmarks heavily favor one device (40% weight)
- Memory requirements exceed smaller GPU capacity
- One device has higher priority preference

**Solutions:**
1. Review scoring weights in `router.py`
2. Check benchmark values match actual performance
3. Verify memory requirements are accurate
4. Monitor `scoring_details` in route decisions

### Issue: High routing latency

**Symptoms:**
- `routing_latency_seconds` P95 > 100ms
- Slow response times from `/route`

**Solutions:**
1. Check CPU usage of GPU Router Service
2. Reduce task history size (currently 1000 per device)
3. Profile scoring algorithm
4. Enable DEBUG logging to identify bottlenecks

### Issue: Inaccurate latency estimates

**Symptoms:**
- `estimated_latency_ms` in decisions doesn't match actual execution
- Large variance between estimated and actual times

**Solutions:**
1. Update performance benchmarks with actual measurements
2. Ensure `/release` calls include accurate `execution_time_ms`
3. Check that model names match benchmark keys exactly
4. Increase adaptive learning window (more task history)

---

## Development

### Running Locally

```bash
# Build service
docker build -f services/gpu_router_service/Dockerfile -t orag-gpu-router:latest .

# Run standalone
docker run -p 8015:8015 orag-gpu-router:latest

# Run with docker-compose
docker-compose up gpu-router
```

### Running Tests

```bash
# Unit tests
pytest tests/unit/test_gpu_router.py -v

# Integration tests
pytest tests/integration/test_gpu_router_integration.py -v

# Performance benchmarks
pytest tests/benchmarks/test_gpu_router_performance.py -v
```

### Code Structure

```
services/gpu_router_service/
├── models.py          # Pydantic data models
├── router.py          # Core routing algorithm
├── main.py            # HTTP API and service entry point
├── Dockerfile         # Container build configuration
├── requirements.txt   # Dependencies (empty - uses base image)
└── README.md          # This file
```

---

## Future Enhancements

1. **Dynamic Device Discovery**
   - Auto-detect GPUs via nvidia-smi / Intel GPU tools
   - Hot-plug support for adding/removing devices

2. **Advanced Scoring Algorithms**
   - Machine learning-based routing predictions
   - Historical success rate weighting
   - Thermal throttling detection and avoidance

3. **Multi-Task Scheduling**
   - Queue low-priority tasks during high load
   - Batch processing for improved throughput
   - Predictive preloading of models

4. **Enhanced Monitoring**
   - Per-model performance tracking
   - User-specific quotas and priorities
   - Cost optimization (power consumption vs. performance)

5. **Configuration Management**
   - YAML-based device configuration
   - Runtime device addition/removal via API
   - Custom scoring weight profiles

---

## References

- [GPU Router Implementation Documentation](../../documentation/GPU_ROUTER_IMPLEMENTATION.md)
- [Phase 1 Verification Report](../../documentation/PHASE_1_VERIFICATION_REPORT.md)
- [Prometheus Metrics Guide](https://prometheus.io/docs/practices/naming/)
- [aiohttp Documentation](https://docs.aiohttp.org/)

---

**Version:** 1.0.0
**Last Updated:** January 15, 2026
**Maintainer:** OmRAG Team
