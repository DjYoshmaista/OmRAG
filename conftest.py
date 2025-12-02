"""
Pytest session-wide configuration.

Sets environment switches before any service modules import heavy dependencies.
"""
import os

# Force protobuf to use the pure-Python implementation to avoid upb import issues
os.environ.setdefault("PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION", "python")

