#!/usr/bin/env python3
"""
Fix the 4 failing services by removing problematic sys.path.insert statements
and ensuring proper imports.

Services to fix:
- embedding_service
- semantic_memory_service
- episodic_memory_service
- distillation_service
"""

import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent

SERVICES = [
    "embedding_service",
    "semantic_memory_service",
    "episodic_memory_service",
    "distillation_service",
]

def fix_main_py(service_name):
    """Remove sys.path.insert and fix imports in main.py"""
    main_path = PROJECT_ROOT / "services" / service_name / "main.py"

    if not main_path.exists():
        print(f"❌ {service_name}: main.py not found")
        return False

    with open(main_path, 'r') as f:
        content = f.read()

    original_content = content

    # Remove sys.path.insert lines
    lines = content.split('\n')
    new_lines = []
    removed_count = 0

    for line in lines:
        if 'sys.path.insert' in line and 'shared' in line:
            removed_count += 1
            print(f"   Removing: {line.strip()}")
            continue
        new_lines.append(line)

    content = '\n'.join(new_lines)

    # Ensure sys and os imports are removed if no longer needed
    if removed_count > 0:
        # Check if sys is still used elsewhere
        if 'sys.' not in content or content.count('sys.') <= 1:
            content = re.sub(r'^import sys\s*$', '', content, flags=re.MULTILINE)
            content = re.sub(r'^import os\s*$', '', content, flags=re.MULTILINE)

    # Clean up extra blank lines
    content = re.sub(r'\n\n\n+', '\n\n', content)

    if content != original_content:
        with open(main_path, 'w') as f:
            f.write(content)
        print(f"✅ {service_name}: Fixed main.py (removed {removed_count} sys.path lines)")
        return True
    else:
        print(f"✅ {service_name}: main.py already clean")
        return True

def fix_dockerfile(service_name):
    """Ensure Dockerfile has all necessary file copies"""
    dockerfile_path = PROJECT_ROOT / "services" / service_name / "Dockerfile"

    if not dockerfile_path.exists():
        print(f"❌ {service_name}: Dockerfile not found")
        return False

    with open(dockerfile_path, 'r') as f:
        content = f.read()

    # Check if shared requirements are installed
    if 'shared_requirements.txt' not in content:
        print(f"⚠️  {service_name}: Dockerfile doesn't install shared requirements")
        return False

    print(f"✅ {service_name}: Dockerfile looks good")
    return True

def check_requirements(service_name):
    """Check if service requirements.txt exists and has basic deps"""
    req_path = PROJECT_ROOT / "services" / service_name / "requirements.txt"

    if not req_path.exists():
        print(f"❌ {service_name}: requirements.txt not found")
        return False

    with open(req_path, 'r') as f:
        content = f.read().lower()

    # Check for essential packages
    issues = []
    if service_name in ["semantic_memory_service", "episodic_memory_service"]:
        if 'protobuf' not in content:
            issues.append("missing protobuf")

    if issues:
        print(f"⚠️  {service_name}: requirements.txt issues: {', '.join(issues)}")
    else:
        print(f"✅ {service_name}: requirements.txt looks good")

    return len(issues) == 0

def main():
    print("🔧 Fixing 4 Failing Services")
    print("=" * 60)

    fixed = 0
    failed = 0

    for service in SERVICES:
        print(f"\n📦 {service}")
        print("-" * 60)

        success = True
        success &= fix_main_py(service)
        success &= fix_dockerfile(service)
        success &= check_requirements(service)

        if success:
            fixed += 1
        else:
            failed += 1

    print("\n" + "=" * 60)
    print(f"✅ Fixed: {fixed}")
    print(f"❌ Failed: {failed}")

    if fixed == len(SERVICES):
        print("\n✨ All services fixed!")
        print("\n🐳 Next steps:")
        print("   1. Rebuild images: docker compose build --no-cache")
        print("   2. Start services: docker compose up -d")
        print("   3. Check logs: docker compose logs -f embedding-service")

    return 0 if failed == 0 else 1

if __name__ == "__main__":
    exit(main())
