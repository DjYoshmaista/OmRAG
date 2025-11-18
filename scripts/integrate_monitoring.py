#!/usr/bin/env python3
"""
Script to help integrate monitoring into O-RAG services.

This script provides helper functions and templates for adding Prometheus metrics
and structlog logging to services.
"""

import os
import sys
from pathlib import Path

# Service configuration
SERVICES = {
    "vector-store": {
        "name": "vector-store",
        "path": "services/vector_store_service",
        "tier": "storage",
        "framework": "aiohttp",  # or "fastapi"
    },
    "embedding": {
        "name": "embedding",
        "path": "services/embedding_service",
        "tier": "ml",
        "framework": "aiohttp",
    },
    "working-memory": {
        "name": "working-memory",
        "path": "services/working_memory_service",
        "tier": "memory",
        "framework": "aiohttp",
    },
    "episodic-memory": {
        "name": "episodic-memory",
        "path": "services/episodic_memory_service",
        "tier": "memory",
        "framework": "aiohttp",
        "status": "COMPLETED"  # Example service
    },
    "semantic-memory": {
        "name": "semantic-memory",
        "path": "services/semantic_memory_service",
        "tier": "memory",
        "framework": "aiohttp",
    },
    "caching": {
        "name": "caching",
        "path": "services/caching_service",
        "tier": "infrastructure",
        "framework": "aiohttp",
    },
    "memory-manager": {
        "name": "memory-manager",
        "path": "services/memory_manager_service",
        "tier": "orchestration",
        "framework": "aiohttp",
    },
    "consolidation": {
        "name": "consolidation",
        "path": "services/consolidation_service",
        "tier": "intelligence",
        "framework": "aiohttp",
    },
    "distillation": {
        "name": "distillation",
        "path": "services/distillation_service",
        "tier": "intelligence",
        "framework": "aiohttp",
    },
    "meta-planner": {
        "name": "meta-planner",
        "path": "services/meta_planner_service",
        "tier": "orchestration",
        "framework": "aiohttp",
    },
    "executor": {
        "name": "executor",
        "path": "services/executor_service",
        "tier": "orchestration",
        "framework": "aiohttp",
    },
}


def generate_aiohttp_imports(service_name, tier):
    """Generate imports for aiohttp services."""
    return f'''# Import shared monitoring utilities
import sys
import os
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


def generate_aiohttp_middleware(service_name):
    """Generate metrics middleware for aiohttp."""
    return f'''
@web.middleware
async def metrics_middleware(request, handler):
    """Middleware to track HTTP request metrics."""
    if request.path == "/metrics":
        return await handler(request)

    method = request.method
    endpoint = request.path

    # Track in-progress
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
        logger.error(
            "request_failed",
            method=method,
            endpoint=endpoint,
            error=str(e)
        )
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

        logger.info(
            "request_completed",
            method=method,
            endpoint=endpoint,
            status=status,
            duration=duration
        )
'''


def generate_health_endpoint(service_name):
    """Generate enhanced health check endpoint."""
    return f'''
    async def health_check(self, request: web.Request) -> web.Response:
        """Health check endpoint."""
        try:
            # Test dependencies here
            is_healthy = True  # Replace with actual health checks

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


def generate_metrics_endpoint():
    """Generate /metrics endpoint."""
    return '''
    async def metrics(self, request: web.Request) -> web.Response:
        """Prometheus metrics endpoint."""
        metrics_output = get_metrics()
        return web.Response(
            body=metrics_output,
            content_type=get_metrics_content_type()
        )
'''


def print_integration_checklist(service_name):
    """Print checklist for manual integration."""
    print(f"\n{'='*70}")
    print(f"Integration Checklist for {service_name}")
    print(f"{'='*70}\n")

    print("[ ] 1. Add imports at the top of main.py:")
    print(generate_aiohttp_imports(service_name, SERVICES[service_name]["tier"]))

    print("\n[ ] 2. Add metrics middleware before the service class:")
    print(generate_aiohttp_middleware(service_name))

    print("\n[ ] 3. Update Application initialization:")
    print(f"    self.app = web.Application(middlewares=[metrics_middleware])")

    print("\n[ ] 4. Add /metrics route to _setup_routes():")
    print("    self.app.router.add_get(\"/metrics\", self.metrics)")

    print("\n[ ] 5. Add /metrics endpoint method:")
    print(generate_metrics_endpoint())

    print("\n[ ] 6. Update health_check method:")
    print(generate_health_endpoint(service_name))

    print("\n[ ] 7. Add metrics tracking to key operations:")
    print(f"    - Use logger.info(), logger.error(), etc. for all logging")
    print(f"    - Track operation-specific metrics (see MONITORING_INTEGRATION_GUIDE.md)")
    print(f"    - Use event_logger for actionable events")

    print("\n[ ] 8. Test the service:")
    print(f"    curl http://localhost:<port>/health")
    print(f"    curl http://localhost:<port>/metrics")

    print(f"\n{'='*70}\n")


def main():
    print("O-RAG Monitoring Integration Helper")
    print("="*70)

    # List all services
    print("\nServices:")
    for idx, (key, service) in enumerate(SERVICES.items(), 1):
        status = service.get("status", "PENDING")
        print(f"{idx}. {service['name']:<20} - {service['tier']:<15} - {status}")

    # Interactive mode
    print("\nOptions:")
    print("  1. Show integration checklist for a service")
    print("  2. List all pending services")
    print("  3. Exit")

    choice = input("\nEnter choice (1-3): ").strip()

    if choice == "1":
        service_num = int(input(f"Enter service number (1-{len(SERVICES)}): "))
        service_key = list(SERVICES.keys())[service_num - 1]
        print_integration_checklist(service_key)

    elif choice == "2":
        print("\nPending Services:")
        for key, service in SERVICES.items():
            if service.get("status") != "COMPLETED":
                print(f"  - {service['name']}")

    elif choice == "3":
        print("Exiting.")
        return

    else:
        print("Invalid choice.")


if __name__ == "__main__":
    main()
