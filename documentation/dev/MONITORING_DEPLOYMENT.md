# Monitoring Stack Deployment Guide

This guide covers deploying and verifying the complete O-RAG monitoring stack.

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Prerequisites](#prerequisites)
3. [Deployment](#deployment)
4. [Verification](#verification)
5. [Accessing Services](#accessing-services)
6. [Troubleshooting](#troubleshooting)

## Architecture Overview

The monitoring stack consists of:

- **Prometheus**: Metrics collection and storage
- **Grafana**: Metrics visualization and dashboards
- **Loki**: Log aggregation
- **Promtail**: Log shipping
- **AlertManager**: Alert routing and notification
- **Redis Exporter**: Redis metrics
- **Service Metrics**: Each of 12 O-RAG services exposes /metrics

### Data Flow

```
Service → /metrics → Prometheus → Grafana
   ↓
structlog JSON logs → Promtail → Loki → Grafana
   ↓
Prometheus Alerts → AlertManager → Notifications
```

## Prerequisites

- Docker and Docker Compose installed
- Ports 3000, 9090, 9093, 3100, 8001-8011 available
- At least 4GB RAM available for the stack

## Deployment

### Step 1: Start the Monitoring Stack

```bash
cd /path/to/OmRAG

# Start all services including monitoring
docker-compose up -d

# Or start monitoring services only
docker-compose up -d prometheus grafana loki promtail alertmanager redis-exporter
```

### Step 2: Wait for Services to Initialize

```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs -f grafana
docker-compose logs -f prometheus
docker-compose logs -f loki
```

### Step 3: Verify Containers are Running

```bash
# Should see all monitoring containers
docker ps | grep orag

# Expected containers:
# - orag-prometheus
# - orag-grafana
# - orag-loki
# - orag-promtail
# - orag-alertmanager
# - orag-redis-exporter
```

## Verification

### Automated Verification

Run the integration test suite:

```bash
# Install test dependencies
cd tests/integration
pip install pytest pytest-asyncio httpx

# Run monitoring stack tests
pytest test_monitoring_stack.py -v

# Run specific tests
pytest test_monitoring_stack.py::test_prometheus_up -v
pytest test_monitoring_stack.py::test_grafana_datasources -v
pytest test_monitoring_stack.py::test_end_to_end_monitoring_flow -v
```

### Manual Verification

#### 1. Check Prometheus

```bash
# Test Prometheus health
curl http://localhost:9090/-/healthy

# View Prometheus UI
open http://localhost:9090

# Query metrics via API
curl 'http://localhost:9090/api/v1/query?query=up'

# Check targets
curl http://localhost:9090/api/v1/targets

# Check alert rules
curl http://localhost:9090/api/v1/rules
```

Expected targets:
- prometheus (self)
- All 12 O-RAG services (if running)
- redis-exporter
- milvus

#### 2. Check Grafana

```bash
# Test Grafana health
curl http://localhost:3000/api/health

# Login: http://localhost:3000
# Username: admin
# Password: admin

# Check datasources via API
curl -u admin:admin http://localhost:3000/api/datasources

# Check dashboards
curl -u admin:admin http://localhost:3000/api/search?type=dash-db
```

Verify in UI:
1. Navigate to Configuration → Data Sources
2. Should see "Prometheus" (default) and "Loki"
3. Click "Test" on each - should show green checkmark

#### 3. Check Loki

```bash
# Test Loki health
curl http://localhost:3100/ready

# Check labels
curl http://localhost:3100/loki/api/v1/labels

# Query logs
curl -G -s "http://localhost:3100/loki/api/v1/query" \
  --data-urlencode 'query={service=~".+"}' | jq
```

#### 4. Check AlertManager

```bash
# Test AlertManager health
curl http://localhost:9093/-/healthy

# View configuration
curl http://localhost:9093/api/v1/status

# View active alerts
curl http://localhost:9093/api/v1/alerts
```

#### 5. Check Service Metrics

```bash
# Check each service's /metrics endpoint
for port in 8001 8002 8003 8004 8005 8006 8007 8008 8009 8010 8011; do
  echo "Checking port $port..."
  curl -s "http://localhost:$port/metrics" | head -20
done

# Check specific service
curl http://localhost:8011/metrics | grep -E "service_up|http_requests_total"

# Check health endpoint
curl http://localhost:8011/health | jq
```

## Accessing Services

### Prometheus

**URL**: http://localhost:9090

**Usage**:
1. Go to Status → Targets to see all scraped services
2. Go to Alerts to see active alerts
3. Use Graph tab to query metrics

**Example Queries**:

```promql
# Service health
service_up

# Request rate per service
sum(rate(http_requests_total[5m])) by (service)

# 95th percentile latency
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket[5m]))

# Error rate
rate(errors_total{severity="error"}[5m])

# LLM token usage
sum(rate(llm_tokens_used_total[1h])) by (provider, model)

# Memory operations
sum(rate(memory_operations_total[5m])) by (memory_type, operation)
```

### Grafana

**URL**: http://localhost:3000
**Login**: admin / admin

**Pre-configured Content**:
- Datasource: Prometheus (default)
- Datasource: Loki
- Dashboard: O-RAG System Overview

**Using Grafana**:

1. **View Dashboards**:
   - Go to Dashboards → Browse
   - Open "O-RAG System Overview"
   - View service health, request rates, latencies, errors

2. **Explore Metrics**:
   - Go to Explore
   - Select Prometheus datasource
   - Enter PromQL queries
   - Visualize results

3. **Explore Logs**:
   - Go to Explore
   - Select Loki datasource
   - Enter LogQL queries
   - Filter and search logs

**LogQL Examples**:

```logql
# All logs from a service
{service="episodic-memory"}

# Error logs
{service="episodic-memory"} |= "error"

# Actionable events
{actionable="true"}

# High latency events
{event_type="high_latency"}

# Logs with request context
{request_id="12345"}

# JSON field extraction
{service="executor"} | json | duration > 1
```

4. **Create Alerts**:
   - Go to Alerting → Alert rules
   - Create new alert
   - Set query and conditions
   - Configure notification channel

### Loki

**URL**: http://localhost:3100

**Direct API Access**:

```bash
# Query logs
curl -G http://localhost:3100/loki/api/v1/query \
  --data-urlencode 'query={service="executor"}' \
  --data-urlencode 'limit=10' | jq

# Query range
curl -G http://localhost:3100/loki/api/v1/query_range \
  --data-urlencode 'query={service="executor"}' \
  --data-urlencode 'start=1h' | jq

# Get log labels
curl http://localhost:3100/loki/api/v1/labels | jq

# Get label values
curl http://localhost:3100/loki/api/v1/label/service/values | jq
```

### AlertManager

**URL**: http://localhost:9093

**Using AlertManager**:
1. View active alerts
2. Silence alerts
3. Configure notification receivers

**API Examples**:

```bash
# Get alerts
curl http://localhost:9093/api/v1/alerts | jq

# Create silence
curl -X POST http://localhost:9093/api/v1/silences \
  -H "Content-Type: application/json" \
  -d '{
    "matchers": [
      {"name": "alertname", "value": "HighErrorRate", "isRegex": false}
    ],
    "startsAt": "2024-01-01T00:00:00Z",
    "endsAt": "2024-01-01T12:00:00Z",
    "createdBy": "admin",
    "comment": "Planned maintenance"
  }' | jq
```

## Troubleshooting

### Prometheus Not Scraping Services

**Symptoms**: Targets show as "Down" in Prometheus

**Solutions**:
1. Verify services are running: `docker-compose ps`
2. Check service /metrics endpoint: `curl http://localhost:8001/metrics`
3. Check Prometheus logs: `docker-compose logs prometheus`
4. Verify network connectivity: `docker-compose exec prometheus ping vector-store-service`

### Grafana Datasource Connection Failed

**Symptoms**: Datasource test fails with "Bad Gateway" or timeout

**Solutions**:
1. Verify Prometheus is running: `curl http://localhost:9090/-/healthy`
2. Check Grafana logs: `docker-compose logs grafana`
3. Verify datasource URL in Grafana points to `http://prometheus:9090`
4. Restart Grafana: `docker-compose restart grafana`

### No Logs in Loki

**Symptoms**: Loki queries return no results

**Solutions**:
1. Verify Promtail is running: `docker-compose ps promtail`
2. Check Promtail logs: `docker-compose logs promtail`
3. Verify Docker socket access: `docker-compose exec promtail ls /var/lib/docker/containers`
4. Check Loki ingestion: `curl http://localhost:3100/ready`

### Services Not Outputting Structured Logs

**Symptoms**: Logs in Loki are not JSON formatted

**Solutions**:
1. Verify service is using `configure_logging(json_logs=True)`
2. Check service logs: `docker-compose logs <service-name>`
3. Ensure structlog is installed in service
4. Verify import: `from shared.utils.python import configure_logging, get_logger`

### High Memory Usage

**Symptoms**: Docker uses excessive memory

**Solutions**:
1. Reduce retention periods in prometheus.yml and loki-config.yml
2. Limit Prometheus storage: `--storage.tsdb.retention.time=7d`
3. Reduce log retention in Loki: `retention_period: 168h`
4. Limit query results: Set lower `max_query_series` in Loki

### Alerts Not Firing

**Symptoms**: Expected alerts don't appear in AlertManager

**Solutions**:
1. Verify alert rules are loaded: `curl http://localhost:9090/api/v1/rules`
2. Check rule evaluation: Look for "firing" state in Prometheus UI
3. Verify AlertManager configuration: `curl http://localhost:9093/api/v1/status`
4. Check AlertManager logs: `docker-compose logs alertmanager`

### Missing Metrics

**Symptoms**: Specific metrics don't appear in Prometheus

**Solutions**:
1. Verify metric is exported: `curl http://localhost:8001/metrics | grep metric_name`
2. Check metric is being incremented in code
3. Verify label names match queries
4. Wait for scrape interval (15 seconds)

## Health Checks

Run these commands to verify the entire stack:

```bash
#!/bin/bash
# health_check.sh

echo "=== Prometheus ==="
curl -s http://localhost:9090/-/healthy && echo "✓ Healthy" || echo "✗ Failed"

echo "=== Grafana ==="
curl -s http://localhost:3000/api/health | jq -r '.database' && echo "✓ Healthy" || echo "✗ Failed"

echo "=== Loki ==="
curl -s http://localhost:3100/ready && echo "✓ Healthy" || echo "✗ Failed"

echo "=== AlertManager ==="
curl -s http://localhost:9093/-/healthy && echo "✓ Healthy" || echo "✗ Failed"

echo "=== Redis Exporter ==="
curl -s http://localhost:9121/metrics > /dev/null && echo "✓ Healthy" || echo "✗ Failed"

echo "=== Service Metrics ==="
for port in 8001 8002 8003 8004 8005 8006 8007 8008 8009 8010 8011; do
  curl -s "http://localhost:$port/metrics" > /dev/null && \
    echo "✓ Port $port" || echo "✗ Port $port"
done
```

## Performance Tuning

### Prometheus

Edit `monitoring/prometheus/prometheus.yml`:

```yaml
global:
  scrape_interval: 15s  # Increase to 30s to reduce load
  evaluation_interval: 15s  # Increase to 30s
```

### Loki

Edit `monitoring/loki/loki-config.yml`:

```yaml
limits_config:
  retention_period: 168h  # Reduce from 720h (30d) to 7d
  max_query_series: 50000  # Reduce from 100000

compactor:
  retention_enabled: true
  retention_delete_delay: 1h  # Reduce from 2h
```

### Grafana

Reduce dashboard refresh rate:
1. Open dashboard
2. Click time range picker
3. Set refresh interval to 1m instead of 30s

## Backup and Restore

### Backup Prometheus Data

```bash
# Stop Prometheus
docker-compose stop prometheus

# Backup data directory
docker run --rm -v orag_prometheus_data:/data -v $(pwd):/backup \
  alpine tar czf /backup/prometheus-backup.tar.gz -C /data .

# Restart Prometheus
docker-compose start prometheus
```

### Backup Grafana Dashboards

```bash
# Export all dashboards
for dash in $(curl -s -u admin:admin http://localhost:3000/api/search?type=dash-db | jq -r '.[] | .uid'); do
  curl -s -u admin:admin http://localhost:3000/api/dashboards/uid/$dash | \
    jq '.dashboard' > "grafana-dashboard-$dash.json"
done
```

### Restore

```bash
# Restore Prometheus
docker run --rm -v orag_prometheus_data:/data -v $(pwd):/backup \
  alpine tar xzf /backup/prometheus-backup.tar.gz -C /data

# Import Grafana dashboard
curl -X POST -u admin:admin http://localhost:3000/api/dashboards/db \
  -H "Content-Type: application/json" \
  -d @grafana-dashboard-xyz.json
```

## Summary

The monitoring stack provides:

✅ **Metrics Collection**: Prometheus scrapes all 12 services every 15s
✅ **Log Aggregation**: Loki ingests structured JSON logs via Promtail
✅ **Visualization**: Grafana dashboards for real-time monitoring
✅ **Alerting**: Prometheus rules + AlertManager for notifications
✅ **Service Health**: /health and /metrics endpoints on all services
✅ **Event-Based Logging**: Actionable events trigger automated responses

Access points:
- Grafana: http://localhost:3000 (admin/admin)
- Prometheus: http://localhost:9090
- Loki: http://localhost:3100
- AlertManager: http://localhost:9093

Next steps:
1. Integrate monitoring into all 12 services (see MONITORING_INTEGRATION_GUIDE.md)
2. Configure alert notification channels (email, Slack, webhooks)
3. Create custom dashboards for specific use cases
4. Set up event-driven automation based on logs
