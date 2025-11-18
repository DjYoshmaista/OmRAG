#!/usr/bin/env python3
"""
Test Generator for O-RAG Services

This script automatically generates test files for O-RAG services based on:
1. Service configuration
2. API endpoint discovery
3. Service templates

Usage:
    # Generate tests for a specific service
    python tests/tools/generate_service_tests.py --service embedding_service

    # Generate tests for all services without tests
    python tests/tools/generate_service_tests.py --all

    # Dry run (show what would be generated)
    python tests/tools/generate_service_tests.py --service embedding_service --dry-run

    # Force overwrite existing tests
    python tests/tools/generate_service_tests.py --service embedding_service --force
"""

import os
import sys
import argparse
import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import importlib.util


# Service configuration mapping
SERVICE_CONFIG = {
    "vector_store_service": {
        "port": 8001,
        "name": "vector-store",
        "has_redis": False,
        "has_milvus": True,
        "has_auth": True,
        "endpoints": [
            ("POST", "/api/v1/collections", "create_collection"),
            ("GET", "/api/v1/collections", "list_collections"),
            ("DELETE", "/api/v1/collections/{name}", "delete_collection"),
            ("POST", "/api/v1/vectors", "insert_vectors"),
            ("POST", "/api/v1/search", "search_vectors"),
            ("DELETE", "/api/v1/vectors", "delete_vectors"),
        ]
    },
    "embedding_service": {
        "port": 8002,
        "name": "embedding-service",
        "has_redis": False,
        "has_milvus": False,
        "has_auth": True,
        "endpoints": [
            ("POST", "/api/v1/embed", "generate_embedding"),
            ("POST", "/api/v1/embed/batch", "generate_batch_embeddings"),
            ("GET", "/api/v1/models", "list_models"),
        ]
    },
    "working_memory_service": {
        "port": 8003,
        "name": "working-memory",
        "has_redis": True,
        "has_milvus": False,
        "has_auth": True,
        "endpoints": [
            ("POST", "/api/v1/sessions", "create_session"),
            ("GET", "/api/v1/sessions/{session_id}", "get_session"),
            ("DELETE", "/api/v1/sessions/{session_id}", "delete_session"),
            ("POST", "/api/v1/sessions/{session_id}/data", "store_data"),
            ("GET", "/api/v1/sessions/{session_id}/data/{key}", "get_data"),
            ("DELETE", "/api/v1/sessions/{session_id}/data/{key}", "delete_data"),
            ("POST", "/api/v1/sessions/{session_id}/ttl", "update_ttl"),
        ]
    },
    "episodic_memory_service": {
        "port": 8004,
        "name": "episodic-memory",
        "has_redis": False,
        "has_milvus": True,
        "has_auth": True,
        "endpoints": [
            ("POST", "/api/v1/episodes", "store_episode"),
            ("GET", "/api/v1/episodes/{episode_id}", "get_episode"),
            ("DELETE", "/api/v1/episodes/{episode_id}", "delete_episode"),
            ("POST", "/api/v1/episodes/search", "search_episodes"),
            ("POST", "/api/v1/episodes/filter", "filter_episodes"),
            ("POST", "/api/v1/episodes/batch", "batch_store_episodes"),
            ("GET", "/api/v1/episodes/stats", "get_statistics"),
        ]
    },
    "semantic_memory_service": {
        "port": 8005,
        "name": "semantic-memory",
        "has_redis": False,
        "has_milvus": True,
        "has_auth": True,
        "endpoints": [
            ("POST", "/api/v1/principles", "store_principle"),
            ("GET", "/api/v1/principles/{principle_id}", "get_principle"),
            ("DELETE", "/api/v1/principles/{principle_id}", "delete_principle"),
            ("POST", "/api/v1/principles/search", "search_principles"),
            ("POST", "/api/v1/principles/filter", "filter_principles"),
            ("GET", "/api/v1/principles/stats", "get_statistics"),
        ]
    },
    "caching_service": {
        "port": 8006,
        "name": "caching",
        "has_redis": True,
        "has_milvus": False,
        "has_auth": True,
        "endpoints": [
            ("POST", "/api/v1/cache/set", "set_cache"),
            ("GET", "/api/v1/cache/get/{key}", "get_cache"),
            ("DELETE", "/api/v1/cache/delete/{key}", "delete_cache"),
            ("POST", "/api/v1/cache/batch/set", "batch_set"),
            ("POST", "/api/v1/cache/batch/get", "batch_get"),
            ("GET", "/api/v1/cache/stats", "get_stats"),
            ("POST", "/api/v1/cache/invalidate", "invalidate_pattern"),
        ]
    },
    "memory_manager_service": {
        "port": 8007,
        "name": "memory-manager",
        "has_redis": True,
        "has_milvus": False,
        "has_auth": True,
        "endpoints": [
            ("POST", "/api/v1/decide", "make_decision"),
            ("POST", "/api/v1/consolidate", "trigger_consolidation"),
            ("POST", "/api/v1/retrieve", "retrieve_from_tiers"),
            ("POST", "/api/v1/train", "train_agent"),
            ("GET", "/api/v1/agent/stats", "get_agent_stats"),
            ("POST", "/api/v1/agent/checkpoint", "save_checkpoint"),
        ]
    },
    "consolidation_service": {
        "port": 8008,
        "name": "consolidation",
        "has_redis": True,
        "has_milvus": True,
        "has_auth": True,
        "endpoints": [
            ("POST", "/api/v1/consolidate", "start_consolidation"),
            ("GET", "/api/v1/jobs/{job_id}", "get_job_status"),
            ("DELETE", "/api/v1/jobs/{job_id}", "cancel_job"),
            ("POST", "/api/v1/cluster", "cluster_episodes"),
            ("POST", "/api/v1/synthesize", "synthesize_principles"),
            ("GET", "/api/v1/jobs", "list_jobs"),
            ("GET", "/api/v1/stats", "get_stats"),
        ]
    },
    "distillation_service": {
        "port": 8009,
        "name": "distillation",
        "has_redis": False,
        "has_milvus": True,
        "has_auth": True,
        "endpoints": [
            ("POST", "/api/v1/train", "train_ranking_model"),
            ("POST", "/api/v1/rank", "rank_results"),
            ("POST", "/api/v1/optimize", "optimize_retrieval"),
            ("GET", "/api/v1/model/stats", "get_model_stats"),
            ("POST", "/api/v1/model/checkpoint", "save_checkpoint"),
        ]
    },
    "meta_planner_service": {
        "port": 8010,
        "name": "meta-planner",
        "has_redis": True,
        "has_milvus": True,
        "has_auth": True,
        "endpoints": [
            ("POST", "/api/v1/plans/generate", "generate_plan"),
            ("GET", "/api/v1/plans/{plan_id}", "get_plan"),
            ("POST", "/api/v1/plans/{plan_id}/refine", "refine_plan"),
            ("POST", "/api/v1/plans/{plan_id}/validate", "validate_plan"),
            ("POST", "/api/v1/plans/batch", "batch_generate"),
            ("GET", "/api/v1/stats", "get_stats"),
        ]
    },
    "executor_service": {
        "port": 8011,
        "name": "executor",
        "has_redis": True,
        "has_milvus": False,
        "has_auth": True,
        "endpoints": [
            ("POST", "/api/v1/execute", "execute_plan"),
            ("GET", "/api/v1/executions/{execution_id}", "get_execution_status"),
            ("POST", "/api/v1/executions/{execution_id}/cancel", "cancel_execution"),
            ("GET", "/api/v1/executions", "list_executions"),
            ("POST", "/api/v1/tools/register", "register_tool"),
            ("GET", "/api/v1/tools", "list_tools"),
            ("GET", "/api/v1/stats", "get_stats"),
        ]
    },
}


