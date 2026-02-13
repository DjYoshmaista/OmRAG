# Monitoring Quick Reference

**Fast reference for O-RAG monitoring system**

## Quick Access URLs

```
Prometheus:            http://localhost:9090
Grafana:               http://localhost:3000 (admin/admin)
Loki:                  http://localhost:3100
Monitoring Aggregator: http://localhost:8012
```

## Service Ports

| Service | Port | Tier |
|---------|------|------|
| vector-store | 8001 | storage |
| embedding | 8002 | ml |
| working-memory | 8003 | memory |
| episodic-memory | 8004 | memory |
| semantic-memory | 8005 | memory |
| caching | 8006 | infrastructure |
| memory-manager | 8007 | orchestration |
| consolidation | 8008 | intelligence |
| distillation | 8009 | intelligence |
| meta-planner | 8010 | orchestration |
| executor | 8011 | orchestration |
| monitoring-aggregator | 8012 | monitoring |

## Common Commands

### Check Service Health

```bash
# All services
for port in {8001..8012}; do
  curl -s http://localhost:$port/health | jq -c '{port:'$port',status:.status}'
done

# Single service
curl http://localhost:8004/health | jq
```

### Get Metrics

```bash
# Single service
curl http://localhost:8004/metrics

# All metrics via Prometheus
curl http://localhost:9090/api/v1/query?query=up
```

### System Overview

```bash
# Complete system overview
curl http://localhost:8012/api/v1/overview | jq

# Specific tier
curl http://localhost:8012/api/v1/tiers/memory | jq

# Specific service
curl http://localhost:8012/api/v1/services/episodic-memory | jq
```

### Actionable Events

```bash
# Last hour
curl "http://localhost:8012/api/v1/events/actionable?window_minutes=60" | jq

# Last 24 hours
curl "http://localhost:8012/api/v1/events/actionable?window_minutes=1440" | jq
```

### System Health

```bash
curl http://localhost:8012/api/v1/health/system | jq
```

## Common PromQL Queries

### Request Rate

```promql
# By service
rate(http_requests_total[5m])

# By tier
sum(rate(http_requests_total[5m])) by (tier)

# Total system
sum(rate(http_requests_total[5m]))
```

### Error Rate

```promql
# By service
rate(http_requests_total{status=~"5.."}[5m])

# Error percentage
(sum(rate(http_requests_total{status=~"5.."}[5m])) by (service)
 /
 sum(rate(http_requests_total[5m])) by (service)) * 100
```

### Latency

```promql
# 95th percentile
histogram_quantile(0.95,
  rate(http_request_duration_seconds_bucket[5m])
)

# 99th percentile
histogram_quantile(0.99,
  rate(http_request_duration_seconds_bucket[5m])
)

# Average
rate(http_request_duration_seconds_sum[5m])
/
rate(http_request_duration_seconds_count[5m])
```

### Service Health

```promql
# All services
service_up

# Unhealthy services
service_up == 0

# Healthy services count
count(service_up == 1)
```

## Common LogQL Queries

### Basic Queries

```logql
# All logs from service
{service="episodic-memory"}

# Error logs
{service="episodic-memory"} | json | level="ERROR"

# Specific event
{service="episodic-memory"} | json | event="episode_stored"

# All errors across services
{level="ERROR"}
```

### Advanced Queries

```logql
# Error rate
rate({level="ERROR"}[5m])

# Count by service
count_over_time({service=~".+"}[5m]) by (service)

# Average duration
avg_over_time({service="episodic-memory"} | json | unwrap duration [5m])

# Actionable events
{actionable="true"}

# High severity events
{actionable="true"} | json | severity="high"
```

## Custom Queries via API

### PromQL via Aggregator

```bash
curl -X POST http://localhost:8012/api/v1/query/metrics \
  -H "Content-Type: application/json" \
  -d '{
    "query": "rate(http_requests_total{service=\"episodic-memory\"}[5m])"
  }' | jq
```

### LogQL via Aggregator

```bash
curl -X POST http://localhost:8012/api/v1/query/logs \
  -H "Content-Type: application/json" \
  -d '{
    "query": "{service=\"episodic-memory\"} | json | level=\"ERROR\"",
    "limit": 50
  }' | jq
```

## Docker Commands

### Check Container Status

```bash
# All O-RAG containers
docker ps --filter "name=orag-"

# Specific service
docker logs orag-episodic-memory

# Follow logs
docker logs -f orag-episodic-memory

# Last 100 lines
docker logs --tail 100 orag-episodic-memory
```

### Restart Services

```bash
# Single service
docker restart orag-episodic-memory

# All services
docker-compose restart

# Monitoring stack
docker restart orag-prometheus orag-grafana orag-loki
```

## Troubleshooting

### Service Not Responding

```bash
# 1. Check if running
docker ps | grep orag-episodic-memory

# 2. Check logs
docker logs orag-episodic-memory --tail 50

# 3. Check health
curl http://localhost:8004/health

# 4. Restart
docker restart orag-episodic-memory
```

