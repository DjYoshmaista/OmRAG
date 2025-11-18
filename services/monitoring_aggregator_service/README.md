# Monitoring Aggregator Service

**Hierarchical monitoring data aggregation and query API for the O-RAG system.**

## Overview

The Monitoring Aggregator Service provides a unified API for querying monitoring data across the entire O-RAG system. It aggregates metrics from Prometheus and logs from Loki, organizing them hierarchically by service tier (storage, ml, memory, infrastructure, orchestration, intelligence).

This service enables:
- **Hierarchical Overview**: System-wide monitoring organized by functional tiers
- **Custom Queries**: Execute PromQL and LogQL queries programmatically
- **Actionable Events**: Retrieve events that require automated responses
- **System Health**: Real-time health status across all services and tiers
- **Caching**: Intelligent caching of frequently requested data

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│          Monitoring Aggregator Service (Port 8012)       │
│                                                          │
│  ┌────────────────┐          ┌──────────────────┐      │
│  │   HTTP API     │          │    Aggregator    │      │
│  │                │◄────────►│   Core Logic     │      │
│  │  - Overview    │          │                  │      │
│  │  - Tiers       │          │  - Fetch metrics │      │
│  │  - Services    │          │  - Aggregate     │      │
│  │  - Queries     │          │  - Cache         │      │
│  └────────────────┘          └──────────────────┘      │
│         │                             │                 │
└─────────┼─────────────────────────────┼─────────────────┘
          │                             │
          │           ┌─────────────────┴──────────┐
          │           │                            │
    ┌─────▼──────┐   ▼                            ▼
    │   Client   │  Prometheus (9090)          Loki (3100)
    │            │   - Metrics scraping         - Log aggregation
    │  - curl    │   - Time series DB           - LogQL queries
    │  - UI      │   - PromQL queries           - JSON logs
    │  - API     │
    └────────────┘

Service Tier Hierarchy:
├── storage          (vector-store)
├── ml               (embedding)
├── memory           (working, episodic, semantic)
├── infrastructure   (caching, redis, milvus)
├── orchestration    (memory-manager, meta-planner, executor)
└── intelligence     (consolidation, distillation)
```

## Features

### 1. Hierarchical Data Organization

Services are organized into functional tiers:

- **Storage**: Vector storage and retrieval
- **ML**: Machine learning and embeddings
- **Memory**: Working, episodic, and semantic memory
- **Infrastructure**: Caching, databases
- **Orchestration**: Planning and execution
- **Intelligence**: Consolidation and distillation

### 2. Query Capabilities

- **Prometheus Metrics**: Execute PromQL queries
- **Loki Logs**: Execute LogQL queries
- **Time Ranges**: Query historical data
- **Filtering**: Filter by service, tier, time window

### 3. Caching

- **Configurable TTL**: Default 60 seconds
- **Per-endpoint caching**: Overview, tiers, services
- **Cache invalidation**: Automatic expiry

### 4. Actionable Events

- **Event Detection**: Finds logs with `actionable=true`
- **Time Windows**: Configurable search windows
- **Structured Output**: Timestamps, labels, messages

## API Endpoints

### Health and Metrics

```
GET  /health               Health check
GET  /metrics              Prometheus metrics
```

### Hierarchical Overview

```
GET  /api/v1/overview      Complete system overview (all tiers)
GET  /api/v1/tiers         List all service tiers
GET  /api/v1/tiers/{tier}  Get metrics for specific tier
```

**Example**: Get storage tier metrics
```bash
curl http://localhost:8012/api/v1/tiers/storage
```

**Response**:
```json
{
  "name": "storage",
  "services": {
    "vector-store": {
      "service": "vector-store",
      "health": 1.0,
      "request_rate": 12.5,
      "error_rate": 0.01,
      "latency_p95": 0.15
    }
  },
  "aggregated_metrics": {
    "total_request_rate": 12.5,
    "total_error_rate": 0.01,
    "average_latency_p95": 0.15,
    "healthy_services": 1,
    "total_services": 1
  }
}
```

### Service-Level Queries

```
GET  /api/v1/services/{service}  Get metrics for specific service
```

**Example**: Get episodic memory metrics
```bash
curl http://localhost:8012/api/v1/services/episodic-memory
```

### System Health

```
GET  /api/v1/health/system  Overall system health status
```

**Response**:
```json
{
  "timestamp": "2025-11-16T12:00:00Z",
  "overall_status": "healthy",
  "services": {
    "vector-store": {"status": "healthy", "value": 1.0},
    "embedding": {"status": "healthy", "value": 1.0},
    ...
  },
  "tiers": {
    "storage": {
      "status": "healthy",
      "services": {...}
    },
    ...
  }
}
```

### Custom Queries

```
POST /api/v1/query/metrics   Execute PromQL query
POST /api/v1/query/logs      Execute LogQL query
```

**Example**: Custom metric query
```bash
curl -X POST http://localhost:8012/api/v1/query/metrics \
  -H "Content-Type: application/json" \
  -d '{
    "query": "rate(http_requests_total[5m])",
    "start_time": "2025-11-16T11:00:00Z",
    "end_time": "2025-11-16T12:00:00Z"
  }'
