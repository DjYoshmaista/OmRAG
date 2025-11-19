#!/usr/bin/env python3
"""
Fix Dockerfiles to match actual files in service directories.
Verifies every COPY command references files that actually exist.
"""

import re
from pathlib import Path
from typing import Dict, List, Tuple
import sys

def get_actual_files(service_dir: Path) -> List[str]:
    """Get list of actual Python files in service directory."""
    if not service_dir.exists():
        return []

    py_files = list(service_dir.glob("*.py"))
    return [f.name for f in py_files if f.name != "__pycache__"]

def analyze_dockerfile(service_name: str, service_dir: Path, dockerfile: Path) -> Tuple[bool, str]:
    """Analyze Dockerfile and fix COPY commands to match actual files."""

    if not dockerfile.exists():
        return False, f"Dockerfile not found: {dockerfile}"

    # Get actual files
    actual_files = set(get_actual_files(service_dir))

    if not actual_files:
        return False, f"No Python files found in {service_dir}"

    print(f"\n{'='*80}")
    print(f"Service: {service_name}")
    print(f"{'='*80}")
    print(f"Actual files: {sorted(actual_files)}")

    # Read Dockerfile
    with open(dockerfile) as f:
        content = f.read()

    original_content = content
    changes = []
    issues = []

    # Find all COPY commands with individual .py files
    pattern = r'COPY\s+(services/[^/]+/[^\s]+(?:\s+services/[^/]+/[^\s]+)*)\s+(.+)$'

    for match in re.finditer(pattern, content, re.MULTILINE):
        full_match = match.group(0)
        sources = match.group(1).split()
        dest = match.group(2)

        # Extract filenames from paths
        referenced_files = []
        for src in sources:
            if '.py' in src:
                filename = Path(src).name
                referenced_files.append((src, filename))

        if not referenced_files:
            continue

        print(f"\nFound COPY command:")
        print(f"  {full_match}")

        # Check which files exist and which don't
        missing = []
        for src_path, filename in referenced_files:
            if filename not in actual_files:
                missing.append((src_path, filename))
                print(f"  ❌ Missing: {filename}")
            else:
                print(f"  ✅ Exists: {filename}")

        if missing:
            issues.append(f"Missing files: {[f for _, f in missing]}")

            # Try to fix by using all actual .py files
            print(f"\n  Suggested fix: COPY all actual .py files:")
            suggested_sources = [f"services/{service_name}/{f}" for f in sorted(actual_files)]
            suggested_line = f"COPY {' '.join(suggested_sources)} {dest}"
            print(f"  {suggested_line}")

            # Replace the line
            content = content.replace(full_match, suggested_line)
            changes.append(f"Updated COPY to include all .py files: {sorted(actual_files)}")

    # Check for directory COPY (like COPY services/SERVICE_NAME/ .)
    dir_pattern = r'COPY\s+(services/[^/]+/)\s+(.+)$'
    for match in re.finditer(dir_pattern, content, re.MULTILINE):
        print(f"\nFound directory COPY:")
        print(f"  {match.group(0)}")
        print(f"  ✅ Will copy all files from directory (OK)")

    # Write if changed
    if content != original_content:
        # Create backup
        backup = dockerfile.with_suffix('.dockerfile.bak2')
        with open(backup, 'w') as f:
            f.write(original_content)

        # Write fixed version
        with open(dockerfile, 'w') as f:
            f.write(content)

        return True, f"✅ FIXED ({len(changes)} changes)\n   " + "\n   ".join(changes)
    elif issues:
        return False, f"❌ ISSUES FOUND but couldn't auto-fix:\n   " + "\n   ".join(issues)
    else:
        return True, "✅ OK (no changes needed)"

def main():
    """Main entry point."""
    project_root = Path(__file__).parent.parent.resolve()
    services_dir = project_root / "services"

    # Services with individual file COPY commands (not directory COPY)
    services_to_check = {
        'vector_store_service': 'vector-store-service',
        'embedding_service': 'embedding-service',
        'working_memory_service': 'working-memory-service',
        'episodic_memory_service': 'episodic-memory-service',
        'semantic_memory_service': 'semantic-memory-service',
        'consolidation_service': 'consolidation-service',
        'distillation_service': 'distillation-service',
        'meta_planner_service': 'meta-planner-service',
        'executor_service': 'executor-service',
        'auth_service': 'auth-service',
        'monitoring_aggregator_service': 'monitoring-aggregator',
    }

    print("="*80)
    print("DOCKERFILE FILE VERIFICATION AND FIX")
    print("="*80)
    print("\nChecking COPY commands match actual files in service directories...")

    results = []

    for service_dir_name, service_compose_name in services_to_check.items():
        service_dir = services_dir / service_dir_name
        dockerfile = service_dir / "Dockerfile"

        success, message = analyze_dockerfile(service_dir_name, service_dir, dockerfile)
        results.append((service_dir_name, success, message))

        print(f"\nResult: {message}")

    # Summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)

    passed = sum(1 for _, success, _ in results if success)
    failed = len(results) - passed

    print(f"\n✅ OK: {passed}/{len(results)}")
    if failed > 0:
        print(f"❌ Issues: {failed}/{len(results)}")
        print("\nServices with issues:")
        for service, success, msg in results:
            if not success:
                print(f"  - {service}")

    print(f"\n📁 Backups saved with .dockerfile.bak2 extension")

    if failed == 0:
        print("\n🎉 All Dockerfiles verified and fixed!")
        return 0
    else:
        print("\n❌ Some Dockerfiles have issues that need manual review")
        return 1

if __name__ == "__main__":
    sys.exit(main())
