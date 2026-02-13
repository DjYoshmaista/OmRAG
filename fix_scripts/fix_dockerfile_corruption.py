#!/usr/bin/env python3
"""
Fix the Dockerfile corruption caused by the previous fix script.
Removes the incorrectly added PYTHONPATH lines from the builder stages.
"""

from pathlib import Path
import re

def fix_dockerfile(dockerfile_path: Path) -> bool:
    """Fix a corrupted Dockerfile."""

    with open(dockerfile_path, 'r') as f:
        content = f.read()

    # Pattern 1: Remove standalone backslash continuation with PYTHONPATH
    # This pattern matches:
    #   ENV PATH="..."
    #   \
    #       PYTHONPATH="..." \
    # And replaces with just:
    #   ENV PATH="..."
    pattern1 = re.compile(
        r'(ENV PATH="[^"]+"\n)'  # Match ENV PATH line
        r'\\\n'  # Match backslash continuation
        r'\s+PYTHONPATH="[^"]+"\s+\\\n',  # Match PYTHONPATH line with backslash
        re.MULTILINE
    )
    new_content = pattern1.sub(r'\1', content)

    # Pattern 2: Remove backslash continuation with PYTHONPATH followed by comment
    # This pattern matches:
    #   ENV PATH="..."
    #   \
    #       PYTHONPATH="..." \
    #       # Comment
    # And replaces with:
    #   ENV PATH="..."
    #   # Comment
    pattern2 = re.compile(
        r'(ENV PATH="[^"]+"\n)'  # Match ENV PATH line
        r'\\\n'  # Match backslash continuation
        r'\s+PYTHONPATH="[^"]+"\s+\\\n'  # Match PYTHONPATH line with backslash
        r'(\s*#)',  # Match following comment
        re.MULTILINE
    )
    new_content = pattern2.sub(r'\1\2', new_content)

    # Pattern 3: Remove backslash continuation with PYTHONPATH followed by RUN
    # This pattern matches:
    #   ENV PATH="..."
    #   \
    #       PYTHONPATH="..." \
    #       RUN ...
    # And replaces with:
    #   ENV PATH="..."
    #   RUN ...
    pattern3 = re.compile(
        r'(ENV PATH="[^"]+"\n)'  # Match ENV PATH line
        r'\\\n'  # Match backslash continuation
        r'\s+PYTHONPATH="[^"]+"\s+\\\n'  # Match PYTHONPATH line with backslash
        r'(\s*RUN)',  # Match following RUN command
        re.MULTILINE
    )
    new_content = pattern3.sub(r'\1\2', new_content)

    if new_content == content:
        return False

    with open(dockerfile_path, 'w') as f:
        f.write(new_content)

    return True

def main():
    """Fix all corrupted Dockerfiles."""
    project_root = Path(__file__).parent
    services_dir = project_root / "services"

    services = [
        "consolidation_service",
        "distillation_service",
        "embedding_service",
        "episodic_memory_service",
        "semantic_memory_service",
        "vector_store_service",
        "meta_planner_service",
        "executor_service",
        "monitoring_aggregator_service",
    ]

    print("=" * 80)
    print("FIXING CORRUPTED DOCKERFILES")
    print("=" * 80)
    print()

    fixed_count = 0

    for service in services:
        dockerfile = services_dir / service / "Dockerfile"

        if not dockerfile.exists():
            print(f"  ⚠️  {service}: Dockerfile not found")
            continue

        if fix_dockerfile(dockerfile):
            print(f"  ✓ {service}: Fixed")
            fixed_count += 1
        else:
            print(f"  ℹ️  {service}: No changes needed")

    print()
    print("=" * 80)
    print(f"✅ FIXED {fixed_count} DOCKERFILE(S)")
    print("=" * 80)

if __name__ == "__main__":
    main()