def discover_service_endpoints(service_dir: Path) -> List[Tuple[str, str, str]]:
    """
    Discover API endpoints from service main.py file.

    Returns list of (method, path, handler_name) tuples.
    """
    endpoints = []
    main_file = service_dir / "main.py"

    if not main_file.exists():
        return endpoints

    try:
        with open(main_file, 'r') as f:
            content = f.read()

        # Look for route definitions
        # Pattern: app.router.add_post("/api/v1/endpoint", self.handler)
        route_pattern = r'app\.router\.add_(\w+)\(["\']([^"\']+)["\'],\s*(?:self\.)?(\w+)'
        matches = re.findall(route_pattern, content)

        for method, path, handler in matches:
            endpoints.append((method.upper(), path, handler))

    except Exception as e:
        print(f"Warning: Could not parse {main_file}: {e}")

    return endpoints


def generate_test_file(service_name: str, config: Dict, template_path: Path, output_path: Path, force: bool = False) -> bool:
    """Generate test file from template."""

    if output_path.exists() and not force:
        print(f"  ⚠️  Test file already exists: {output_path}")
        print(f"     Use --force to overwrite")
        return False

    # Read template
    with open(template_path, 'r') as f:
        template = f.read()

    # Replace placeholders
    content = template.replace("{{SERVICE_NAME}}", config['name'])
    content = content.replace("{{SERVICE_PORT}}", str(config['port']))

    # Generate endpoint tests
    endpoint_tests = generate_endpoint_tests(config['endpoints'])

    # Insert endpoint tests before the documentation section
    doc_marker = "# ============================================================================\n# DOCUMENTATION"
    if doc_marker in content:
        parts = content.split(doc_marker)
        content = parts[0] + endpoint_tests + "\n\n" + doc_marker + parts[1]

    # Update fixture dependencies based on service needs
    if not config['has_redis']:
        content = content.replace("async def service_app(service_config, mock_redis, mock_milvus):",
                                 "async def service_app(service_config, mock_milvus):")
    if not config['has_milvus']:
        content = content.replace("async def service_app(service_config, mock_redis, mock_milvus):",
                                 "async def service_app(service_config, mock_redis):")
    if not config['has_redis'] and not config['has_milvus']:
        content = content.replace("async def service_app(service_config, mock_redis, mock_milvus):",
                                 "async def service_app(service_config):")

    # Create output directory
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Write test file
    with open(output_path, 'w') as f:
        f.write(content)

    # Create __init__.py if it doesn't exist
    init_file = output_path.parent / "__init__.py"
    if not init_file.exists():
        init_file.write_text("")

    return True


