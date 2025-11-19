#!/usr/bin/env python3
"""
Comprehensive fix for ALL service issues.
This script fixes code issues that don't require Docker rebuilds.
"""

import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent

def fix_auth_service():
    """Fix auth service relative import"""
    main_path = PROJECT_ROOT / "services" / "auth_service" / "main.py"

    with open(main_path, 'r') as f:
        content = f.read()

    # Change relative import to absolute
    content = content.replace(
        "from .config import get_config",
        "from config import get_config"
    )

    with open(main_path, 'w') as f:
        f.write(content)

    print("✅ Fixed auth_service relative import")

def fix_load_config_services():
    """Fix services with missing load_config import"""
    services = [
        "embedding_service",
        "semantic_memory_service",
        "working_memory_service"
    ]

    for service in services:
        main_path = PROJECT_ROOT / "services" / service / "main.py"

        if not main_path.exists():
            print(f"⚠️  {service}/main.py not found")
            continue

        with open(main_path, 'r') as f:
            content = f.read()

        # Check if config import exists
        if 'from config import' in content or 'import config' in content:
            print(f"✅ {service}: Already has config import")
            continue

        # Add import after other imports
        lines = content.split('\n')
        new_lines = []
        import_added = False

        for i, line in enumerate(lines):
            new_lines.append(line)

            # Add after the last 'from shared' import
            if not import_added and line.startswith('from shared') and (
                i + 1 < len(lines) and not lines[i + 1].startswith('from shared')
            ):
                new_lines.append("from config import load_config")
                import_added = True
                print(f"✅ {service}: Added load_config import")

        if import_added:
            with open(main_path, 'w') as f:
                f.write('\n'.join(new_lines))

def fix_episodic_memory():
    """Fix episodic memory protobuf import"""
    # Check if episodic_memory.py exists
    ep_mem_path = PROJECT_ROOT / "services" / "episodic_memory_service" / "episodic_memory.py"

    if not ep_mem_path.exists():
        print("⚠️  episodic_memory.py not found")
        return

    with open(ep_mem_path, 'r') as f:
        content = f.read()

    # Fix protobuf import path
    old_import = "from episode_pb2 import Episode, EpisodeFilter"
    new_import = "from shared.schemas.python.episode_pb2 import Episode, EpisodeFilter"

    if old_import in content:
        content = content.replace(old_import, new_import)

        with open(ep_mem_path, 'w') as f:
            f.write(content)

        print("✅ Fixed episodic_memory protobuf import")
    else:
        print("✅ episodic_memory: Import already correct")

def fix_monitoring_aggregator():
    """Fix monitoring aggregator content_type bug"""
    main_path = PROJECT_ROOT / "services" / "monitoring_aggregator_service" / "main.py"

    if not main_path.exists():
        print("⚠️  monitoring_aggregator/main.py not found")
        return

    with open(main_path, 'r') as f:
        content = f.read()

    # Find and fix the metrics endpoint
    # The issue is that get_metrics_content_type() returns charset in the string
    # but aiohttp doesn't want it there

    old_code = """return web.Response(
        body=metrics_output,
        content_type=get_metrics_content_type()
    )"""

    new_code = """return web.Response(
        body=metrics_output,
        content_type="text/plain; version=0.0.4"
    )"""

    if "content_type=get_metrics_content_type()" in content:
        content = content.replace(
            "content_type=get_metrics_content_type()",
            'content_type="text/plain; version=0.0.4"'
        )

        with open(main_path, 'w') as f:
            f.write(content)

        print("✅ Fixed monitoring_aggregator content_type")
    else:
        print("✅ monitoring_aggregator: Already fixed")

def main():
    print("🔧 Comprehensive Service Fixes")
    print("=" * 60)
    print()

    print("Fixing code-level issues...")
    print()

    fix_auth_service()
    fix_load_config_services()
    fix_episodic_memory()
    fix_monitoring_aggregator()

    print()
    print("=" * 60)
    print("✅ Code fixes complete!")
    print()
    print("⚠️  IMPORTANT: You must rebuild Docker images!")
    print()
    print("The 'No module named shared' errors will persist until you run:")
    print("  docker compose down")
    print("  docker compose build --no-cache")
    print("  docker compose up -d")
    print()
    print("This is required because Dockerfiles were modified to install")
    print("shared requirements, but images haven't been rebuilt yet.")

if __name__ == "__main__":
    main()
