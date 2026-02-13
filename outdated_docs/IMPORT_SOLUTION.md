# Import Solution: Module Execution vs Direct Execution

## Problem Summary

**The Issue:**
- Python relative imports (e.g., `from .config import X`) only work when a file is part of a package
- **pytest** runs code as modules → relative imports work ✅
- **Direct execution** (`python services/X/main.py`) → relative imports fail ❌
- **Module execution** (`python -m services.X.main`) → relative imports work ✅

## The Clean Solution: Use Module Execution

**Recommendation:** Always run services as modules, not as direct scripts.

### How to Run Services

#### ❌ DON'T (Direct execution - breaks relative imports):
```bash
python services/auth_service/main.py
python services/vector_store_service/main.py
```

#### ✅ DO (Module execution - works with relative imports):
```bash
python -m services.auth_service.main
python -m services.vector_store_service.main
```

### Why Module Execution is Better

1. **Works with relative imports** - Python knows the package structure
2. **Standard Python practice** - This is how Python packages are meant to be run
3. **No code changes needed** - Services work as-is
4. **pytest compatibility** - pytest uses module execution too
5. **Clean and simple** - No complex try/except import logic needed

### Current Status

✅ **All services now have relative imports**
✅ **pytest works** (uses module execution)
✅ **Module execution works** (`python -m services.X.main`)
❌ **Direct execution fails** (`python services/X/main.py`) - *This is expected and OK*

## Alternative Solution: Hybrid Imports (Complex)

If you MUST support direct execution, you need try/except imports:

```python
# At the very top of main.py (before any other imports)
import sys
from pathlib import Path

# Add project root to sys.path
_root = Path(__file__).parent.parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))
del _root

# Then use try/except for all service imports
try:
    from .config import get_config  # For pytest/module execution
except ImportError:
    from services.auth_service.config import get_config  # For direct execution

try:
    from .models import UserCreate, UserLogin  # Relative
except ImportError:
    from services.auth_service.models import UserCreate, UserLogin  # Absolute
```

**Downsides:**
- Verbose and repetitive
- Must be applied to every import
- Harder to maintain
- Can break with multi-line imports

## Recommendation

**Use module execution exclusively.** It's cleaner, more Pythonic, and works perfectly with pytest.

### Update Documentation

Update all service READMEs to show module execution:

```bash
# Start auth service
python -m services.auth_service.main

# Start vector store service
python -m services.vector_store_service.main
```

### Docker/Production

In Docker and production, use module execution in your CMD/ENTRYPOINT:

```dockerfile
# Dockerfile
CMD ["python", "-m", "services.auth_service.main"]
```

```yaml
# docker-compose.yml
services:
  auth:
    command: python -m services.auth_service.main
```

## Testing Both Modes

### Test Module Execution (Recommended)
```bash
# Should work ✅
python -m services.auth_service.main
```

### Test Pytest
```bash
# Should work ✅
pytest services/auth_service/tests/
```

### Test Direct Execution (Not Supported)
```bash
# Will fail with ImportError ❌ (this is expected)
python services/auth_service/main.py
```

## Summary

**Current state:** ✅ **WORKING**
- Services use relative imports
- Run with `python -m services.X.main`
- pytest works perfectly
- Clean, standard Python approach

**No further changes needed!** Just document that services should be run as modules.