```

**Example**: Log query
```bash
curl -X POST http://localhost:8012/api/v1/query/logs \
  -H "Content-Type: application/json" \
  -d '{
    "query": "{service=\"episodic-memory\"} |= \"error\"",
    "limit": 50,
    "start_time": "2025-11-16T11:00:00Z"
  }'
```

### Actionable Events

```
GET  /api/v1/events/actionable?window_minutes=60
```

**Example**:
```bash
curl "http://localhost:8012/api/v1/events/actionable?window_minutes=120"
```

**Response**:
```json
{
  "events": [
    {
      "timestamp": "2025-11-16T11:45:23Z",
      "labels": {
        "service": "memory-manager",
        "severity": "warning",
        "actionable": "true"
      },
      "message": "High memory pressure detected"
    }
  ],
  "count": 1,
  "time_window_minutes": 120
}
```

## Configuration

Environment variables:

```bash
# Service
MONITOR_HOST=0.0.0.0
MONITOR_PORT=8012

# Prometheus
MONITOR_PROMETHEUS_URL=http://prometheus:9090

# Loki
MONITOR_LOKI_URL=http://loki:3100

# Aggregation
MONITOR_REFRESH_INTERVAL=15        # Seconds
MONITOR_HISTORY_HOURS=24           # Hours of history to retain
MONITOR_AGGREGATION__CACHE_ENABLED=true
MONITOR_AGGREGATION__CACHE_TTL_SECONDS=60
```

## Service Tiers

Configure which services belong to which tier in `config.py`:

```python
class ServiceTierConfig(BaseSettings):
    storage: List[str] = ["vector-store"]
    ml: List[str] = ["embedding"]
    memory: List[str] = ["working-memory", "episodic-memory", "semantic-memory"]
    infrastructure: List[str] = ["caching", "redis", "milvus"]
    orchestration: List[str] = ["memory-manager", "meta-planner", "executor"]
    intelligence: List[str] = ["consolidation", "distillation"]
```

## Deployment

### Docker Compose

```yaml
monitoring-aggregator:
  build: services/monitoring_aggregator_service
  ports:
    - "8012:8012"
  environment:
    - MONITOR_PROMETHEUS_URL=http://prometheus:9090
    - MONITOR_LOKI_URL=http://loki:3100
  depends_on:
    - prometheus
    - loki
```

### Standalone

```bash
# Install dependencies
cd services/monitoring_aggregator_service
pip install -r requirements.txt

# Run service
python main.py
```

## Usage Examples

### Get Complete System Overview

```python
import httpx
import asyncio

