#!/usr/bin/env python3
"""
Helper script to optimize service Dockerfiles and requirements.txt
Converts services to use shared base images (omrag-base-*)
"""

import os
import sys
from pathlib import Path
from typing import Set, List, Tuple

# Base dependencies that should be removed from service requirements
BASE_COMMON_DEPS = {
    'pip', 'setuptools', 'wheel'
}

BASE_STANDARD_DEPS = {
    'pydantic', 'pydantic-settings', 'python-dotenv',
    'aiohttp', 'httpx',
    'structlog', 'prometheus-client',
    'redis', 'numpy', 'protobuf'
}

BASE_ML_DEPS = {
    'torch', 'transformers', 'sentence-transformers',
    'scikit-learn', 'onnxruntime'
}

def parse_requirement(line: str) -> str:
    """Extract package name from requirement line"""
    line = line.strip()
    if not line or line.startswith('#'):
        return ''
    # Handle package[extras]>=version format
    pkg = line.split('[')[0].split('>=')[0].split('==')[0].split('<')[0].split('>')[0].strip()
    return pkg.lower().replace('_', '-')

def categorize_service(requirements_path: Path) -> Tuple[str, Set[str]]:
    """
    Determine service category based on dependencies
    Returns: (category, dependencies_to_keep)
    """
    if not requirements_path.exists():
        return 'standard', set()

    with open(requirements_path) as f:
        lines = f.readlines()

    all_deps = set()
    for line in lines:
        pkg = parse_requirement(line)
        if pkg:
            all_deps.add(pkg)

    # Check if ML service
    ml_intersection = all_deps & BASE_ML_DEPS
    if ml_intersection:
        category = 'ml'
        deps_to_remove = BASE_COMMON_DEPS | BASE_STANDARD_DEPS | BASE_ML_DEPS
    else:
        category = 'standard'  # Both lightweight and standard use base-standard
        deps_to_remove = BASE_COMMON_DEPS | BASE_STANDARD_DEPS

    # Keep only service-unique dependencies
    deps_to_keep = all_deps - deps_to_remove

    return category, deps_to_keep

def generate_optimized_requirements(requirements_path: Path, category: str) -> str:
    """Generate optimized requirements.txt content"""
    if not requirements_path.exists():
        return "# No service-specific dependencies\n"

    with open(requirements_path) as f:
        lines = f.readlines()

    deps_to_remove = BASE_COMMON_DEPS | BASE_STANDARD_DEPS
    if category == 'ml':
        deps_to_remove |= BASE_ML_DEPS

    output_lines = []
    output_lines.append(f"# {requirements_path.parent.name.replace('_', ' ').title()} Requirements\n")
    output_lines.append("# Service-unique dependencies only\n")

    if category == 'ml':
        output_lines.append("# Base ML deps (torch, transformers, sentence-transformers, onnxruntime, scikit-learn) from omrag-base-ml\n")
        output_lines.append("# Base standard deps (aiohttp, pydantic, protobuf, structlog, numpy) from omrag-base-standard\n")
    else:
        output_lines.append("# Base deps (aiohttp, httpx, pydantic, structlog, prometheus, redis, numpy, protobuf) from omrag-base-standard\n")

    output_lines.append("\n")

    for line in lines:
        pkg = parse_requirement(line)
        if not pkg:  # Empty line or comment
            if line.strip() and not line.strip().startswith('#'):
                continue
            # Keep comments and empty lines within sections
            if output_lines and output_lines[-1].strip():
                output_lines.append(line)
        elif pkg not in deps_to_remove:
            # Add TODO for test/dev dependencies
            if 'pytest' in pkg or 'black' == pkg or 'mypy' == pkg:
                if "# TODO:" not in line:
                    line = line.rstrip() + "  # TODO: Move to requirements-dev.txt in Phase 1.4\n"
            output_lines.append(line)

    return ''.join(output_lines)

