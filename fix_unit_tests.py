import os

services = [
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

for service in services:
    # Create conftest.py
    conftest_path = os.path.join("services", service, "tests", "conftest.py")
    if not os.path.exists(os.path.dirname(conftest_path)):
        os.makedirs(os.path.dirname(conftest_path))
    with open(conftest_path, "w") as f:
        f.write('pytest_plugins = ["pytest_aiohttp"]\n')

    # Find main.py and other python files and fix imports
    service_dir = os.path.join("services", service)
    for root, _, files in os.walk(service_dir):
        for file in files:
            if file.endswith(".py"):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, "r") as f:
                        content = f.read()
                    
                    content = content.replace("from config import", "from .config import")
                    content = content.replace("from planner import", "from .planner import")
                    content = content.replace("from rl_agent import", "from .rl_agent import")
                    content = content.replace("from cache import", "from .cache import")
                    content = content.replace("from consolidator import", "from .consolidator import")
                    content = content.replace("from distiller import", "from .distiller import")
                    content = content.replace("from embedder import", "from .embedder import")
                    content = content.replace("from episodic_memory import", "from .episodic_memory import")
                    content = content.replace("from executor import", "from .executor import")
                    content = content.replace("from memory_manager import", "from .memory_manager import")
                    content = content.replace("from meta_planner import", "from .meta_planner import")
                    content = content.replace("from monitoring_aggregator import", "from .monitoring_aggregator import")
                    content = content.replace("from semantic_memory import", "from .semantic_memory import")
                    content = content.replace("from vector_store import", "from .vector_store import")
                    content = content.replace("from working_memory import", "from .working_memory import")
                    content = content.replace("from password import", "from .password import")
                    content = content.replace("from jwt_manager import", "from .jwt_manager import")
                    content = content.replace("from user_store import", "from .user_store import")
                    content = content.replace("from rankers import", "from .rankers import")
                    content = content.replace("from tasks import", "from .tasks import")

                    with open(file_path, "w") as f:
                        f.write(content)
                except Exception as e:
                    print(f"Error processing file {file_path}: {e}")

    # Replace test file content
    test_file_path = os.path.join(service_dir, "tests", f"test_{{service}}.py")
    if os.path.exists(test_file_path):
        service_class_name = "".join([s.capitalize() for s in service.split("_")])
        
        test_content = f'''import pytest\nfrom ..main import {service_class_name}\n\n@pytest.fixture\ndef app():\n    """Service application instance."""\n    service = {service_class_name}()\n    return service.app\n\n@pytest.mark.asyncio\nasync def test_health_endpoint(aiohttp_client, app):\n    """Test health endpoint returns 200."""\n    client = await aiohttp_client(app)\n    response = await client.get(\"/health\")\n    assert response.status == 200\n    data = await response.json()\n    assert \"service\" in data\n    assert data[\"service\"] == \"{service.replace('_service', '')}\"'''
        with open(test_file_path, "w") as f:
            f.write(test_content)

print("Finished fixing unit tests.")