async def get_overview():
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8012/api/v1/overview")
        data = response.json()

        for tier_name, tier_data in data["tiers"].items():
            print(f"\n{tier_name.upper()} Tier:")
            print(f"  Services: {tier_data['aggregated_metrics']['total_services']}")
            print(f"  Healthy: {tier_data['aggregated_metrics']['healthy_services']}")
            print(f"  Request Rate: {tier_data['aggregated_metrics']['total_request_rate']:.2f} req/s")

asyncio.run(get_overview())
```

### Monitor Specific Tier

```python
async def monitor_memory_tier():
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8012/api/v1/tiers/memory")
        tier = response.json()

        for service, metrics in tier["services"].items():
            print(f"{service}: {metrics['health']}")
```

### Query Actionable Events

```python
async def get_critical_events():
    async with httpx.AsyncClient() as client:
        # Get events from last 2 hours
        response = await client.get(
            "http://localhost:8012/api/v1/events/actionable",
            params={"window_minutes": 120}
        )
        events = response.json()

        print(f"Found {events['count']} actionable events:")
        for event in events["events"]:
            print(f"  [{event['timestamp']}] {event['message']}")
```

### Custom Metric Query

```python
async def query_error_rate():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8012/api/v1/query/metrics",
            json={
                "query": "rate(errors_total[5m])",
            }
        )
        result = response.json()
        # Process Prometheus result
```

## Integration with Other Services

### Automated Alerting

Monitor actionable events and trigger alerts:

```python
async def event_monitor():
    while True:
        events = await get_critical_events()
        for event in events["events"]:
            if "high_error_rate" in event["message"]:
                send_alert(event)
        await asyncio.sleep(60)
```

### Dashboard Backend

Use as backend for custom monitoring dashboard:

```javascript
// Fetch hierarchical data for dashboard
fetch('http://localhost:8012/api/v1/overview')
  .then(r => r.json())
  .then(data => renderDashboard(data));
```

### CI/CD Health Checks

Pre-deployment health verification:

```bash
#!/bin/bash
# Check system health before deployment

HEALTH=$(curl -s http://localhost:8012/api/v1/health/system)
STATUS=$(echo $HEALTH | jq -r '.overall_status')

if [ "$STATUS" != "healthy" ]; then
  echo "System unhealthy, aborting deployment"
  exit 1
fi
```

## Metrics Tracked

The aggregator tracks and exposes:

- **Service Health**: `service_up` metric
- **Request Rate**: `http_requests_total`
- **Error Rate**: `errors_total`
- **Latency**: `http_request_duration_seconds` (p95)
- **Custom Queries**: Any PromQL/LogQL query

## Caching Behavior

- **TTL**: 60 seconds default
- **Cache Keys**: overview, tier_{name}, service_{name}
- **Invalidation**: Automatic on expiry
- **Bypass**: Set `MONITOR_AGGREGATION__CACHE_ENABLED=false`

## Monitoring the Aggregator

The service itself exposes Prometheus metrics at `/metrics`:

```bash
curl http://localhost:8012/metrics
```

Metrics include:
- HTTP request count/duration
- Cache hit/miss rates
- Query execution time
- Error counts

## Troubleshooting

### Service not starting

Check Prometheus/Loki connectivity:
```bash
curl http://prometheus:9090/-/healthy
curl http://loki:3100/ready
```

### No data returned

Verify services are being scraped:
```bash
curl http://prometheus:9090/api/v1/targets
```

### Cache issues

Disable caching temporarily:
```bash
MONITOR_AGGREGATION__CACHE_ENABLED=false python main.py
```

## Future Enhancements

- [ ] WebSocket support for real-time updates
- [ ] Advanced aggregations (percentiles, distributions)
- [ ] Historical trend analysis
- [ ] Anomaly detection
- [ ] Predictive alerts
- [ ] Multi-cluster support

## License

Part of the Omega-RAG (O-RAG) project.
