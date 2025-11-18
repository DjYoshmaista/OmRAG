#!/usr/bin/env python3
"""
Automated monitoring integration script for O-RAG services.

This script automatically adds monitoring infrastructure to all O-RAG services.
"""

import os
import re
from pathlib import Path
from typing import Dict, List, Tuple

# Service metadata
SERVICES = {
    "vector_store_service": {"name": "vector-store", "tier": "storage", "port": 8001},
    "embedding_service": {"name": "embedding", "tier": "ml", "port": 8002},
    "working_memory_service": {"name": "working-memory", "tier": "memory", "port": 8003},
    "semantic_memory_service": {"name": "semantic-memory", "tier": "memory", "port": 8005},
    "caching_service": {"name": "caching", "tier": "infrastructure", "port": 8006},
    "memory_manager_service": {"name": "memory-manager", "tier": "orchestration", "port": 8007},
    "consolidation_service": {"name": "consolidation", "tier": "intelligence", "port": 8008},
    "distillation_service": {"name": "distillation", "tier": "intelligence", "port": 8009},
    "meta_planner_service": {"name": "meta-planner", "tier": "orchestration", "port": 8010},
    "executor_service": {"name": "executor", "tier": "orchestration", "port": 8011},
}

MONITORING_IMPORTS = '''# Import shared monitoring utilities
import sys
import os
import time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../shared/utils/python"))
from shared.utils.python import (
    configure_logging,
    get_logger,
    EventLogger,
    get_metrics,
    get_metrics_content_type,
    set_service_info,
    set_service_health,
    # Metrics
    HTTP_REQUESTS_TOTAL,
    HTTP_REQUEST_DURATION_SECONDS,
    HTTP_REQUESTS_IN_PROGRESS,
)
'''

def get_logging_config(service_name: str, tier: str) -> str:
    """Generate logging configuration."""
    return f'''
# Configure structured logging
configure_logging(
    service_name="{service_name}",
    log_level="INFO",
    json_logs=True
)

logger = get_logger(__name__)
event_logger = EventLogger("{service_name}")

# Set service info
set_service_info("{service_name}", "1.0.0", tier="{tier}")
set_service_health("{service_name}", True)
'''

def get_metrics_middleware(service_name: str) -> str:
    """Generate metrics middleware."""
    return f'''
@web.middleware
async def metrics_middleware(request, handler):
    """Middleware to track HTTP request metrics."""
    if request.path == "/metrics":
        return await handler(request)

    method = request.method
    endpoint = request.path

    HTTP_REQUESTS_IN_PROGRESS.labels(
        service="{service_name}",
        method=method,
        endpoint=endpoint
    ).inc()

    start_time = time.time()
    status = 500

    try:
        response = await handler(request)
        status = response.status
        return response
    except Exception as e:
        logger.error("request_failed", method=method, endpoint=endpoint, error=str(e))
        raise
    finally:
        duration = time.time() - start_time

        HTTP_REQUEST_DURATION_SECONDS.labels(
            service="{service_name}",
            method=method,
            endpoint=endpoint
        ).observe(duration)

        HTTP_REQUESTS_TOTAL.labels(
            service="{service_name}",
            method=method,
            endpoint=endpoint,
            status=str(status)
        ).inc()

        HTTP_REQUESTS_IN_PROGRESS.labels(
            service="{service_name}",
            method=method,
            endpoint=endpoint
        ).dec()

        logger.info("request_completed", method=method, endpoint=endpoint, status=status, duration=duration)
'''

def get_health_endpoint(service_name: str) -> str:
    """Generate health endpoint."""
    return f'''    async def health_check(self, request: web.Request) -> web.Response:
        """Health check endpoint."""
        try:
            is_healthy = True  # Add actual health checks
            set_service_health("{service_name}", is_healthy)

            return web.json_response({{
                "status": "healthy" if is_healthy else "unhealthy",
                "service": "{service_name}",
                "version": "1.0.0",
            }})
        except Exception as e:
            logger.error("health_check_failed", error=str(e))
            event_logger.health_check_failed(dependency="unknown", error=str(e))
            return web.json_response({{
                "status": "unhealthy",
                "error": str(e)
            }}, status=503)
'''

