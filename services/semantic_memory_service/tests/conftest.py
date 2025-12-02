"""
Pytest configuration for semantic memory service tests.

Adds the service directory to sys.path to enable importing service modules.
"""
import sys
from pathlib import Path

# Add service directory to Python path
service_dir = Path(__file__).parent.parent
sys.path.insert(0, str(service_dir))
