#!/usr/bin/env python3
"""
Split test/dev dependencies from production requirements.txt into requirements-dev.txt
Part of Phase 1.4: Docker optimization
"""

import os
import re
from pathlib import Path

# Test and development dependencies to extract
TEST_DEV_PATTERNS = [
    'pytest',
    'black',
    'mypy',
    'coverage',
    'flake8',
    'isort',
    'autopep8',
    'pylint',
]

def is_test_dev_dependency(line: str) -> bool:
    """Check if a line is a test/dev dependency."""
    line_lower = line.lower().strip()

    # Skip empty lines and comments
    if not line_lower or line_lower.startswith('#'):
        return False

    # Check if line starts with any test/dev pattern
    for pattern in TEST_DEV_PATTERNS:
        if line_lower.startswith(pattern):
            return True

    return False

def split_requirements(service_dir: Path) -> tuple[list[str], list[str]]:
    """Split requirements into production and dev lists."""
    req_file = service_dir / 'requirements.txt'

    if not req_file.exists():
        return [], []

    with open(req_file, 'r') as f:
        lines = f.readlines()

    prod_lines = []
    dev_lines = []

    for line in lines:
        if is_test_dev_dependency(line):
            dev_lines.append(line)
        else:
            prod_lines.append(line)

    return prod_lines, dev_lines

def process_service(service_dir: Path, dry_run: bool = False):
    """Process a single service directory."""
    service_name = service_dir.name

    print(f"\n{'='*60}")
    print(f"Processing: {service_name}")
    print(f"{'='*60}")

    prod_lines, dev_lines = split_requirements(service_dir)

    if not dev_lines:
        print(f"✗ No test/dev dependencies found")
        return

    print(f"Found {len(dev_lines)} test/dev dependencies:")
    for line in dev_lines:
        print(f"  - {line.strip()}")

    if dry_run:
        print("\n[DRY RUN] Would create:")
        print(f"  requirements-dev.txt ({len(dev_lines)} deps)")
        print(f"  Updated requirements.txt ({len(prod_lines)} deps)")
        return

    # Create requirements-dev.txt
    dev_file = service_dir / 'requirements-dev.txt'
    with open(dev_file, 'w') as f:
        f.write(f"# {service_name.replace('_', ' ').title()} Development Dependencies\n")
        f.write("# Install with: pip install -r requirements-dev.txt\n")
        f.write("#\n")
        f.write("# These dependencies are for testing and development only.\n")
        f.write("# Production containers should NOT include these.\n\n")
        f.writelines(dev_lines)

    # Update requirements.txt
    req_file = service_dir / 'requirements.txt'
    with open(req_file, 'w') as f:
        f.writelines(prod_lines)

    print(f"✓ Created requirements-dev.txt ({len(dev_lines)} deps)")
    print(f"✓ Updated requirements.txt ({len([l for l in prod_lines if l.strip() and not l.strip().startswith('#')])} prod deps)")

def main():
    import sys

    dry_run = '--dry-run' in sys.argv

    if dry_run:
        print("DRY RUN MODE - No files will be modified\n")

    services_dir = Path(__file__).parent.parent / 'services'

    processed = 0
    skipped = 0

    for service_dir in sorted(services_dir.iterdir()):
        if not service_dir.is_dir():
            continue

        req_file = service_dir / 'requirements.txt'
        if not req_file.exists():
            skipped += 1
            continue

        process_service(service_dir, dry_run=dry_run)
        processed += 1

    print(f"\n{'='*60}")
    print(f"Summary")
    print(f"{'='*60}")
    print(f"Services processed: {processed}")
    print(f"Services skipped: {skipped}")

    if not dry_run:
        print(f"\nNext steps:")
        print(f"1. Review generated requirements-dev.txt files")
        print(f"2. Update Dockerfiles to exclude dev deps")
        print(f"3. Create docker-compose.test.yml for testing with dev deps")

if __name__ == '__main__':
    main()