def get_metrics_endpoint() -> str:
    """Generate metrics endpoint."""
    return '''    async def metrics(self, request: web.Request) -> web.Response:
        """Prometheus metrics endpoint."""
        metrics_output = get_metrics()
        return web.Response(
            body=metrics_output,
            content_type=get_metrics_content_type()
        )
'''

def process_service(service_dir: str, service_name: str, tier: str) -> bool:
    """Process a single service to add monitoring."""
    main_py = Path(service_dir) / "main.py"

    if not main_py.exists():
        print(f"  ❌ {main_py} not found, skipping")
        return False

    print(f"  📝 Processing {main_py}")

    with open(main_py, 'r') as f:
        content = f.read()

    # Check if already integrated
    if "from shared.utils.python import" in content and "configure_logging" in content:
        print(f"  ✅ Already integrated, skipping")
        return True

    # Backup original
    backup_path = main_py.with_suffix('.py.backup')
    with open(backup_path, 'w') as f:
        f.write(content)
    print(f"  💾 Backed up to {backup_path}")

    # Add monitoring imports after other imports
    if "import structlog" in content:
        # Replace old structlog config
        content = re.sub(
            r'import structlog.*?logger = structlog\.get_logger\(\)',
            MONITORING_IMPORTS + get_logging_config(service_name, tier),
            content,
            flags=re.DOTALL
        )
    else:
        # Add after first set of imports
        import_end = content.find('\n\n', content.find('import'))
        if import_end != -1:
            content = (
                content[:import_end] + '\n' +
                MONITORING_IMPORTS +
                get_logging_config(service_name, tier) +
                content[import_end:]
            )

    # Add metrics middleware before class definition
    class_match = re.search(r'class \w+Service:', content)
    if class_match:
        insert_pos = class_match.start()
        content = (
            content[:insert_pos] +
            get_metrics_middleware(service_name) + '\n\n' +
            content[insert_pos:]
        )

    # Update Application initialization to include middleware
    content = re.sub(
        r'self\.app = web\.Application\(\)',
        'self.app = web.Application(middlewares=[metrics_middleware])',
        content
    )

    # Add /metrics route
    if '_setup_routes' in content and 'add_get("/metrics"' not in content:
        setup_routes_match = re.search(r'def _setup_routes\(self\):.*?(?=\n    def|\n    async def|$)', content, re.DOTALL)
        if setup_routes_match:
            routes_section = setup_routes_match.group(0)
            # Add /metrics route after /health
            if '"/health"' in routes_section:
                routes_section = routes_section.replace(
                    'add_get("/health", self.health_check)',
                    'add_get("/health", self.health_check)\n        self.app.router.add_get("/metrics", self.metrics)'
                )
                content = content[:setup_routes_match.start()] + routes_section + content[setup_routes_match.end():]

    # Write updated content
    with open(main_py, 'w') as f:
        f.write(content)

    print(f"  ✅ Integration complete")
    return True

def main():
    """Main integration process."""
    print("="*70)
    print("O-RAG Automated Monitoring Integration")
    print("="*70)

    base_dir = Path(__file__).parent.parent / "services"

    if not base_dir.exists():
        print(f"❌ Services directory not found: {base_dir}")
        return

    success_count = 0
    total_count = len(SERVICES)

    for service_dir, meta in SERVICES.items():
        service_path = base_dir / service_dir
        print(f"\n📦 Processing {meta['name']} ({service_dir})")

        if not service_path.exists():
            print(f"  ⚠️  Directory not found: {service_path}")
            continue

        if process_service(service_path, meta['name'], meta['tier']):
            success_count += 1

    print("\n" + "="*70)
    print(f"✅ Integration complete: {success_count}/{total_count} services updated")
    print("="*70)

    print("\n📋 Next steps:")
    print("  1. Review the changes in each service's main.py")
    print("  2. Add metrics endpoint method to each service class")
    print("  3. Update health_check methods with proper health checks")
    print("  4. Add operation-specific metrics tracking")
    print("  5. Test each service's /health and /metrics endpoints")

if __name__ == "__main__":
    main()
