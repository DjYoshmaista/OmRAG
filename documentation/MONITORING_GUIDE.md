# O-RAG Hierarchical Monitoring Guide

**Complete guide to the O-RAG monitoring, logging, and observability system.**

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Components](#components)
4. [Service Tiers](#service-tiers)
5. [Querying Monitoring Data](#querying-monitoring-data)
6. [Metrics Reference](#metrics-reference)
7. [Logging Patterns](#logging-patterns)
8. [Dashboards](#dashboards)
9. [Alerting](#alerting)
10. [Troubleshooting](#troubleshooting)

## Overview

The O-RAG monitoring system provides hierarchical, queryable observability across all services. It combines:

- **Prometheus** - Metrics collection and time-series storage
- **Grafana** - Visualization and dashboards
- **Loki** - Log aggregation and querying
- **Promtail** - Log collection agent
- **Monitoring Aggregator** - Hierarchical data organization and query API

### Key Features

- **Hierarchical Organization**: Services grouped by functional tier
- **Structured Logging**: JSON logs with consistent schema
- **Event-Based Actions**: Actionable events that can trigger automated responses
- **Unified Query API**: Single endpoint for all monitoring data
- **Real-time Health**: System-wide health status
- **Custom Queries**: Execute PromQL and LogQL programmatically

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Monitoring Stack                          │
│                                                              │
│  ┌──────────────┐     ┌──────────────┐    ┌──────────────┐ │
│  │   Promtail   │────▶│     Loki     │◄───│   Grafana    │ │
│  │ (Log collect)│     │(Log storage) │    │(Visualize)   │ │
│  └──────────────┘     └──────────────┘    └──────┬───────┘ │
│                                                    │         │
│  ┌──────────────┐     ┌──────────────┐           │         │
│  │   Services   │────▶│  Prometheus  │◄──────────┘         │
│  │ (/metrics)   │     │(Metrics DB)  │                     │
│  └──────────────┘     └──────┬───────┘                     │
│                              │                              │
│  ┌──────────────────────────▼────────────────────────────┐ │
│  │         Monitoring Aggregator (Port 8012)             │ │
│  │                                                        │ │
│  │  • Hierarchical organization by tier                  │ │
│  │  • Query API for metrics and logs                     │ │
│  │  • Actionable events retrieval                        │ │
│  │  • System health aggregation                          │ │
│  │  • Intelligent caching (60s TTL)                      │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
                        ┌──────────┐
                        │  Client  │
                        │  (curl,  │
                        │   API,   │
                        │    UI)   │
                        └──────────┘
```

### Data Flow

1. **Services** expose `/metrics` endpoint (Prometheus format)
2. **Services** emit structured JSON logs to stdout/stderr
3. **Prometheus** scrapes metrics from all services every 15 seconds
4. **Promtail** collects logs from Docker containers
5. **Loki** aggregates and indexes logs
6. **Monitoring Aggregator** queries Prometheus and Loki
7. **Monitoring Aggregator** organizes data hierarchically by tier
8. **Clients** query Monitoring Aggregator for unified view
9. **Grafana** visualizes metrics and logs from Prometheus/Loki

## Components

### Prometheus (Port 9090)

Time-series metrics database that scrapes metrics from all services.

**Access**: `http://localhost:9090`

**Features**:
- Scrapes `/metrics` endpoint from all services every 15 seconds
- 30-day data retention
- PromQL query language
- Alert rule evaluation
- Service discovery

**Configuration**: `monitoring/prometheus/prometheus.yml`

### Grafana (Port 3000)

Visualization and dashboard platform.

**Access**: `http://localhost:3000`
**Credentials**: admin / admin

**Features**:
- Pre-configured dashboards
- Data sources: Prometheus, Loki
- Real-time metrics visualization
- Log exploration
- Alert management

**Configuration**: `monitoring/grafana/provisioning/`

### Loki (Port 3100)

Log aggregation system optimized for Kubernetes/Docker environments.

**Access**: `http://localhost:3100`

**Features**:
- Efficient log storage with indexed labels
- LogQL query language
- Integration with Grafana
- JSON log parsing

**Configuration**: `monitoring/loki/loki-config.yml`

### Promtail

Log collection agent that ships logs from Docker containers to Loki.

**Features**:
- Automatic Docker container discovery
- Label extraction from container metadata
- JSON log parsing
- Multi-tenancy support

**Configuration**: `monitoring/promtail/promtail-config.yml`

### Monitoring Aggregator (Port 8012)

Hierarchical monitoring data aggregator with query API.

**Access**: `http://localhost:8012`

**Features**:
- Organizes services by functional tier
- Aggregates metrics across tiers
- Provides unified query API
- Caches data for performance (60s TTL)
- Retrieves actionable events
- System-wide health status

**Documentation**: `services/monitoring_aggregator_service/README.md`

## Service Tiers

Services are organized into functional tiers for hierarchical monitoring:

### Storage Tier

**Services**: `vector-store`

**Purpose**: Vector storage and retrieval

**Key Metrics**:
- Vector insertion rate
- Search latency
- Storage capacity

### ML Tier

**Services**: `embedding`

**Purpose**: Machine learning and embedding generation

**Key Metrics**:
- Embedding generation rate
- Model inference latency
- Batch processing throughput

### Memory Tier

**Services**: `working-memory`, `episodic-memory`, `semantic-memory`

**Purpose**: Three-tiered memory system

**Key Metrics**:
- Memory operations (store, retrieve, search)
- Episode storage and retrieval
- Principle generation rate
- Memory consolidation metrics

### Infrastructure Tier

**Services**: `caching`, `redis`, `milvus`

**Purpose**: Caching and database infrastructure

**Key Metrics**:
- Cache hit/miss rates
- Redis memory usage
- Milvus vector count
- Connection pool statistics

### Orchestration Tier

**Services**: `memory-manager`, `meta-planner`, `executor`

**Purpose**: Task planning and execution coordination

**Key Metrics**:
- Plan generation time
- Execution success rate
- RL agent reward
- Task completion time

### Intelligence Tier

**Services**: `consolidation`, `distillation`

**Purpose**: Memory consolidation and retrieval optimization

**Key Metrics**:
- Consolidation task queue length
- Principle extraction rate
- Distillation quality scores
- Background task execution time

### Monitoring Tier

**Services**: `monitoring-aggregator`, `prometheus`, `grafana`, `loki`

**Purpose**: System observability

**Key Metrics**:
- Query execution time
- Cache hit rates
- Data aggregation performance

## Querying Monitoring Data

### Using Monitoring Aggregator API

The Monitoring Aggregator provides a unified API for all monitoring data.

#### Get Complete System Overview

```bash
curl http://localhost:8012/api/v1/overview
```

**Response**:
```json
{
  "timestamp": "2025-11-16T12:00:00Z",
  "tiers": {
    "storage": {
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
    },
    "memory": {
      "name": "memory",
      "services": {
        "working-memory": {...},
        "episodic-memory": {...},
        "semantic-memory": {...}
      },
      "aggregated_metrics": {...}
    },
    ...
  }
}
```

#### Get Tier-Specific Data

```bash
# Get memory tier metrics
curl http://localhost:8012/api/v1/tiers/memory

# Get orchestration tier metrics
curl http://localhost:8012/api/v1/tiers/orchestration
```

#### Get Service-Specific Data

```bash
curl http://localhost:8012/api/v1/services/episodic-memory
```

#### Execute Custom PromQL Query

```bash
curl -X POST http://localhost:8012/api/v1/query/metrics \
  -H "Content-Type: application/json" \
  -d '{
    "query": "rate(http_requests_total{service=\"episodic-memory\"}[5m])",
    "start_time": "2025-11-16T11:00:00Z",
    "end_time": "2025-11-16T12:00:00Z"
  }'
```

#### Execute Custom LogQL Query

```bash
curl -X POST http://localhost:8012/api/v1/query/logs \
  -H "Content-Type: application/json" \
  -d '{
    "query": "{service=\"memory-manager\"} |= \"error\"",
    "limit": 50,
    "start_time": "2025-11-16T11:00:00Z"
  }'
```

#### Get Actionable Events

```bash
# Get actionable events from last 60 minutes
curl "http://localhost:8012/api/v1/events/actionable?window_minutes=60"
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
        "actionable": "true",
        "category": "performance"
      },
      "message": "High memory pressure detected"
    }
  ],
  "count": 1,
  "time_window_minutes": 60
}
```

#### Get System-Wide Health

```bash
curl http://localhost:8012/api/v1/health/system
```

**Response**:
```json
{
  "timestamp": "2025-11-16T12:00:00Z",
  "overall_status": "healthy",
  "services": {
    "vector-store": {"status": "healthy", "value": 1.0},
    "embedding": {"status": "healthy", "value": 1.0},
    "working-memory": {"status": "healthy", "value": 1.0},
    ...
  },
  "tiers": {
    "storage": {
      "status": "healthy",
      "services": {"vector-store": {"status": "healthy", "value": 1.0}}
    },
    "memory": {
      "status": "degraded",
      "services": {
        "working-memory": {"status": "healthy", "value": 1.0},
        "episodic-memory": {"status": "unhealthy", "value": 0.0},
        "semantic-memory": {"status": "healthy", "value": 1.0}
      }
    },
    ...
  }
}
```

### Using Prometheus Directly

Access Prometheus UI at `http://localhost:9090` and execute PromQL queries:

```promql
# Request rate by service
rate(http_requests_total[5m])

# Error rate by service
rate(http_requests_total{status=~"5.."}[5m])

# 95th percentile latency
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))

# Service health
service_up

# Memory tier request rate
rate(http_requests_total{tier="memory"}[5m])
```

### Using Grafana

Access Grafana at `http://localhost:3000` (admin/admin).

Pre-configured dashboards show:
- System overview with all tiers
- Service-specific metrics
- Error rates and latency
- Log exploration with filtering

## Metrics Reference

### Standard HTTP Metrics

All services expose these metrics:

#### `http_requests_total`

**Type**: Counter
**Labels**: `service`, `method`, `endpoint`, `status`
**Description**: Total HTTP requests by service, method, endpoint, and status code

**Example**:
```
http_requests_total{service="episodic-memory",method="POST",endpoint="/api/v1/store",status="200"} 1234
```

#### `http_request_duration_seconds`

**Type**: Histogram
**Labels**: `service`, `method`, `endpoint`
**Buckets**: 0.005, 0.01, 0.025, 0.05, 0.075, 0.1, 0.25, 0.5, 0.75, 1.0, 2.5, 5.0, 7.5, 10.0
**Description**: HTTP request duration in seconds

**Example**:
```
http_request_duration_seconds_bucket{service="episodic-memory",method="POST",endpoint="/api/v1/store",le="0.1"} 1150
```

#### `http_requests_in_progress`

**Type**: Gauge
**Labels**: `service`, `method`, `endpoint`
**Description**: Number of HTTP requests currently being processed

**Example**:
```
http_requests_in_progress{service="episodic-memory",method="POST",endpoint="/api/v1/store"} 3
```

### Service Health Metrics

#### `service_up`

**Type**: Gauge
**Labels**: `service`
**Values**: 1 (healthy), 0 (unhealthy)
**Description**: Service health status

**Example**:
```
service_up{service="episodic-memory"} 1
```

#### `service_info`

**Type**: Gauge
**Labels**: `service`, `version`, `tier`
**Description**: Service metadata (always 1)

**Example**:
```
service_info{service="episodic-memory",version="1.0.0",tier="memory"} 1
```

### Service-Specific Metrics

Services may define additional metrics. Examples:

**Vector Store**:
- `vector_insertions_total` - Total vectors inserted
- `vector_search_duration_seconds` - Search latency
- `milvus_collection_size` - Number of vectors stored

**Episodic Memory**:
- `episodes_stored_total` - Total episodes stored
- `episode_search_duration_seconds` - Episode search latency
- `episode_storage_size_bytes` - Storage size

**Memory Manager**:
- `rl_agent_reward` - RL agent reward
- `memory_operations_total` - Total memory operations
- `policy_decision_duration_seconds` - Decision-making time

**Consolidation**:
- `consolidation_tasks_queued` - Tasks in Celery queue
- `consolidation_duration_seconds` - Consolidation task duration
- `principles_extracted_total` - Total principles generated

## Logging Patterns

### Structured Logging Format

All services use `structlog` to emit JSON logs:

```json
{
  "timestamp": "2025-11-16T12:00:00.123456Z",
  "level": "INFO",
  "service": "episodic-memory",
  "event": "episode_stored",
  "episode_id": "ep-1234",
  "duration": 0.045,
  "success": true
}
```

### Log Levels

- **DEBUG**: Detailed debugging information (not enabled in production)
- **INFO**: Normal operational events
- **WARNING**: Unexpected but handled events
- **ERROR**: Error events requiring attention
- **CRITICAL**: Critical failures requiring immediate action

### Standard Log Events

**Service Lifecycle**:
- `service_initialized` - Service started
- `service_shutdown` - Service stopping
- `health_check_passed` / `health_check_failed` - Health check results

**Request Handling**:
- `request_received` - HTTP request received
- `request_processed` - Request completed successfully
- `request_failed` - Request failed

**Business Logic**:
- Service-specific events (e.g., `episode_stored`, `plan_generated`)

### Actionable Events

Events that may trigger automated responses are logged with special labels:

```python
event_logger.log_event(
    "high_error_rate_detected",
    category="performance",
    actionable=True,
    severity="high",
    metadata={
        "error_rate": 0.15,
        "threshold": 0.1,
        "service": "episodic-memory"
    }
)
```

**JSON Output**:
```json
{
  "timestamp": "2025-11-16T12:00:00.123456Z",
  "level": "WARNING",
  "service": "episodic-memory",
  "event": "high_error_rate_detected",
  "category": "performance",
  "actionable": true,
  "severity": "high",
  "error_rate": 0.15,
  "threshold": 0.1
}
```

**Retrieve via API**:
```bash
curl "http://localhost:8012/api/v1/events/actionable?window_minutes=60"
```

### Querying Logs with LogQL

#### Basic Queries

```logql
# All logs from a service
{service="episodic-memory"}

# Error logs only
{service="episodic-memory"} | json | level="ERROR"

# Logs containing "timeout"
{service="episodic-memory"} |= "timeout"

# Actionable events
{actionable="true"}

# High severity actionable events
{actionable="true"} | json | severity="high"
```

#### Advanced Queries

```logql
# Error rate over time
rate({level="ERROR"}[5m])

# Count of events by service
count_over_time({service=~".+"}[5m]) by (service)

# Average duration from JSON field
avg_over_time({service="episodic-memory"} | json | unwrap duration [5m])
```

## Dashboards

### Pre-configured Grafana Dashboards

Access at `http://localhost:3000/dashboards`

#### O-RAG System Overview

- System-wide metrics across all tiers
- Request rate, error rate, latency for each tier
- Service health status
- Resource utilization

#### Service-Specific Dashboards

Individual dashboards for each service:
- Request metrics (rate, errors, duration)
- Service-specific metrics
- Recent error logs
- Health status history

#### Tier-Based Dashboards

Dashboards for each functional tier:
- **Memory Tier Dashboard**: Working, Episodic, Semantic memory
- **Orchestration Dashboard**: Memory Manager, Meta-Planner, Executor
- **Intelligence Dashboard**: Consolidation, Distillation

### Creating Custom Dashboards

1. Navigate to Grafana → Dashboards → New Dashboard
2. Add panels with Prometheus queries
3. Configure visualizations (graphs, gauges, tables)
4. Add log panels with Loki queries
5. Save dashboard with appropriate name

**Example Panel Query**:
```promql
rate(http_requests_total{tier="memory"}[5m])
```

## Alerting

### Alert Rules

Alert rules are defined in `monitoring/prometheus/rules/*.yml`.

**Example Rule**:
```yaml
groups:
  - name: service_health
    interval: 15s
    rules:
      - alert: ServiceDown
        expr: service_up == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "Service {{ $labels.service }} is down"
          description: "Service {{ $labels.service }} has been down for more than 1 minute."

      - alert: HighErrorRate
        expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.1
        for: 2m
        labels:
          severity: warning
        annotations:
          summary: "High error rate on {{ $labels.service }}"
          description: "Service {{ $labels.service }} has error rate > 10% for 2 minutes."
```

### Alertmanager

Alerts are sent to Alertmanager at `http://localhost:9093`.

**Configuration**: `monitoring/alertmanager/alertmanager.yml`

**Features**:
- Alert grouping and deduplication
- Routing to different receivers
- Silencing and inhibition rules
- Notification channels (email, Slack, PagerDuty, etc.)

### Viewing Active Alerts

**Prometheus**:
```bash
curl http://localhost:9090/api/v1/alerts
```

**Alertmanager**:
```bash
curl http://localhost:9093/api/v2/alerts
```

**Grafana**:
Navigate to Alerting → Alert Rules

## Troubleshooting

### Service Not Reporting Metrics

**Symptoms**: Service not appearing in Prometheus targets

**Solutions**:
1. Check service is running: `docker ps | grep <service-name>`
2. Verify `/metrics` endpoint: `curl http://localhost:<port>/metrics`
3. Check Prometheus targets: `http://localhost:9090/targets`
4. Verify Prometheus config includes service scrape config
5. Check Docker network connectivity

### High Error Rates

**Symptoms**: `http_requests_total{status=~"5.."}` counter increasing rapidly

**Solutions**:
1. Check service logs: `docker logs <service-name>`
2. Query errors in Loki: `{service="<name>"} | json | level="ERROR"`
3. Check actionable events: `curl http://localhost:8012/api/v1/events/actionable`
4. Verify dependencies are healthy (Redis, Milvus, etc.)
5. Check resource utilization (CPU, memory)

### Logs Not Appearing in Loki

**Symptoms**: No logs visible in Grafana Explore

**Solutions**:
1. Verify Promtail is running: `docker ps | grep promtail`
2. Check Promtail logs: `docker logs orag-promtail`
3. Verify Loki is reachable: `curl http://localhost:3100/ready`
4. Check service is emitting logs to stdout/stderr
5. Verify logs are JSON-formatted

### Monitoring Aggregator Returning Errors

**Symptoms**: API requests to port 8012 fail or return errors

**Solutions**:
1. Check aggregator logs: `docker logs orag-monitoring-aggregator`
2. Verify Prometheus is reachable: `curl http://prometheus:9090/-/healthy`
3. Verify Loki is reachable: `curl http://loki:3100/ready`
4. Check aggregator health: `curl http://localhost:8012/health`
5. Disable caching: Set `MONITOR_AGGREGATION__CACHE_ENABLED=false`

### Missing Data in Dashboards

**Symptoms**: Grafana dashboards show no data or partial data

**Solutions**:
1. Verify data source is configured: Grafana → Data Sources
2. Test Prometheus query in Prometheus UI first
3. Check time range in dashboard (default may be too narrow)
4. Verify services are being scraped by Prometheus
5. Check for gaps in metrics collection

### High Memory Usage

**Symptoms**: Prometheus or Loki consuming excessive memory

**Solutions**:
1. Reduce retention period (default: 30 days for Prometheus)
2. Adjust scrape interval (default: 15s)
3. Reduce number of metrics/labels (avoid high-cardinality labels)
4. Configure resource limits in docker-compose.yml
5. Enable metric relabeling to drop unnecessary metrics

## Best Practices

### Metrics

1. **Label cardinality**: Avoid high-cardinality labels (e.g., UUIDs, timestamps)
2. **Naming conventions**: Use consistent metric naming (`<component>_<metric>_<unit>`)
3. **Instrument key operations**: Track business-critical operations
4. **Use histograms for latencies**: Enables percentile calculations

### Logging

1. **Structured logs only**: Always use JSON format
2. **Include context**: Add relevant fields to every log statement
3. **Log at appropriate levels**: Don't over-log at INFO level
4. **Use actionable events**: Mark events that require automated responses

### Monitoring

1. **Monitor SLIs**: Track Service Level Indicators (latency, error rate, throughput)
2. **Set meaningful alerts**: Alert on symptoms, not causes
3. **Avoid alert fatigue**: Set appropriate thresholds and for durations
4. **Dashboard organization**: Group related metrics, use consistent layouts

### Performance

1. **Use caching**: Monitoring Aggregator caches data (60s TTL)
2. **Limit query ranges**: Query smaller time windows for better performance
3. **Optimize PromQL**: Use recording rules for expensive queries
4. **Aggregate when possible**: Use tier-level metrics instead of service-level

## Additional Resources

- **Prometheus Documentation**: https://prometheus.io/docs/
- **Grafana Documentation**: https://grafana.com/docs/
- **Loki Documentation**: https://grafana.com/docs/loki/
- **PromQL Tutorial**: https://prometheus.io/docs/prometheus/latest/querying/basics/
- **LogQL Tutorial**: https://grafana.com/docs/loki/latest/logql/

## Internal References

- **Monitoring Aggregator README**: `services/monitoring_aggregator_service/README.md`
- **Service Template**: `shared/templates/service_monitoring_template.py`
- **Template Documentation**: `shared/templates/README.md`
- **Comprehensive Reference**: `documentation/COMPREHENSIVE_REFERENCE.md`
- **Development History**: `GEMINI.md` (Session 7, Session 8)
