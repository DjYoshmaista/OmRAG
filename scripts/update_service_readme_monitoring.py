#!/usr/bin/env python3
"""
Update all service READMEs with monitoring integration documentation.

This script automatically adds comprehensive monitoring sections to service
README files, including metrics endpoints, structured logging, and
querying examples.
"""

import os
from pathlib import Path
from typing import Dict

# Service tier mapping
SERVICE_TIERS: Dict[str, str] = {
    "vector_store_service": "storage",
    "embedding_service": "ml",
    "working_memory_service": "memory",
    "episodic_memory_service": "memory",
    "semantic_memory_service": "memory",
    "caching_service": "infrastructure",
    "memory_manager_service": "orchestration",
    "consolidation_service": "intelligence",
    "distillation_service": "intelligence",
    "meta_planner_service": "orchestration",
    "executor_service": "orchestration",
}

# Service name mapping (hyphenated)
SERVICE_NAMES: Dict[str, str] = {
    "vector_store_service": "vector-store",
    "embedding_service": "embedding",
    "working_memory_service": "working-memory",
    "episodic_memory_service": "episodic-memory",
    "semantic_memory_service": "semantic-memory",
    "caching_service": "caching",
    "memory_manager_service": "memory-manager",
    "consolidation_service": "consolidation",
    "distillation_service": "distillation",
    "meta_planner_service": "meta-planner",
    "executor_service": "executor",
}


def generate_monitoring_section(service_dir: str, service_name: str, tier: str) -> str:
    """
    Generate monitoring section for a service README.

    Args:
        service_dir: Service directory name (e.g., "episodic_memory_service")
        service_name: Service name for metrics (e.g., "episodic-memory")
        tier: Service tier (e.g., "memory")

    Returns:
        Monitoring section text
    """
    return f"""## Monitoring

The {service_name.replace('-', ' ').title()} Service includes comprehensive monitoring integration.

### Metrics Endpoint

```http
GET /metrics
```

Exposes Prometheus-formatted metrics including:

**Standard HTTP Metrics**:
- `http_requests_total{{service="{service_name}",method,endpoint,status}}` - Total requests
- `http_request_duration_seconds{{service="{service_name}",method,endpoint}}` - Request latency histogram
- `http_requests_in_progress{{service="{service_name}",method,endpoint}}` - In-progress requests

**Service Health**:
- `service_up{{service="{service_name}"}}` - Health status (1=healthy, 0=unhealthy)
- `service_info{{service="{service_name}",version="1.0.0",tier="{tier}"}}` - Service metadata

### Structured Logging

All logs are emitted in JSON format using `structlog`:

```json
{{
  "timestamp": "2025-11-16T12:00:00.123456Z",
  "level": "INFO",
  "service": "{service_name}",
  "event": "request_processed",
  "endpoint": "/api/v1/endpoint",
  "duration": 0.045,
  "success": true
}}
```

### Actionable Events

Critical events are logged with `actionable=true` for automated response triggers:

```json
{{
  "timestamp": "2025-11-16T12:00:00.123456Z",
  "level": "ERROR",
  "service": "{service_name}",
  "event": "critical_error",
  "category": "error",
  "actionable": true,
  "severity": "high"
}}
```

Retrieve via Monitoring Aggregator:
```bash
curl "http://localhost:8012/api/v1/events/actionable?window_minutes=60"
```

### Viewing Metrics

**Prometheus**: `http://localhost:9090`
```promql
# Request rate
rate(http_requests_total{{service="{service_name}"}}[5m])

# Error rate
rate(http_requests_total{{service="{service_name}",status=~"5.."}}[5m])

# 95th percentile latency
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket{{service="{service_name}"}}[5m]))
```

**Grafana**: `http://localhost:3000` (admin/admin)
- Pre-configured dashboard for {service_name.replace('-', ' ').title()} Service
- {tier.title()} tier overview dashboard
- System-wide overview

**Monitoring Aggregator**: `http://localhost:8012`
```bash
# Get {service_name} metrics
curl http://localhost:8012/api/v1/services/{service_name}

# Get {tier} tier overview
curl http://localhost:8012/api/v1/tiers/{tier}
```

### Log Queries

**Loki/Grafana**: Query logs with LogQL
```logql
# All {service_name} logs
{{service="{service_name}"}}

# Error logs only
{{service="{service_name}"}} | json | level="ERROR"

# Specific events
{{service="{service_name}"}} | json | event="request_processed"

# Average latency
avg_over_time({{service="{service_name}"}} | json | unwrap duration [5m])
```

See `documentation/MONITORING_GUIDE.md` for comprehensive monitoring documentation.
"""


def update_readme(service_dir: str) -> bool:
    """
    Update a service README with monitoring section.

    Args:
        service_dir: Service directory name

    Returns:
        True if updated successfully, False otherwise
    """
    readme_path = Path("services") / service_dir / "README.md"

    if not readme_path.exists():
        print(f"⚠️  README not found: {readme_path}")
        return False

    # Read current README
    content = readme_path.read_text()

    # Check if monitoring section already exists
    if "## Monitoring" in content:
        print(f"✓ {service_dir} already has monitoring section")
        return True

    # Get service info
    service_name = SERVICE_NAMES.get(service_dir)
    tier = SERVICE_TIERS.get(service_dir)

    if not service_name or not tier:
        print(f"⚠️  Service {service_dir} not in mapping")
        return False

    # Generate monitoring section
    monitoring_section = generate_monitoring_section(service_dir, service_name, tier)

    # Find insertion point (before "## Future Enhancements" or at end)
    if "## Future Enhancements" in content:
        # Insert before Future Enhancements
        parts = content.split("## Future Enhancements")
        new_content = parts[0] + monitoring_section + "\n## Future Enhancements" + parts[1]
    else:
        # Append at end
        new_content = content.rstrip() + "\n\n" + monitoring_section

    # Create backup
    backup_path = readme_path.with_suffix(".md.backup")
    readme_path.rename(backup_path)

    # Write updated README
    readme_path.write_text(new_content)

    print(f"✓ Updated {service_dir}/README.md")
    return True


def main():
    """Update all service READMEs with monitoring sections."""
    print("=" * 70)
    print("O-RAG Service README Monitoring Integration")
    print("=" * 70)

    # Change to repo root
    repo_root = Path(__file__).parent.parent
    os.chdir(repo_root)

    print(f"\nWorking directory: {os.getcwd()}\n")

    success_count = 0
    total_count = len(SERVICE_TIERS)

    for service_dir in SERVICE_TIERS.keys():
        if update_readme(service_dir):
            success_count += 1
        print()

    print("=" * 70)
    print(f"Summary: {success_count}/{total_count} READMEs updated")
    print("=" * 70)

    if success_count == total_count:
        print("\n✓ All service READMEs updated successfully!")
        print("\nNext steps:")
        print("1. Review updated READMEs for accuracy")
        print("2. Test monitoring endpoints for each service")
        print("3. Verify metrics appear in Prometheus")
        print("4. Check logs in Loki/Grafana")
    else:
        print("\n⚠️  Some READMEs could not be updated")


if __name__ == "__main__":
    main()