### No Metrics in Prometheus

```bash
# 1. Check Prometheus targets
curl http://localhost:9090/api/v1/targets | jq '.data.activeTargets[] | select(.health != "up")'

# 2. Check service metrics endpoint
curl http://localhost:8004/metrics

# 3. Check Prometheus logs
docker logs orag-prometheus --tail 50
```

### No Logs in Loki

```bash
# 1. Check Loki health
curl http://localhost:3100/ready

# 2. Check Promtail
docker logs orag-promtail --tail 50

# 3. Verify service is logging
docker logs orag-episodic-memory | jq
```

### Monitoring Aggregator Errors

```bash
# 1. Check aggregator health
curl http://localhost:8012/health | jq

# 2. Check logs
docker logs orag-monitoring-aggregator --tail 50

# 3. Verify Prometheus/Loki connectivity
curl http://prometheus:9090/-/healthy
curl http://loki:3100/ready
```

## Alert Examples

### Service Down

```yaml
- alert: ServiceDown
  expr: service_up == 0
  for: 1m
  labels:
    severity: critical
  annotations:
    summary: "Service {{ $labels.service }} is down"
```

### High Error Rate

```yaml
- alert: HighErrorRate
  expr: |
    (sum(rate(http_requests_total{status=~"5.."}[5m])) by (service)
     /
     sum(rate(http_requests_total[5m])) by (service)) > 0.1
  for: 2m
  labels:
    severity: warning
  annotations:
    summary: "High error rate on {{ $labels.service }}"
```

### High Latency

```yaml
- alert: HighLatency
  expr: |
    histogram_quantile(0.95,
      rate(http_request_duration_seconds_bucket[5m])
    ) > 1.0
  for: 5m
  labels:
    severity: warning
  annotations:
    summary: "High latency on {{ $labels.service }}"
```

## Python Examples

### Query Aggregator

```python
import httpx
import asyncio

async def get_system_overview():
    async with httpx.AsyncClient() as client:
        response = await client.get("http://localhost:8012/api/v1/overview")
        return response.json()

asyncio.run(get_system_overview())
```

### Get Actionable Events

```python
async def get_critical_events():
    async with httpx.AsyncClient() as client:
        response = await client.get(
            "http://localhost:8012/api/v1/events/actionable",
            params={"window_minutes": 60}
        )
        events = response.json()
        for event in events["events"]:
            print(f"[{event['timestamp']}] {event['message']}")

asyncio.run(get_critical_events())
```

### Custom Metric Query

```python
async def query_error_rate():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8012/api/v1/query/metrics",
            json={
                "query": "rate(http_requests_total{status=~\"5..\"}[5m])"
            }
        )
        return response.json()

asyncio.run(query_error_rate())
```

## Files and Locations

### Configuration

```
monitoring/prometheus/prometheus.yml    - Prometheus config
monitoring/prometheus/rules/*.yml       - Alert rules
monitoring/grafana/provisioning/        - Grafana dashboards
monitoring/loki/loki-config.yml        - Loki config
monitoring/promtail/promtail-config.yml - Promtail config
monitoring/alertmanager/alertmanager.yml - Alertmanager config
```

### Service Monitoring Code

```
services/*/main.py                     - Monitoring integration
shared/utils/python/metrics.py         - Metric definitions
shared/utils/python/logging_config.py  - Logging setup
```

### Templates

```
shared/templates/service_monitoring_template.py  - Service template
shared/templates/README.md                       - Template guide
```

### Documentation

```
documentation/MONITORING_GUIDE.md                - Complete guide
documentation/MONITORING_INTEGRATION_SUMMARY.md  - Integration summary
documentation/MONITORING_QUICK_REFERENCE.md      - This file
```

## Key Metrics

| Metric | Type | Description |
|--------|------|-------------|
| `http_requests_total` | Counter | Total HTTP requests |
| `http_request_duration_seconds` | Histogram | Request latency |
| `http_requests_in_progress` | Gauge | In-flight requests |
| `service_up` | Gauge | Service health (1=healthy, 0=unhealthy) |
| `service_info` | Gauge | Service metadata |

## Standard Labels

| Label | Values | Description |
|-------|--------|-------------|
| `service` | vector-store, embedding, etc. | Service name |
| `tier` | storage, ml, memory, etc. | Service tier |
| `method` | GET, POST, PUT, DELETE | HTTP method |
| `endpoint` | /api/v1/store, etc. | API endpoint |
| `status` | 200, 404, 500, etc. | HTTP status code |

## Log Levels

| Level | Usage |
|-------|-------|
| DEBUG | Detailed debugging (disabled in production) |
| INFO | Normal operational events |
| WARNING | Unexpected but handled events |
| ERROR | Error events requiring attention |
| CRITICAL | Critical failures requiring immediate action |

---

For complete documentation, see `documentation/MONITORING_GUIDE.md`
