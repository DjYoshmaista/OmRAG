#!/usr/bin/env python3
"""
Add /metrics endpoint methods to all O-RAG services.

This script adds the metrics() method to service classes that don't have it.
"""

import os
import re
from pathlib import Path

# Service directories
SERVICES = [
    "vector_store_service",
    "embedding_service",
    "working_memory_service",
    "semantic_memory_service",
    "caching_service",
    "memory_manager_service",
    "consolidation_service",
    "distillation_service",
    "meta_planner_service",
    "executor_service",
]

METRICS_METHOD = '''
    async def metrics(self, request: web.Request) -> web.Response:
        """Prometheus metrics endpoint."""
        metrics_output = get_metrics()
        return web.Response(
            body=metrics_output,
            content_type=get_metrics_content_type()
        )
'''

def add_metrics_endpoint(service_path: Path) -> bool:
    """Add metrics endpoint method to a service."""
    main_py = service_path / "main.py"

    if not main_py.exists():
        return False

    with open(main_py, 'r') as f:
        content = f.read()

    # Check if metrics method already exists
    if 'async def metrics(self' in content:
        print(f"  ✅ Metrics method already exists")
        return True

    # Find health_check method and add metrics method after it
    health_check_match = re.search(
        r'(    async def health_check\(self.*?(?=\n    async def|\n    def|$))',
        content,
        re.DOTALL
    )

    if health_check_match:
        insert_pos = health_check_match.end()
        content = content[:insert_pos] + METRICS_METHOD + content[insert_pos:]

        # Write updated content
        with open(main_py, 'w') as f:
            f.write(content)

        print(f"  ✅ Added metrics method")
        return True
    else:
        print(f"  ⚠️  Could not find health_check method")
        return False

def main():
    """Main process."""
    print("="*70)
    print("Adding /metrics Endpoint Methods")
    print("="*70)

    base_dir = Path(__file__).parent.parent / "services"
    success_count = 0

    for service_dir in SERVICES:
        service_path = base_dir / service_dir
        print(f"\n📦 Processing {service_dir}")

        if not service_path.exists():
            print(f"  ⚠️  Directory not found")
            continue

        if add_metrics_endpoint(service_path):
            success_count += 1

    print("\n" + "="*70)
    print(f"✅ Complete: {success_count}/{len(SERVICES)} services updated")
    print("="*70)

if __name__ == "__main__":
    main()
