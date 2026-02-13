#!/usr/bin/env python3
"""
Fix all import issues in O-RAG services.

This script fixes non-relative imports to use relative imports,
which is required for proper Python package imports.
"""
import os
import re
from pathlib import Path

# Service modules that need relative imports
SERVICE_MODULES = {
    "caching_service": ["config", "cache"],
    "consolidation_service": ["config", "consolidator", "tasks"],
    "distillation_service": ["config", "distiller", "rankers"],
    "embedding_service": ["config", "embedder"],
    "episodic_memory_service": ["config", "episodic_memory"],
    "executor_service": ["config", "executor", "tools"],
    "memory_manager_service": ["config", "rl_agent"],
    "meta_planner_service": ["config", "planner"],
    "monitoring_aggregator_service": ["config", "aggregator"],
    "semantic_memory_service": ["config", "semantic_memory"],
    "vector_store_service": ["config", "vector_store"],
    "working_memory_service": ["config", "working_memory"],
    "auth_service": ["config", "password", "jwt_manager", "user_store", "models"],
}


def fix_imports_in_file(file_path: Path, service_name: str, modules: list) -> bool:
    """Fix imports in a single file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        original_content = content

        # Skip if this is __init__.py (it uses different import patterns)
        if file_path.name == '__init__.py':
            return False

        # Fix each module import
        for module in modules:
            # Pattern 1: from module import ...
            pattern1 = rf'^from {module} import'
            replacement1 = rf'from .{module} import'
            content = re.sub(pattern1, replacement1, content, flags=re.MULTILINE)

            # Pattern 2: import module (less common but possible)
            # Only replace if it's at start of line
            pattern2 = rf'^import {module}$'
            replacement2 = rf'from . import {module}'
            content = re.sub(pattern2, replacement2, content, flags=re.MULTILINE)

        # Special case for executor_service tools imports
        if service_name == "executor_service":
            # Fix: from tools.base import -> from .tools.base import
            content = re.sub(r'^from tools\.(\w+) import', r'from .tools.\1 import', content, flags=re.MULTILINE)

        # Only write if changed
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True

        return False

    except Exception as e:
        print(f"ERROR processing {file_path}: {e}")
        return False


def fix_service(service_name: str, modules: list, project_root: Path):
    """Fix all Python files in a service."""
    service_dir = project_root / "services" / service_name

    if not service_dir.exists():
        print(f"  ⚠️  Service directory not found: {service_dir}")
        return

    fixed_count = 0

    # Fix main service files
    for py_file in service_dir.glob("*.py"):
        if py_file.name not in ['__init__.py', 'conftest.py', 'fix_unit_tests.py']:
            if fix_imports_in_file(py_file, service_name, modules):
                print(f"  ✓ Fixed: {py_file.relative_to(project_root)}")
                fixed_count += 1

    # Fix test files
    tests_dir = service_dir / "tests"
    if tests_dir.exists():
        for py_file in tests_dir.glob("*.py"):
            if py_file.name != '__init__.py':
                if fix_imports_in_file(py_file, service_name, modules):
                    print(f"  ✓ Fixed: {py_file.relative_to(project_root)}")
                    fixed_count += 1

    # Fix tools subdirectory (for executor_service)
    tools_dir = service_dir / "tools"
    if tools_dir.exists():
        for py_file in tools_dir.glob("*.py"):
            if py_file.name != '__init__.py':
                if fix_imports_in_file(py_file, service_name, modules):
                    print(f"  ✓ Fixed: {py_file.relative_to(project_root)}")
                    fixed_count += 1

    if fixed_count == 0:
        print(f"  ℹ️  No changes needed")
    else:
        print(f"  ✅ Fixed {fixed_count} file(s)")


def main():
    """Main function."""
    project_root = Path(__file__).parent

    print("=" * 80)
    print("FIXING IMPORT STATEMENTS IN O-RAG SERVICES")
    print("=" * 80)
    print()

    total_services = len(SERVICE_MODULES)

    for idx, (service_name, modules) in enumerate(SERVICE_MODULES.items(), 1):
        print(f"[{idx}/{total_services}] Processing {service_name}...")
        fix_service(service_name, modules, project_root)
        print()

    print("=" * 80)
    print("✅ IMPORT FIXING COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    main()
