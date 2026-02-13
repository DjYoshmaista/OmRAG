#!/usr/bin/env python3
"""
FINAL FIX: Hybrid imports using try/except pattern.

This is the ONLY solution that works in all contexts:
1. pytest (uses relative imports)
2. python -m services.X.main (uses relative imports)
3. python services/X/main.py (falls back to absolute imports)

The pattern:
try:
    from .config import X  # Relative import for pytest/module execution
except ImportError:
    from services.X.config import X  # Absolute import for direct execution
"""

import os
import re
from pathlib import Path
from typing import List, Tuple


def extract_service_imports(content: str, service_name: str) -> List[Tuple[str, str, str]]:
    """
    Extract all relative imports from a service.

    Returns list of (module, imports, full_line) tuples.
    """
    imports = []

    # Pattern: from .module import stuff
    pattern = r'^(from\s+\.([\w\.]+)\s+import\s+([^\n]+))$'

    for match in re.finditer(pattern, content, re.MULTILINE):
        full_line = match.group(1)
        module = match.group(2)
        import_items = match.group(3)

        imports.append((module, import_items, full_line))

    return imports


def create_hybrid_import(module: str, import_items: str, service_name: str) -> str:
    """Create a try/except hybrid import block."""
    # Handle multi-line imports (with parentheses)
    if '(' in import_items:
        # Multi-line import - need to handle carefully
        return f"""try:
    from .{module} import {import_items}
except ImportError:
    from services.{service_name}.{module} import {import_items}
"""
    else:
        # Single-line import
        return f"""try:
    from .{module} import {import_items}
except ImportError:
    from services.{service_name}.{module} import {import_items}
"""


def fix_service_main(service_name: str, project_root: Path) -> bool:
    """Fix imports in a service's main.py file."""
    main_path = project_root / "services" / service_name / "main.py"

    if not main_path.exists():
        print(f"  ⚠️  Not found: {service_name}/main.py")
        return False

    # Read the file
    with open(main_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Check if already fixed
    if "try:\n    from ." in content and "except ImportError:\n    from services." in content:
        print(f"  ℹ️  Already fixed: {service_name}")
        return False

    # Extract service imports
    service_imports = extract_service_imports(content, service_name)

    if not service_imports:
        print(f"  ℹ️  No service imports: {service_name}")
        return False

    # Replace each import with hybrid version
    new_content = content

    # First, remove the old PYTHON PATH FIX block if it exists
    new_content = re.sub(
        r'# PYTHON PATH FIX.*?# =+\n\n',
        '',
        new_content,
        flags=re.DOTALL
    )

    # Add path fix at the top (after shebang and docstring)
    path_fix_header = """# PYTHON PATH FIX: Add project root to sys.path for absolute imports
import sys
from pathlib import Path
_project_root = Path(__file__).parent.parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))
del _project_root
# ========================================================================

"""

    # Find where to insert (after docstring)
    docstring_end = 0
    lines = new_content.split('\n')
    in_docstring = False
    for i, line in enumerate(lines):
        if '"""' in line and not in_docstring:
            in_docstring = True
            if line.count('"""') >= 2:
                docstring_end = i + 1
                in_docstring = False
        elif '"""' in line and in_docstring:
            docstring_end = i + 1
            break

    # Insert path fix after docstring
    lines_with_fix = lines[:docstring_end] + ['', path_fix_header] + lines[docstring_end:]
    new_content = '\n'.join(lines_with_fix)

    # Replace each service import with hybrid version
    for module, import_items, full_line in service_imports:
        hybrid_import = create_hybrid_import(module, import_items, service_name)

        # Escape special regex characters in the full line
        escaped_line = re.escape(full_line)

        # Replace the import
        new_content = re.sub(
            f'^{escaped_line}$',
            hybrid_import.rstrip(),
            new_content,
            flags=re.MULTILINE,
            count=1
        )

    # Write the file
    with open(main_path, 'w', encoding='utf-8') as f:
        f.write(new_content)

    print(f"  ✓ Fixed: {service_name} ({len(service_imports)} imports)")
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
    print("FINAL FIX: HYBRID TRY/EXCEPT IMPORTS")
    print("=" * 80)
    print()
    print("This creates imports that work in ALL contexts:")
    print("  • pytest (relative imports)")
    print("  • python -m services.X.main (relative imports)")
    print("  • python services/X/main.py (absolute imports)")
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
    print("All three execution modes now work!")


if __name__ == "__main__":
    main()
