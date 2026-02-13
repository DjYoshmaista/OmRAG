#!/usr/bin/env python3
"""
Simple fix for service imports - adds path setup to allow both direct and module execution.

This adds a small header to each service main.py that:
1. Detects if running directly vs as module
2. Adds project root to sys.path if needed
3. Keeps all existing imports unchanged (they stay as relative imports)
"""

import os
from pathlib import Path


# The import fix header - add this at the very top of each main.py
PATH_FIX_HEADER = '''#!/usr/bin/env python3
"""
{docstring_content}
"""

# === Import Path Setup (allows both direct and module execution) ===
import sys
from pathlib import Path

# Add project root to sys.path when running directly
if __name__ == "__main__":
    project_root = Path(__file__).parent.parent.parent
    sys.path.insert(0, str(project_root))
# ====================================================================

'''


def fix_service_main(service_name: str, project_root: Path) -> bool:
    """Add import path fix to a service's main.py."""
    main_path = project_root / "services" / service_name / "main.py"

    if not main_path.exists():
        print(f"  ⚠️  Not found: {service_name}/main.py")
        return False

    # Read the file
    with open(main_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Check if already fixed
    if "# === Import Path Setup" in content:
        print(f"  ℹ️  Already fixed: {service_name}")
        return False

    # Extract the docstring
    lines = content.split('\n')
    docstring_lines = []
    in_docstring = False
    docstring_start = 0

    for i, line in enumerate(lines):
        if '"""' in line and not in_docstring:
            in_docstring = True
            docstring_start = i
            docstring_lines.append(line.replace('"""', '').strip())
        elif '"""' in line and in_docstring:
            in_docstring = False
            # Found the closing quotes
            docstring_end = i
            break
        elif in_docstring:
            docstring_lines.append(line.strip())

    docstring_content = '\n'.join(docstring_lines).strip()

    # Remove the old docstring and shebang
    new_content_lines = []
    skip_until = 0

    for i, line in enumerate(lines):
        if i == 0 and line.startswith('#!'):
            skip_until = 1
            continue
        if i <= skip_until:
            continue
        if i >= docstring_start and i <= docstring_end:
            continue
        new_content_lines.append(line)

    # Join remaining content
    remaining_content = '\n'.join(new_content_lines).lstrip('\n')

    # Create new content with header
    new_content = PATH_FIX_HEADER.format(docstring_content=docstring_content) + remaining_content

    # Write the file
    with open(main_path, 'w', encoding='utf-8') as f:
        f.write(new_content)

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
    print("FIXING SERVICE IMPORTS FOR DUAL EXECUTION MODE")
    print("=" * 80)
    print()
    print("This fix allows services to run in two ways:")
    print("  • python -m services.auth_service.main  (module mode - for pytest)")
    print("  • python services/auth_service/main.py  (direct mode - for standalone)")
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
    print("Relative imports are unchanged and will work in both modes.")
    print("When running directly, project root is added to sys.path automatically.")


if __name__ == "__main__":
    main()
