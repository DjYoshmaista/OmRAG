#!/usr/bin/env python3
"""
Manual template for fixing imports.

Creates a template that shows how to properly structure imports
for both pytest and direct execution.
"""

TEMPLATE = '''
# ============================================================================
# IMPORT FIX FOR DUAL EXECUTION MODE
# ============================================================================
# This block must be at the TOP of the file, before any other imports!
#
# It allows the service to run in three ways:
# 1. pytest (uses relative imports via try block)
# 2. python -m services.X.main (uses relative imports via try block)
# 3. python services/X/main.py (uses absolute imports via except block)

import sys
from pathlib import Path

# Add project root to sys.path for absolute imports
_root = Path(__file__).parent.parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))
del _root

# Now do imports with try/except pattern:
try:
    # Relative imports - work for pytest and module execution
    from .config import get_config
    from .models import MyModel
except ImportError:
    # Absolute imports - work for direct execution
    from services.my_service.config import get_config
    from services.my_service.models import MyModel

# ============================================================================
'''

print(TEMPLATE)
print("\nThis template shows the correct pattern.")
print("I'll now create a script that applies this to each service...")
