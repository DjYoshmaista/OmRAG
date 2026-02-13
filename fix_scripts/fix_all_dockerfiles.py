#!/usr/bin/env python3
"""
Fix ALL Dockerfiles to use module execution instead of direct execution.

This fixes the import errors by changing:
  CMD ["python", "main.py"]
To:
  CMD ["python", "-m", "main"]

The WORKDIR is already set to /app (the service directory), so using
`python -m main` treats main.py as a module, allowing relative imports to work.
"""

from pathlib import Path
import re


def fix_dockerfile(dockerfile_path: Path, service_name: str) -> bool:
    """Fix a single Dockerfile."""

    # Read the file
    with open(dockerfile_path, 'r') as f:
        content = f.read()

    # Check if already fixed
    if 'CMD ["python", "-m", "main"]' in content:
        return False

    # Check if it has the problem
    if 'CMD ["python", "main.py"]' not in content:
        print(f"  ⚠️  {service_name}: Unexpected CMD format")
        return False

    # Fix it - change CMD to use module execution
    new_content = content.replace(
        'CMD ["python", "main.py"]',
        'CMD ["python", "-m", "main"]'
    )

    # Also add PYTHONPATH to environment if not already there
    if 'PYTHONPATH' not in new_content:
        # Find the ENV line or add one before CMD
        if 'ENV PATH=' in new_content:
            # Add to existing ENV
            new_content = re.sub(
                r'(ENV PATH="[^"]+"\s+)',
                r'\1\\\n    PYTHONPATH="/app:${PYTHONPATH}" \\\n    ',
                new_content
            )
        else:
            # Add new ENV line before CMD
            new_content = re.sub(
                r'(# Run service\nCMD)',
                r'# Set Python path\nENV PYTHONPATH="/app:${PYTHONPATH}"\n\n\1',
                new_content
            )

    # Write the file
    with open(dockerfile_path, 'w') as f:
        f.write(new_content)

    return True


def main():
    """Fix all Dockerfiles."""
    project_root = Path(__file__).parent
    services_dir = project_root / "services"

    services = [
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

    print("=" * 80)
    print("FIXING ALL DOCKERFILES FOR MODULE EXECUTION")
    print("=" * 80)
    print()
    print("Changing: CMD [\"python\", \"main.py\"]")
    print("To:       CMD [\"python\", \"-m\", \"main\"]")
    print()

    fixed_count = 0

    for service in services:
        dockerfile = services_dir / service / "Dockerfile"

        if not dockerfile.exists():
            print(f"  ⚠️  {service}: Dockerfile not found")
            continue

        if fix_dockerfile(dockerfile, service):
            print(f"  ✓ {service}: Fixed")
            fixed_count += 1
        else:
            print(f"  ℹ️  {service}: Already fixed or skipped")

    print()
    print("=" * 80)
    print(f"✅ FIXED {fixed_count} DOCKERFILE(S)")
    print("=" * 80)
    print()
    print("Next steps:")
    print("  1. Rebuild the affected services:")
    print("     docker-compose build")
    print()
    print("  2. Restart the services:")
    print("     docker-compose up -d")
    print()
    print("  3. Verify services are healthy:")
    print("     docker-compose ps")
    print()
    print("  4. Check logs for any remaining errors:")
    print("     docker-compose logs -f | grep -E '(ERROR|CRITICAL|WARN)'")
    print()


if __name__ == "__main__":
    main()