def generate_optimized_dockerfile(service_name: str, category: str, has_rustup: bool = False) -> str:
    """Generate optimized Dockerfile content"""
    base_image = "omrag-base-ml" if category == "ml" else "omrag-base-standard"
    user_name = service_name.replace('_service', 'user')

    # Determine port (would need to read from existing Dockerfile, simplified here)
    port_map = {
        'auth_service': 8013,
        'embedding_service': 8002,
        'episodic_memory_service': 8004,
        'semantic_memory_service': 8005,
        'working_memory_service': 8003,
        'caching_service': 8006,
        'vector_store_service': 8001,
        'consolidation_service': 8008,
        'distillation_service': 8009,
        'memory_manager_service': 8007,
        'meta_planner_service': 8010,
        'executor_service': 8011,
        'monitoring_aggregator_service': 8012,
        'llm_config_service': 8014,
        'knowledge_base_service': 8015,
        'training_service': 8016,
        'agent_management_service': 8017,
    }
    port = port_map.get(service_name, 8000)

    dockerfile = f"""# {service_name.replace('_', ' ').title()} Dockerfile
# Optimized with shared base image

# Stage 1: Builder
FROM {base_image}:latest as builder

WORKDIR /build

"""

    if has_rustup:
        dockerfile += """# Install rustup for packages that might need Rust compiler (temporary, build-only)
RUN apt-get update && apt-get install -y --no-install-recommends \\
    curl \\
    gcc \\
    g++ \\
    && rm -rf /var/lib/apt/lists/* \\
    && curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y

ENV PATH="/root/.cargo/bin:$PATH"

"""

    dockerfile += f"""# Copy service-specific requirements only
COPY services/{service_name}/requirements.txt /tmp/service-requirements.txt

# Install service-unique dependencies
# pip will check and use already-installed base deps from {base_image}
RUN pip install --no-cache-dir -r /tmp/service-requirements.txt

# Clean up unnecessary files from venv
RUN find /opt/venv -name "*.pyc" -delete && \\
    find /opt/venv -name "*.pyo" -delete && \\
    find /opt/venv -name "__pycache__" -type d -exec rm -rf {{}} + 2>/dev/null || true

# Stage 2: Runtime
FROM {base_image}:latest

WORKDIR /app

# Copy enhanced virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Set environment variables
ENV PATH="/opt/venv/bin:$PATH" \\
    PYTHONPATH="/app:${{PYTHONPATH}}" \\
    PYTHONUNBUFFERED=1 \\
    PYTHONDONTWRITEBYTECODE=1

# Copy application code
COPY services/{service_name}/*.py ./

# Copy shared utilities
COPY shared /app/shared

# Create non-root user
RUN useradd -m -u 1000 {user_name} && \\
    chown -R {user_name}:{user_name} /app

USER {user_name}

# Expose port
EXPOSE {port}

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \\
    CMD python -c "import httpx; httpx.get('http://localhost:{port}/health', timeout=5.0)" || exit 1

# Run service
CMD ["python", "-m", "main"]
"""

    return dockerfile

def optimize_service(service_path: Path, dry_run: bool = False):
    """Optimize a single service"""
    service_name = service_path.name
    requirements_path = service_path / "requirements.txt"
    dockerfile_path = service_path / "Dockerfile"

    print(f"\n{'='*60}")
    print(f"Optimizing: {service_name}")
    print(f"{'='*60}")

    # Categorize service
    category, deps_to_keep = categorize_service(requirements_path)
    print(f"Category: {category}")
    print(f"Unique dependencies: {', '.join(sorted(deps_to_keep)) if deps_to_keep else 'None'}")

    # Check if needs rustup (check existing Dockerfile)
    has_rustup = False
    if dockerfile_path.exists():
        with open(dockerfile_path) as f:
            has_rustup = 'rustup' in f.read()

    # Generate optimized files
    new_requirements = generate_optimized_requirements(requirements_path, category)
    new_dockerfile = generate_optimized_dockerfile(service_name, category, has_rustup)

    if dry_run:
        print(f"\n--- New requirements.txt preview ---")
        print(new_requirements[:200] + "...")
        print(f"\n--- New Dockerfile preview ---")
        print(new_dockerfile[:300] + "...")
    else:
        # Backup originals
        if requirements_path.exists():
            backup_path = requirements_path.with_suffix('.txt.bak')
            requirements_path.rename(backup_path)
            print(f"✓ Backed up requirements.txt to {backup_path.name}")

        if dockerfile_path.exists():
            backup_path = dockerfile_path.with_suffix('.bak')
            dockerfile_path.rename(backup_path)
            print(f"✓ Backed up Dockerfile to {backup_path.name}")

        # Write new files
        with open(requirements_path, 'w') as f:
            f.write(new_requirements)
        print(f"✓ Created optimized requirements.txt")

        with open(dockerfile_path, 'w') as f:
            f.write(new_dockerfile)
        print(f"✓ Created optimized Dockerfile")

def main():
    project_root = Path(__file__).parent.parent
    services_dir = project_root / "services"

    # Services to optimize (exclude api_gateway which is Zig)
    services_to_optimize = [
        'caching_service',
        'consolidation_service',
        'distillation_service',
        'episodic_memory_service',
        'semantic_memory_service',
        'working_memory_service',
        'memory_manager_service',
        'vector_store_service',
        'monitoring_aggregator_service',
        'executor_service',
        'llm_config_service',
        'knowledge_base_service',
        'training_service',
        'agent_management_service',
    ]

    # Already done manually
    already_done = ['auth_service', 'embedding_service', 'meta_planner_service']

    dry_run = '--dry-run' in sys.argv
    if dry_run:
        print("DRY RUN MODE - No files will be modified")

    for service_name in services_to_optimize:
        service_path = services_dir / service_name
        if not service_path.exists():
            print(f"⚠ Skipping {service_name} - directory not found")
            continue

        optimize_service(service_path, dry_run)

    print(f"\n{'='*60}")
    print("Optimization Summary")
    print(f"{'='*60}")
    print(f"Already optimized: {', '.join(already_done)}")
    print(f"Services optimized: {len(services_to_optimize)}")
    print(f"Total services: {len(services_to_optimize) + len(already_done)}")

    if not dry_run:
        print(f"\nBackup files created with .bak extension")
        print(f"Next steps:")
        print(f"1. Review the optimized files")
        print(f"2. Build services: docker-compose build")
        print(f"3. Test: docker-compose up -d && docker-compose ps")

if __name__ == '__main__':
    main()