def generate_endpoint_tests(endpoints: List[Tuple[str, str, str]]) -> str:
    """Generate test methods for endpoints."""
    tests = []

    for method, path, handler_name in endpoints:
        # Skip health and metrics (already in template)
        if path in ["/health", "/metrics"]:
            continue

        # Generate test name
        test_name = f"test_{handler_name}"

        # Determine if endpoint requires auth
        is_public = path in ["/health", "/metrics"]

        # Extract path parameters
        path_params = re.findall(r'\{(\w+)\}', path)

        # Generate test method
        test_method = f'''    @pytest.mark.asyncio
    async def test_{handler_name}(self, test_client):
        """Test {method} {path}."""
        # TODO: Add test data and assertions
        test_data = {{}}
'''

        # Add path parameter substitution
        test_path = path
        for param in path_params:
            test_path = test_path.replace(f"{{{param}}}", f"test_{param}")
            test_method += f'        test_{param} = "test_value"\n'

        # Build request
        test_method += f'        url = f"http://{{SERVICE_HOST}}:{{SERVICE_PORT}}{test_path}"\n'

        if not is_public:
            test_method += '        headers = {"Authorization": "Bearer test_token"}\n'
        else:
            test_method += '        headers = {}\n'

        # Make request based on method
        if method == "GET":
            test_method += f'        response = await test_client.get(url, headers=headers)\n'
        elif method == "POST":
            test_method += f'        response = await test_client.post(url, json=test_data, headers=headers)\n'
        elif method == "DELETE":
            test_method += f'        response = await test_client.delete(url, headers=headers)\n'
        elif method == "PUT":
            test_method += f'        response = await test_client.put(url, json=test_data, headers=headers)\n'
        elif method == "PATCH":
            test_method += f'        response = await test_client.patch(url, json=test_data, headers=headers)\n'

        # Add assertions
        test_method += '''
        # Assert response
        assert response.status_code in [200, 201, 400, 401]
        # TODO: Add specific assertions for response data

'''

        tests.append(test_method)

    if not tests:
        return ""

    # Wrap in class
    result = '''
# ============================================================================
# GENERATED ENDPOINT TESTS
# ============================================================================

class TestGeneratedEndpoints:
    """Auto-generated tests for service endpoints."""

'''
    result += "\n".join(tests)

    return result


