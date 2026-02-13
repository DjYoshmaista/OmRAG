#!/usr/bin/env python3
"""
Correct fix for service imports.

The sys.path manipulation MUST happen before any imports.
This version puts it at the very top of the file.
"""

import os
from pathlib import Path
import re


def fix_service_main(service_name: str, project_root: Path) -> bool:
    """Fix imports in a service's main.py file."""
    main_path = project_root / "services" / service_name / "main.py"

    if not main_path.exists():
        print(f"  ⚠️  Not found: {service_name}/main.py")
        return False

    # Read the file
    with open(main_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # Check if already correctly fixed
    for line in lines[:20]:
        if "# PYTHON PATH FIX - Must be at the very top" in line:
            print(f"  ℹ️  Already fixed: {service_name}")
            return False

    # Find where imports start (skip shebang, docstring, and comment blocks)
    first_import_idx = 0
    in_docstring = False
    docstring_quotes = None

    for i, line in enumerate(lines):
        stripped = line.strip()

        # Skip shebang
        if i == 0 and stripped.startswith('#!'):
            first_import_idx = i + 1
            continue

        # Track docstrings
        if '"""' in stripped or "'''" in stripped:
            if not in_docstring:
                in_docstring = True
                docstring_quotes = '"""' if '"""' in stripped else "'''"
                # Check if docstring closes on same line
                if stripped.count(docstring_quotes) >= 2:
                    in_docstring = False
                    first_import_idx = i + 1
            else:
                in_docstring = False
                first_import_idx = i + 1
            continue

        # Skip lines inside docstring
        if in_docstring:
            continue

        # Skip the import path setup block
        if "# === Import Path Setup" in stripped:
            continue
        if "# ===" in stripped and i < 20:
            continue

        # Found first import
        if stripped.startswith('import ') or stripped.startswith('from '):
            first_import_idx = i
            break

    # Create the path fix block
    path_fix = """# PYTHON PATH FIX - Must be at the very top before any imports
import sys
from pathlib import Path
_project_root = Path(__file__).parent.parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))
del _project_root  # Clean up namespace
# ========================================================================

"""

    # Insert the path fix
    new_lines = lines[:first_import_idx] + [path_fix] + lines[first_import_idx:]

    # Remove old import path setup if it exists
    final_lines = []
    skip_block = False
    for line in new_lines:
        if "# === Import Path Setup" in line:
            skip_block = True
            continue
        if skip_block and "# ===" in line:
            skip_block = False
            continue
        if not skip_block:
            final_lines.append(line)

    # Write the file
    with open(main_path, 'w', encoding='utf-8') as f:
        f.writelines(final_lines)

    print(f"  ✓ Fixed: {service_name}")
    return True


def main():
    """Fix all services."""
    project_root = Path(__file__).parent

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
    print("FIXING SERVICE IMPORTS - CORRECT VERSION")
    print("=" * 80)
    print()
    print("Adding sys.path fix at the top of each main.py...")
    print()

    fixed_count = 0

    for service in services:
        if fix_service_main(service, project_root):
            fixed_count += 1

    print()
    print("=" * 80)
    print(f"✅ FIXED {fixed_count} SERVICE(S)")
    print("=" * 80)
    print()
    print("Services can now run in both modes:")
    print("  • python services/auth_service/main.py  (direct)")
    print("  • python -m services.auth_service.main  (module)")
    print()
    print("Pytest will continue to work with relative imports!")


if __name__ == "__main__":
    main()
