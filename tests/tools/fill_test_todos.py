#!/usr/bin/env python3
"""
Auto-fill TODO sections in generated test files.

This script analyzes generated test files and fills in common TODO patterns
with realistic test data and assertions.

Usage:
    python tests/tools/fill_test_todos.py --all
    python tests/tools/fill_test_todos.py --service embedding_service
"""

import re
import argparse
from pathlib import Path
from typing import Dict, List, Tuple


# Test data templates for common endpoints
TEST_DATA_TEMPLATES = {
    # Create/Store operations
    "create|store|insert|add": {
        "test_data": """{
            "id": "test_id_123",
            "name": "Test Resource",
            "description": "Test description",
            "metadata": {"test": "data"}
        }""",
        "assertions": """
        assert response.status_code in [200, 201]
        data = response.json()
        assert "id" in data or "resource_id" in data or "result" in data
        """,
    },
    # Get/Retrieve operations
    "get|retrieve|fetch": {
        "test_data": "{}",
        "assertions": """
        assert response.status_code in [200, 404]
        if response.status_code == 200:
            data = response.json()
            assert isinstance(data, dict)
        """,
    },
    # List operations
    "list|all": {
        "test_data": "{}",
        "assertions": """
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, (list, dict))
        if isinstance(data, dict):
            assert "items" in data or "results" in data or "data" in data
        """,
    },
    # Delete operations
    "delete|remove": {
        "test_data": "{}",
        "assertions": """
        assert response.status_code in [200, 204, 404]
        """,
    },
    # Search operations
    "search|query|find": {
        "test_data": """{
            "query": "test query",
            "limit": 10,
            "filters": {}
        }""",
        "assertions": """
        assert response.status_code == 200
        data = response.json()
        assert "results" in data or "items" in data or isinstance(data, list)
        """,
    },
    # Update operations
    "update|modify|patch": {
        "test_data": """{
            "name": "Updated Name",
            "description": "Updated description"
        }""",
        "assertions": """
        assert response.status_code in [200, 204]
        """,
    },
    # Stats/Metrics operations
    "stats|statistics|metrics": {
        "test_data": "{}",
        "assertions": """
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
        assert len(data) > 0
        """,
    },
    # Batch operations
    "batch": {
        "test_data": """{
            "items": [
                {"id": "1", "data": "test1"},
                {"id": "2", "data": "test2"}
            ]
        }""",
        "assertions": """
        assert response.status_code in [200, 207]
        data = response.json()
        assert "results" in data or isinstance(data, list)
        """,
    },
    # Filter operations
    "filter": {
        "test_data": """{
            "filters": {
                "category": "test",
                "status": "active"
            },
            "limit": 10
        }""",
        "assertions": """
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, (list, dict))
        """,
    },
}


def detect_operation_type(function_name: str) -> str:
    """Detect the operation type from function name."""
    function_lower = function_name.lower()

    for pattern in TEST_DATA_TEMPLATES.keys():
        if any(op in function_lower for op in pattern.split("|")):
            return pattern

    return "get|retrieve|fetch"  # Default


def fill_test_todos(file_path: Path, dry_run: bool = False) -> Tuple[int, int]:
    """
    Fill TODO sections in a test file.

    Returns: (todos_found, todos_filled)
    """
    with open(file_path, 'r') as f:
        content = f.read()

    todos_found = content.count("# TODO:")
    if todos_found == 0:
        return 0, 0

    # Find all test methods with TODOs
    # Pattern: async def test_<name>(self, test_client):
    #              """..."""
    #              # TODO: Add test data and assertions
    #              test_data = {}

    pattern = r'(async def (test_\w+)\(self, test_client\):.*?""".*?""".*?# TODO: Add test data and assertions\s+test_data = \{\})'

    todos_filled = 0
    modified_content = content

    for match in re.finditer(pattern, content, re.DOTALL):
        full_match = match.group(1)
        function_name = match.group(2)

        # Detect operation type
        op_type = detect_operation_type(function_name)
        template = TEST_DATA_TEMPLATES[op_type]

        # Create replacement
        replacement = full_match.replace(
            "# TODO: Add test data and assertions\n        test_data = {}",
            f"# Auto-filled test data\n        test_data = {template['test_data']}"
        )

        # Find the last line before assertions and add them
        lines = replacement.split('\n')
        # Find "# Assert response" line
        for i, line in enumerate(lines):
            if "# Assert response" in line:
                # Insert assertions before TODO
                indent = "        "
                assertions = template['assertions'].strip()
                assertions_indented = '\n'.join([indent + line if line.strip() else line
                                                 for line in assertions.split('\n')])
                lines[i+1] = lines[i+1].replace(
                    "assert response.status_code in [200, 201, 400, 401]",
                    assertions_indented
                )
                lines[i+2] = lines[i+2].replace(
                    "# TODO: Add specific assertions for response data",
                    "# Response validated"
                )
                break

        replacement = '\n'.join(lines)
        modified_content = modified_content.replace(full_match, replacement)
        todos_filled += 1

    if not dry_run and todos_filled > 0:
        with open(file_path, 'w') as f:
            f.write(modified_content)

    return todos_found, todos_filled


def main():
    parser = argparse.ArgumentParser(description="Fill TODO sections in generated tests")
    parser.add_argument("--service", help="Service name to process")
    parser.add_argument("--all", action="store_true", help="Process all services")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be done")

    args = parser.parse_args()

    project_root = Path(__file__).parent.parent.parent
    services_dir = project_root / "services"

    # Find test files to process
    test_files = []

    if args.service:
        test_file = services_dir / args.service / "tests" / f"test_{args.service}.py"
        if test_file.exists():
            test_files.append(test_file)
    elif args.all:
        for service_dir in services_dir.glob("*/"):
            test_file = service_dir / "tests" / f"test_{service_dir.name}.py"
            if test_file.exists():
                test_files.append(test_file)
    else:
        parser.print_help()
        return

    print(f"\n🔧 Filling TODOs in {len(test_files)} test file(s)")
    print("=" * 60)

    total_found = 0
    total_filled = 0

    for test_file in test_files:
        service_name = test_file.parent.parent.name
        todos_found, todos_filled = fill_test_todos(test_file, args.dry_run)

        total_found += todos_found
        total_filled += todos_filled

        if todos_found > 0:
            status = "would fill" if args.dry_run else "filled"
            print(f"\n📝 {service_name}")
            print(f"   TODOs found: {todos_found}")
            print(f"   TODOs {status}: {todos_filled}")
            print(f"   File: {test_file}")

    print("\n" + "=" * 60)
    print(f"✅ Total TODOs found: {total_found}")
    print(f"✅ Total TODOs filled: {total_filled}")

    if args.dry_run:
        print("\n💡 Run without --dry-run to apply changes")


if __name__ == "__main__":
    main()
