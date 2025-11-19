#!/usr/bin/env python3
"""
Fix all Dockerfiles to use correct paths for root build context.

This script updates COPY commands in service Dockerfiles to use paths relative
to the project root, since docker-compose.yml uses context: . (root directory).
"""

import re
from pathlib import Path
from typing import Dict, List, Tuple
import sys

# Service name to directory name mapping
SERVICE_DIRS = {
    'vector-store-service': 'vector_store_service',
    'embedding-service': 'embedding_service',
    'working-memory-service': 'working_memory_service',
    'episodic-memory-service': 'episodic_memory_service',
    'semantic-memory-service': 'semantic_memory_service',
    'consolidation-service': 'consolidation_service',
    'distillation-service': 'distillation_service',
    'meta-planner-service': 'meta_planner_service',
    'executor-service': 'executor_service',
    'auth-service': 'auth_service',
    'monitoring-aggregator': 'monitoring_aggregator_service',
}

def fix_dockerfile(service_name: str, dockerfile_path: Path) -> Tuple[bool, str]:
    """Fix a single Dockerfile to use correct paths."""

    service_dir = SERVICE_DIRS.get(service_name)
    if not service_dir:
        return False, f"Unknown service: {service_name}"

    if not dockerfile_path.exists():
        return False, f"Dockerfile not found: {dockerfile_path}"

    # Read original content
    with open(dockerfile_path) as f:
        original = f.read()

    # Create backup
    backup_path = dockerfile_path.with_suffix('.dockerfile.bak')
    with open(backup_path, 'w') as f:
        f.write(original)

    modified = original
    changes = []

    # Pattern 1: COPY requirements.txt (in builder stage)
    # Keep as-is if it's already correct, otherwise fix it
    pattern1 = re.compile(r'COPY requirements\.txt (.+)')
    def replace_requirements(match):
        dest = match.group(1)
        # Check if it's already using full path
        if 'services/' in match.group(0):
            return match.group(0)
        changes.append(f"requirements.txt → services/{service_dir}/requirements.txt")
        return f'COPY services/{service_dir}/requirements.txt {dest}'

    modified = pattern1.sub(replace_requirements, modified)

    # Pattern 2: COPY individual .py files
    # Match: COPY config.py /app/
    # Match: COPY config.py vector_store.py main.py ./
    # Match: COPY config.py .
    pattern2 = re.compile(r'^(\s*)COPY\s+([^\s]+\.py(?:\s+[^\s]+\.py)*)\s+(.+?)$', re.MULTILINE)

    def replace_py_files(match):
        indent = match.group(1)
        files = match.group(2).split()
        dest = match.group(3)

        # Skip if already has services/ prefix or if it's a --from= flag
        if 'services/' in match.group(0) or '--from=' in match.group(0):
            return match.group(0)

        # Fix each file
        fixed_files = []
        for f in files:
            if f.endswith('.py'):
                fixed_files.append(f'services/{service_dir}/{f}')
                changes.append(f"{f} → services/{service_dir}/{f}")
            else:
                fixed_files.append(f)

        return f'{indent}COPY {" ".join(fixed_files)} {dest}'

    modified = pattern2.sub(replace_py_files, modified)

    # Pattern 3: COPY directories (like tools/)
    pattern3 = re.compile(r'^(\s*)COPY\s+([a-zA-Z_][a-zA-Z0-9_]*)/?\s+(.+?)$', re.MULTILINE)

    def replace_dirs(match):
        indent = match.group(1)
        dirname = match.group(2)
        dest = match.group(3)

        # Skip certain patterns
        if any(skip in match.group(0) for skip in ['--from=', 'services/', 'shared/', 'requirements']):
            return match.group(0)

        changes.append(f"{dirname}/ → services/{service_dir}/{dirname}/")
        return f'{indent}COPY services/{service_dir}/{dirname}/ {dest}'

    modified = pattern3.sub(replace_dirs, modified)

    # Pattern 4: Fix incorrect shared utilities paths
    # COPY ../../shared/utils/python → COPY shared/utils/python
    pattern4 = re.compile(r'COPY\s+\.\./\.\./shared/(.+?)\s+(.+)')

    def replace_shared(match):
        shared_path = match.group(1)
        dest = match.group(2)
        changes.append(f"../../shared/{shared_path} → shared/{shared_path}")
        return f'COPY shared/{shared_path} {dest}'

    modified = pattern4.sub(replace_shared, modified)

    # Pattern 5: Fix COPY --from=builder with wrong paths
    pattern5 = re.compile(r'COPY --from=builder /build/\.\./\.\./\.\./shared/(.+?)\s+(.+)')

    def replace_builder_shared(match):
        shared_path = match.group(1)
        dest = match.group(2)
        changes.append(f"COPY --from=builder /build/../../../shared/{shared_path} → shared/{shared_path}")
        # Remove this line entirely - we'll copy shared files differently
        return f'# Removed invalid COPY --from=builder - use runtime COPY shared/ instead'

    modified = pattern5.sub(replace_builder_shared, modified)

    # If we modified the file, write it
    if modified != original:
        with open(dockerfile_path, 'w') as f:
            f.write(modified)
        return True, f"✅ Fixed {len(changes)} COPY commands:\n   " + "\n   ".join(changes)
    else:
        return True, "✅ No changes needed (already correct)"


def main():
    """Main entry point."""
    project_root = Path(__file__).parent.parent.resolve()
    services_dir = project_root / "services"

    print("=" * 80)
    print("DOCKERFILE FIX SCRIPT")
    print("=" * 80)
    print()
    print("Fixing all service Dockerfiles to use correct paths for root build context")
    print()

    all_success = True
    results = []

    for service_name, service_dir in SERVICE_DIRS.items():
        dockerfile = services_dir / service_dir / "Dockerfile"

        print(f"\n{'=' * 80}")
        print(f"Service: {service_name}")
        print(f"Dockerfile: {dockerfile}")
        print(f"{'=' * 80}")

        success, message = fix_dockerfile(service_name, dockerfile)

        print(message)

        results.append((service_name, success))
        if not success:
            all_success = False

    # Summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)

    passed = sum(1 for _, success in results if success)
    failed = len(results) - passed

    print(f"\n✅ Fixed: {passed}/{len(results)}")
    if failed > 0:
        print(f"❌ Failed: {failed}/{len(results)}")
        print("\nFailed services:")
        for service_name, success in results:
            if not success:
                print(f"  - {service_name}")

    print(f"\n📁 Backups saved with .dockerfile.bak extension")
    print(f"📄 You can diff the changes using: diff services/SERVICE/Dockerfile.bak services/SERVICE/Dockerfile")

    if all_success:
        print("\n🎉 All Dockerfiles fixed successfully!")
        return 0
    else:
        print("\n❌ Some Dockerfiles could not be fixed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
