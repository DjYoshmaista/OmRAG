#!/usr/bin/env python3
"""
Fix Hybrid Imports - Make services work in both direct and module execution.

This script adds a hybrid import system that:
1. Tries relative imports first (for pytest and module execution)
2. Falls back to absolute imports with sys.path manipulation (for direct execution)
3. Works in all contexts without breaking existing functionality

Root cause: Python's relative imports only work when a file is run as a module.
When running directly (python services/X/main.py), there's no parent package.
"""

import os
import re
from pathlib import Path
from typing import List, Tuple


# Import header template - this goes at the top of each main.py
IMPORT_HEADER = '''#!/usr/bin/env python3
# Import system setup - allows both direct and module execution
import sys
import os
from pathlib import Path

# Add project root to path for direct execution
if __name__ == "__main__":
    # When running directly, add project root to sys.path
    project_root = Path(__file__).parent.parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

# Try relative imports first (for pytest/module execution), then absolute (for direct execution)
try:
    # Relative imports - used when running as module or in pytest
'''

IMPORT_FOOTER = '''
except ImportError:
    # Absolute imports - used when running directly
'''


def extract_relative_imports(content: str, service_name: str) -> Tuple[List[str], List[str]]:
    """Extract relative imports and convert to absolute imports."""
    relative_imports = []
    absolute_imports = []

    # Find all "from .X import Y" patterns
    pattern = r'from\s+\.([\w\.]+)\s+import\s+([^\n]+)'
    matches = re.findall(pattern, content)

    for module, imports in matches:
        # Build the import line
        relative_line = f"    from .{module} import {imports}"
        absolute_line = f"    from services.{service_name}.{module} import {imports}"

        relative_imports.append(relative_line)
        absolute_imports.append(absolute_line)

    return relative_imports, absolute_imports


def create_hybrid_imports(relative_imports: List[str], absolute_imports: List[str]) -> str:
    """Create the hybrid import block."""
    if not relative_imports:
        return ""

    hybrid_block = IMPORT_HEADER
    hybrid_block += "\n".join(relative_imports)
    hybrid_block += "\n" + IMPORT_FOOTER
    hybrid_block += "\n".join(absolute_imports)
    hybrid_block += "\n"

    return hybrid_block


def fix_service_main(service_name: str, project_root: Path) -> bool:
    """Fix imports in a service's main.py file."""
    main_path = project_root / "services" / service_name / "main.py"

    if not main_path.exists():
        return False

    # Read the file
    with open(main_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Check if already fixed
    if '# Import system setup - allows both direct and module execution' in content:
        print(f"  ℹ️  Already fixed: {service_name}")
        return False

    # Extract docstring
    docstring_match = re.search(r'^("""[\s\S]*?"""\n)', content, re.MULTILINE)
    docstring = docstring_match.group(1) if docstring_match else ""

    # Extract relative imports
    relative_imports, absolute_imports = extract_relative_imports(content, service_name)

    if not relative_imports:
        print(f"  ℹ️  No relative imports found: {service_name}")
        return False

    # Remove old import lines
    new_content = content
    for rel_import in relative_imports:
        # Remove the import line (without the leading spaces from our capture)
        pattern = r'from\s+\.' + re.escape(rel_import.strip().split('.')[1].split()[0]) + r'\s+import[^\n]+\n'
        new_content = re.sub(pattern, '', new_content, count=1)

    # Find where to insert the hybrid imports (after docstring and regular imports)
    # Look for the first "from shared.utils.python import" or similar
    shared_import_match = re.search(r'(from shared\.utils\.python import[\s\S]*?\))\n', new_content)

    if shared_import_match:
        insert_pos = shared_import_match.end()
    else:
        # Insert after docstring
        insert_pos = len(docstring)

    # Create hybrid import block
    hybrid_block = create_hybrid_imports(relative_imports, absolute_imports)

    # Insert the hybrid imports
    new_content = new_content[:insert_pos] + hybrid_block + new_content[insert_pos:]

    # Write the file
    with open(main_path, 'w', encoding='utf-8') as f:
        f.write(new_content)

    print(f"  ✓ Fixed: {service_name} ({len(relative_imports)} imports)")
    return True


def fix_all_services(project_root: Path):
    """Fix all services."""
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
    print("FIXING HYBRID IMPORTS FOR ALL SERVICES")
    print("=" * 80)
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
    print("Services can now be run in two ways:")
    print("  1. As module:  python -m services.auth_service.main")
    print("  2. Directly:   python services/auth_service/main.py")
    print()
    print("Both pytest and direct execution will work!")


def main():
    project_root = Path(__file__).parent
    fix_all_services(project_root)


if __name__ == "__main__":
    main()
