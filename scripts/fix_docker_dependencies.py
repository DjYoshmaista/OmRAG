#!/usr/bin/env python3
"""
Fix Docker service dependencies by ensuring all services install shared requirements.

This script updates all service Dockerfiles to install shared/utils/python/requirements.txt
in addition to their service-specific requirements.
"""

import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent

SERVICES = [
    "auth_service",
    "caching_service",
    "consolidation_service",
    "distillation_service",
    "embedding_service",
    "episodic_memory_service",
    "executor_service",
    "memory_manager_service",
    "meta_planner_service",
    "monitoring_aggregator_service",
    "semantic_memory_service",
    "vector_store_service",
    "working_memory_service",
]

def update_dockerfile(service_name):
    """Update a service's Dockerfile to install shared requirements."""
    dockerfile_path = PROJECT_ROOT / "services" / service_name / "Dockerfile"

    if not dockerfile_path.exists():
        print(f"⚠️  Dockerfile not found: {dockerfile_path}")
        return False

    with open(dockerfile_path, 'r') as f:
        content = f.read()

    # Check if already installing shared requirements
    if 'shared/utils/python/requirements.txt' in content:
        print(f"✅ {service_name}: Already installs shared requirements")
        return True

    # Find the line where service requirements are copied
    service_req_pattern = f"COPY services/{service_name}/requirements.txt ."

    if service_req_pattern not in content:
        print(f"⚠️  {service_name}: Can't find requirements copy line")
        return False

    # Replace with both service and shared requirements
    new_copy = f"""COPY services/{service_name}/requirements.txt ./service_requirements.txt
COPY shared/utils/python/requirements.txt ./shared_requirements.txt"""

    content = content.replace(
        service_req_pattern,
        new_copy
    )

    # Update pip install line
    old_install = "pip install --no-cache-dir -r requirements.txt"
    new_install = """pip install --no-cache-dir -r shared_requirements.txt && \\
    pip install --no-cache-dir -r service_requirements.txt"""

    content = content.replace(old_install, new_install)

    # Write updated Dockerfile
    with open(dockerfile_path, 'w') as f:
        f.write(content)

    print(f"✅ {service_name}: Updated Dockerfile")
    return True

def main():
    print("🔧 Fixing Docker service dependencies...\n")

    # Check shared requirements exists
    shared_req = PROJECT_ROOT / "shared" / "utils" / "python" / "requirements.txt"
    if not shared_req.exists():
        print(f"❌ Shared requirements not found: {shared_req}")
        return 1

    print(f"📦 Shared requirements: {shared_req}\n")

    # Update all services
    updated = 0
    failed = 0

    for service in SERVICES:
        if update_dockerfile(service):
            updated += 1
        else:
            failed += 1

    print(f"\n✅ Updated {updated} services")
    if failed > 0:
        print(f"⚠️  Failed to update {failed} services")

    print("\n🐳 Next steps:")
    print("   1. Rebuild Docker images: docker compose build")
    print("   2. Restart services: docker compose up -d")

    return 0 if failed == 0 else 1

if __name__ == "__main__":
    exit(main())