def main():
    parser = argparse.ArgumentParser(description="Generate tests for O-RAG services")
    parser.add_argument("--service", help="Service name (e.g., embedding_service)")
    parser.add_argument("--all", action="store_true", help="Generate for all services without tests")
    parser.add_argument("--force", action="store_true", help="Overwrite existing test files")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be generated without writing")
    parser.add_argument("--list", action="store_true", help="List available services")

    args = parser.parse_args()

    # Get project root
    script_dir = Path(__file__).parent
    project_root = script_dir.parent.parent
    template_path = project_root / "tests" / "templates" / "service_test_template.py"

    if not template_path.exists():
        print(f"❌ Template not found: {template_path}")
        sys.exit(1)

    # List services
    if args.list:
        print("\n📋 Available Services:")
        print("=" * 60)
        for service_name, config in SERVICE_CONFIG.items():
            service_dir = project_root / "services" / service_name
            test_file = service_dir / "tests" / f"test_{service_name}.py"
            status = "✅ Has tests" if test_file.exists() else "❌ No tests"
            print(f"  {service_name:30s} {status}")
        print("=" * 60)
        return

    # Determine services to process
    services_to_process = []

    if args.service:
        if args.service not in SERVICE_CONFIG:
            print(f"❌ Unknown service: {args.service}")
            print(f"\nAvailable services:")
            for name in SERVICE_CONFIG.keys():
                print(f"  - {name}")
            sys.exit(1)
        services_to_process = [args.service]
    elif args.all:
        # Find services without tests
        for service_name in SERVICE_CONFIG.keys():
            service_dir = project_root / "services" / service_name
            test_file = service_dir / "tests" / f"test_{service_name}.py"
            if not test_file.exists():
                services_to_process.append(service_name)
    else:
        parser.print_help()
        sys.exit(1)

    if not services_to_process:
        print("✅ All services already have tests!")
        return

    # Generate tests
    print(f"\n🔧 Generating Tests for {len(services_to_process)} Service(s)")
    print("=" * 60)

    generated = 0
    skipped = 0

    for service_name in services_to_process:
        config = SERVICE_CONFIG[service_name]
        service_dir = project_root / "services" / service_name
        output_path = service_dir / "tests" / f"test_{service_name}.py"

        print(f"\n📝 {service_name}")
        print(f"   Port: {config['port']}")
        print(f"   Endpoints: {len(config['endpoints'])}")
        print(f"   Output: {output_path}")

        if args.dry_run:
            print(f"   [DRY RUN] Would generate: {output_path}")
            generated += 1
            continue

        # Try to discover additional endpoints
        discovered = discover_service_endpoints(service_dir)
        if discovered:
            print(f"   Discovered {len(discovered)} additional endpoints")
            # Merge with config endpoints
            config['endpoints'].extend(discovered)

        # Generate test file
        if generate_test_file(service_name, config, template_path, output_path, args.force):
            print(f"   ✅ Generated: {output_path}")
            generated += 1
        else:
            print(f"   ⏭️  Skipped (already exists)")
            skipped += 1

    print("\n" + "=" * 60)
    print(f"✅ Generated: {generated}")
    print(f"⏭️  Skipped: {skipped}")
    print(f"📊 Total: {generated + skipped}")

    if generated > 0 and not args.dry_run:
        print("\n💡 Next Steps:")
        print("  1. Review generated test files")
        print("  2. Fill in TODO sections with actual test data")
        print("  3. Run tests: pytest services/<service_name>/tests/ -v")
        print("  4. Add service-specific assertions")


if __name__ == "__main__":
    main()
