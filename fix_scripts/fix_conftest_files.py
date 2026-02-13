#!/usr/bin/env python3
"""
Create or update conftest.py files in all service test directories.
"""
from pathlib import Path

SERVICES = [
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
    "auth_service",
]

CONFTEST_CONTENT = '''pytest_plugins = ["pytest_aiohttp"]
'''

def main():
    project_root = Path(__file__).parent

    print("=" * 80)
    print("FIXING CONFTEST.PY FILES")
    print("=" * 80)
    print()

    for service in SERVICES:
        tests_dir = project_root / "services" / service / "tests"
        tests_dir.mkdir(parents=True, exist_ok=True)

        conftest_path = tests_dir / "conftest.py"
        conftest_path.write_text(CONFTEST_CONTENT)
        print(f"✓ {conftest_path.relative_to(project_root)}")

    print()
    print("✅ All conftest.py files created/updated")

if __name__ == "__main__":
    main()
