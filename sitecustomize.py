"""
Global interpreter tweaks for the test environment.
"""
import os
import warnings

# Force protobuf to use the pure-Python runtime to avoid upb import crashes.
os.environ.setdefault("PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION", "python")

# Suppress noisy deprecation warnings that some third-party libs emit on import.
warnings.filterwarnings("ignore", category=DeprecationWarning, module="google.protobuf")
