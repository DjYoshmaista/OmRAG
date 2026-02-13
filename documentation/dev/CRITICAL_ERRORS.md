# CRITICAL_ERRORS.md

**Last Updated**: November 23, 2025
**Total Issues**: 127 (23 Critical, 38 High, 48 Medium, 18 Low)
**Source**: Complete codebase review (November 21, 2025)

---

## Document Purpose

This document provides a **priority-ordered error list** with specific file locations, line numbers, and code fixes for all known issues in the O-RAG system.

**Parent Document**: [PROJECT_STATE.md](./PROJECT_STATE.md) (Master Project State)

**Full Error Report**: [ERRORS_TO_FIX.md](./ERRORS_TO_FIX.md) (Complete 127-issue breakdown)

---

## Quick Navigation

- [Fix Priority Order](#fix-priority-order) - Recommended sequence for fixes
- [Critical Issues (23)](#critical-issues-23) - Will prevent execution
- [High Priority Issues (38)](#high-priority-issues-38) - Will cause runtime failures
- [Medium Priority Issues (48)](#medium-priority-issues-48) - Degraded functionality
- [Low Priority Issues (18)](#low-priority-issues-18) - Code quality

---

## Fix Priority Order

Follow this order to maximize system stability while fixing errors:

### Phase 1: Unblock All Services (Issues 1-10)
These prevent services from starting or importing correctly.

**Estimated Time**: 2-3 hours

1. **Metrics syntax error** → Unblocks ALL services using metrics
2. **Executor config typo** → Unblocks executor service
3. **Executor function order** → Unblocks executor service
4. **Meta-planner imports** → Unblocks meta-planner service
5. **Consolidation syntax** → Unblocks consolidation service
6. **Memory manager imports** → Unblocks memory manager service
7. **Semantic memory imports** → Unblocks semantic memory service
8. **Distillation config** → Unblocks distillation service
9. **Monitoring aggregator duplicates** → Unblocks monitoring
10. **API Gateway rate limiter** → Unblocks gateway

### Phase 2: Fix Auth Service (Issues 2-3, 24-25)
Critical for authentication flow.

**Estimated Time**: 1-2 hours

- Auth service async/sync mismatches
- Type mismatches in UserResponse
- Hardcoded service secret
- Missing exception handling

### Phase 3: Fix Integration Test Failures (Issues 11-23, Current Test Results)
Focus on memory workflow and auth integration tests.

**Estimated Time**: 3-4 hours

- Memory storage 404 errors (missing endpoints)
- Auth middleware token validation
- Concurrent operations handling
- AlertManager not running

### Phase 4: Cleanup & Quality (Remaining Issues)
After all critical and high-priority issues are resolved.

**Estimated Time**: 5-8 hours

- Remove invalid dependencies (asyncio in requirements.txt)
- Fix config attribute mismatches
- Remove code duplication
- Improve error handling

---

## Critical Issues (23)

These errors **will prevent execution** and must be fixed immediately.

### 1. SHARED: Syntax Error in metrics.py ⚠️ **BLOCKS ALL SERVICES**

**File**: `shared/utils/python/metrics.py`
**Lines**: 170, 176
**Impact**: ALL services that import metrics will fail

**Error**:
```python
# WRONG (leading space):
 RL_ACTIONS_TOTAL = Counter(  # Line 170
 RL_REWARDS = Histogram(       # Line 176
```

**Fix**:
```python
# CORRECT (no leading space):
RL_ACTIONS_TOTAL = Counter(
    'omrag_rl_actions_total',
    'Total actions taken by RL agent'
)
RL_REWARDS = Histogram(
    'omrag_rl_rewards',
    'Reward distribution for RL agent'
)
```

**Command to Test**:
```bash
python -c "from shared.utils.python.metrics import RL_ACTIONS_TOTAL"
```

---

### 2. AUTH SERVICE: Synchronous Redis in Async Context

**File**: `services/auth_service/jwt_manager.py`
**Lines**: 218-220 (method def), 257 (redis call), 280-290 (method def), 294 (redis call)
**Impact**: Token blacklisting will block event loop

**Error**:
```python
# Lines 218-220: NOT async but should be
def blacklist_token(self, token: str) -> bool:
    # ...
    self.redis.setex(...)  # Line 257 - blocking call

# Lines 280-290: NOT async but should be
def _is_token_blacklisted(self, token: str) -> bool:
    # ...
    self.redis.exists(...)  # Line 294 - blocking call
```

**Fix**:
```python
# Make methods async
async def blacklist_token(self, token: str) -> bool:
    """Blacklist a JWT token."""
    try:
        jti = self._extract_jti(token)
        if not jti:
            return False

        # Get expiration time
        payload = jwt.decode(token, self.secret_key, algorithms=["HS256"])
        exp = payload.get("exp", 0)
        ttl = max(exp - time.time(), 0)

        # Use async Redis
        await self.redis.setex(
            f"blacklist:{jti}",
            int(ttl),
            "1"
        )
        return True
    except Exception as e:
        logger.error(f"Failed to blacklist token: {e}")
        return False

async def _is_token_blacklisted(self, token: str) -> bool:
    """Check if token is blacklisted."""
    jti = self._extract_jti(token)
    if not jti:
        return False
    return await self.redis.exists(f"blacklist:{jti}")
```

**Also Update**: `main.py:382`
```python
# Change from:
self.jwt_manager.blacklist_token(token)

# To:
await self.jwt_manager.blacklist_token(token)
```

---

### 3. AUTH SERVICE: Type Mismatch in UserResponse

**File**: `services/auth_service/user_store.py`
**Lines**: 385-386
**Impact**: User retrieval returns wrong types

**Error**:
```python
# user_store.py line 385-386:
created_at=user.created_at.isoformat(),  # Returns str
last_login=user.last_login.isoformat() if user.last_login else None,  # Returns str

# But models.py line 43-44:
created_at: datetime  # Expects datetime
last_login: Optional[datetime]  # Expects datetime
```

**Fix**:
```python
# Pass datetime objects directly
return UserResponse(
    user_id=user.user_id,
    username=user.username,
    email=user.email,
    full_name=user.full_name,
    roles=user.roles,
    is_active=user.is_active,
    created_at=user.created_at,  # Pass datetime directly
    last_login=user.last_login    # Pass datetime directly
)
```

---

### 4. EXECUTOR SERVICE: Functions Called Before Definition

**File**: `services/executor_service/main.py`
**Lines**: 18-23 (calls), 46-60 (definitions)
**Impact**: Service fails to start with NameError

**Error**:
```python
# Lines 18-23: Called at module level
configure_logging(...)  # ❌ Undefined at this point
logger = get_logger(__name__)  # ❌ Undefined

# Lines 46-60: Where functions are actually defined
def configure_logging(...):
    ...
def get_logger(...):
    ...
```

**Fix Option 1** (Recommended): Use shared utilities
```python
# Line 18-23: Replace with:
from shared.utils.python import configure_logging, get_logger

configure_logging(
    service_name="executor",
    log_level=config.log_level
)
logger = get_logger(__name__)
```

**Fix Option 2**: Move function definitions before usage
```python
# Move lines 46-60 to before line 18
```

---

### 5. EXECUTOR SERVICE: Typo in Config Variable

**File**: `services/executor_service/config.py`
**Line**: 230
**Impact**: All imports of `config` will fail with NameError

**Error**:
```python
# Line 230:
nconfig = load_config()  # ❌ WRONG variable name
```

**Fix**:
```python
# Line 230:
config = load_config()  # ✅ CORRECT
```

---

### 6. META-PLANNER: Missing asdict Import

**File**: `services/meta_planner_service/main.py`
**Lines**: 240, 380 (usage)
**Impact**: Plan serialization fails with NameError

**Error**:
```python
# Uses asdict() but never imports it
return web.json_response(asdict(plan))  # Line 240, 380
```

**Fix**:
```python
# Add to imports at top of file:
from dataclasses import asdict
```

---

### 7. META-PLANNER: Undefined load_config Function

**File**: `services/meta_planner_service/main.py`
**Line**: 10 (import), 41 (usage)
**Impact**: Service fails to start

**Error**:
```python
# Line 10:
from config import config  # Imports config object

# Line 41:
self.config = load_config()  # ❌ But calls load_config()
```

**Fix**:
```python
# Line 10: Change to:
from config import load_config

# OR Line 41: Change to:
from config import config
# ... and later:
self.config = config
```

---

### 8. CONSOLIDATION SERVICE: Syntax Error - Missing try

**File**: `services/consolidation_service/main.py`
**Line**: 137
**Impact**: Service fails to parse

**Error**:
```python
# Line 137: Malformed code
from tasks import app as celery_app            inspect = celery_app.control.inspect()
# ↑ Import runs directly into method body
```

**Fix**:
```python
# Line 137: Add proper try block
try:
    from tasks import app as celery_app
    inspect = celery_app.control.inspect()
    # ... rest of method
```

---

### 9. MEMORY MANAGER: Missing numpy Import

**File**: `services/memory_manager_service/main.py`
**Lines**: 214, 229, 235, 445 (usage)
**Impact**: State updates fail with NameError

**Error**:
```python
# Uses np.array() but never imports numpy
state_array = np.array([...])  # Lines 214, 229, 235, 445
```

**Fix**:
```python
# Add to imports at top of file:
import numpy as np
```

---

### 10. MEMORY MANAGER: Relative Import Error

**File**: `services/memory_manager_service/rl_agent.py`
**Line**: 21
**Impact**: RL agent fails to import

**Error**:
```python
# rl_agent.py Line 21:
from .config import RLConfig  # ❌ Relative import

# But main.py imports absolutely:
from rl_agent import RLMemoryAgent  # Expects absolute
```

**Fix**:
```python
# rl_agent.py Line 21: Change to absolute import
from config import RLConfig
```

---

### 11. SEMANTIC MEMORY: Missing Imports

**File**: `services/semantic_memory_service/main.py`
**Lines**: 153 (np), 184/209/224/290 (ParseDict/MessageToDict)
**Impact**: Principle storage and retrieval fail

**Error**:
```python
# Uses without importing:
np.array(...)  # Line 153
MessageToDict(...)  # Lines 184, 224
ParseDict(...)  # Lines 209, 290
```

**Fix**:
```python
# Add to imports at top of file:
import numpy as np
from google.protobuf.json_format import MessageToDict, ParseDict
from shared.schemas.python.principle_pb2 import Principle
```

---

### 12. DISTILLATION SERVICE: Non-existent Config Attributes

**File**: `services/distillation_service/main.py`
**Lines**: 97-98
**Impact**: Ranker initialization fails

**Error**:
```python
# Line 97-98:
reranking_enabled=self.config.ranking.reranking_enabled,  # ❌ Wrong path
diversity_threshold=self.config.ranking.diversity_threshold  # ❌ Doesn't exist
```

**Fix**:
```python
# Check config.py for correct attributes, likely:
reranking_enabled=self.config.reranking.enabled,
# Remove diversity_threshold reference entirely
```

---

### 13. MONITORING AGGREGATOR: Duplicate Initialization

**File**: `services/monitoring_aggregator_service/main.py`
**Lines**: 110-123 (first), 121-123 (duplicate)
**Impact**: Overwrites initial configuration

**Fix**:
```python
# Remove lines 121-123 (exact duplicates of earlier lines)
```

---

### 14. MONITORING AGGREGATOR: Non-existent Config Attributes

**File**: `services/monitoring_aggregator_service/main.py`
**Lines**: 104-108
**Impact**: Configuration fails

**Error**:
```python
config.query_timeout  # ❌ Doesn't exist
config.cache_ttl      # ❌ Doesn't exist
```

**Fix**: Check `config.py` for correct attribute names and update references.

---

### 15. API GATEWAY: Massive Code Duplication

**File**: `services/api_gateway/src/rate_limiter.zig`
**Lines**: 80-127 (duplicates of 52-78)
**Impact**: Confusing code, potential logic errors

**Fix**:
```zig
// Remove lines 80-127 completely (exact duplicates)
```

---

### 16. API GATEWAY: Incorrect Config Import

**File**: `services/api_gateway/src/rate_limiter.zig`
**Line**: 3
**Impact**: Rate limiting fails to compile

**Error**:
```zig
// Wrong:
const Config = @import("config.zig");
```

**Fix**:
```zig
// Correct:
const Config = @import("config.zig").Config;
```

---

### 17. DOCKER COMPOSE: Wrong Port for Embedding Service

**File**: `docker-compose.yml`
**Line**: 344
**Impact**: Executor can't reach embedding service

**Error**:
```yaml
# Line 344:
- EXECUTOR_MEMORY__EMBEDDING_URL=http://embedding-service:8001  # ❌ WRONG
```

**Fix**:
```yaml
# Line 344:
- EXECUTOR_MEMORY__EMBEDDING_URL=http://embedding-service:8002  # ✅ CORRECT
```

---

### 18-23. MULTIPLE SERVICES: Invalid asyncio Dependency

**Files**:
- `services/vector_store_service/requirements.txt:8`
- `services/caching_service/requirements.txt:5`
- `services/memory_manager_service/requirements.txt:10`
- `services/consolidation_service/requirements.txt:5`
- `services/embedding_service/requirements.txt:14`
- `services/episodic_memory_service/requirements.txt` (if present)

**Impact**: pip install fails or warns

**Error**:
```txt
asyncio  # ❌ Part of Python stdlib, not a pip package
```

**Fix**:
```bash
# Remove 'asyncio' line from all requirements.txt files
sed -i '/^asyncio$/d' services/*/requirements.txt
```

---

## High Priority Issues (38)

These errors **will cause runtime failures** but services can start.

### 24. AUTH SERVICE: Hardcoded Service Secret

**File**: `services/auth_service/main.py:683`
**Severity**: 🔴 SECURITY RISK

**Error**:
```python
if service_request.service_secret != "CHANGE_THIS_SERVICE_SECRET":
```

**Fix**:
```python
# In config.py, add:
SERVICE_SECRET: str = os.getenv("SERVICE_SECRET", "CHANGE_THIS_SERVICE_SECRET")

# In main.py line 683:
if service_request.service_secret != self.config.SERVICE_SECRET:
```

---

### 25. AUTH SERVICE: Missing JWT Exception Handling

**File**: `services/auth_service/jwt_manager.py:128-134`
**Impact**: Inconsistent error handling

**Issue**: `create_refresh_token()` doesn't have try-catch like `create_access_token()` does

**Fix**: Add consistent error handling matching `create_access_token()` pattern

---

### 26. CACHING SERVICE: Incorrect Config Attribute References

**File**: `services/caching_service/main.py:101-105`
**Impact**: Configuration initialization fails

**Error**:
```python
self.config.l1.enabled        # ❌ Doesn't exist
self.config.l2.enabled        # ❌ Doesn't exist
self.config.l2.host           # ❌ Doesn't exist
self.config.hot_key_detection # ❌ Should be hot_key
```

**Fix**: Check `config.py` for correct attribute paths and update

---

### 27. CACHING SERVICE: LRU Cache Doesn't Update Value

**File**: `services/caching_service/cache.py:53-66`
**Impact**: Cache returns stale values

**Error**:
```python
if key in self.cache:
    self.cache.move_to_end(key)  # ❌ Moves but doesn't update value!
    return self.cache[key]  # Returns OLD value
```

**Fix**:
```python
if key in self.cache:
    self.cache.move_to_end(key)

# ALWAYS update value:
self.cache[key] = value
```

---

### 28-61. Additional High Priority Issues

See [ERRORS_TO_FIX.md](./ERRORS_TO_FIX.md) for complete list of remaining high-priority issues covering:
- Config attribute mismatches in multiple services
- Missing error handling
- Type annotation errors
- Async/await pattern violations
- Resource cleanup issues

---

## Medium Priority Issues (48)

These cause **degraded functionality** but don't prevent execution.

Issues include:
- Deprecated API usage
- Missing validation in endpoints
- Suboptimal error messages
- Missing type hints
- Inconsistent naming conventions
- Performance issues (non-critical)

See [ERRORS_TO_FIX.md](./ERRORS_TO_FIX.md) for complete breakdown.

---

## Low Priority Issues (18)

These are **code quality improvements** that don't affect functionality.

Issues include:
- Code duplication (non-critical)
- Missing docstrings
- Unused imports
- TODO comments that should be addressed
- Formatting inconsistencies

See [ERRORS_TO_FIX.md](./ERRORS_TO_FIX.md) for complete breakdown.

---

## Testing After Fixes

### Verify Critical Fixes

```bash
# 1. Test metrics import (Issue 1)
python -c "from shared.utils.python.metrics import RL_ACTIONS_TOTAL"

# 2. Test executor service imports (Issues 4-5)
python -c "from services.executor_service.config import config"
python -c "from services.executor_service.main import ExecutorService"

# 3. Test meta-planner imports (Issues 6-7)
python -c "from services.meta_planner_service.main import MetaPlannerService"

# 4. Test memory manager imports (Issues 9-10)
python -c "from services.memory_manager_service.rl_agent import RLMemoryAgent"

# 5. Test semantic memory imports (Issue 11)
python -c "from services.semantic_memory_service.main import SemanticMemoryService"

# 6. Test API Gateway build (Issues 15-16)
cd services/api_gateway && zig build
```

### Run Test Suite

```bash
# Full test suite
/home/yosh/miniconda3/envs/OmRAG/bin/python tests/run_test_suite.py

# Service-specific tests
pytest services/auth_service/tests/ -v
pytest services/executor_service/tests/ -v

# Integration tests
pytest tests/integration/test_memory_workflow.py -v
pytest tests/integration/test_auth_middleware_integration.py -v
```

### Verify Services Start

```bash
# Rebuild and restart all services
docker-compose build
docker-compose up -d

# Check all services healthy
docker ps --format "table {{.Names}}\t{{.Status}}"

# Check service logs for errors
for service in auth executor meta-planner memory-manager semantic-memory; do
    echo "=== $service ==="
    docker logs orag-$service --tail 20 | grep -i error
done
```

---

## Progress Tracking

### Fixed (Recent Sessions)

- ✅ **Executor service __init__.py** - Removed relative imports (Nov 23)
- ✅ **Protobuf conflict** - Renamed common.proto → omrag_common.proto (Nov 22)
- ✅ **Import structure** - Added conftest.py files (Nov 22)
- ✅ **Test fixtures** - Fixed sample_principle schema (Nov 22)

### In Progress

- 🔄 **Critical Fixes** - Phase 1 (Issues 1-10)
- 🔄 **Auth Service Fixes** - Phase 2 (Issues 2-3, 24-25)
- 🔄 **Integration Tests** - Debugging 404 errors

### Not Started

- ⏳ **Config Attribute Fixes** - Phase 4
- ⏳ **Code Quality** - Phase 4
- ⏳ **Performance Optimizations** - Phase 5

---

## Automated Fix Scripts

### Quick Fix: Remove asyncio from requirements.txt

```bash
#!/bin/bash
# Remove invalid asyncio dependency from all requirements.txt
find services -name "requirements.txt" -exec sed -i '/^asyncio$/d' {} \;
echo "✅ Removed asyncio from all requirements.txt files"
```

### Quick Fix: Fix Leading Spaces in metrics.py

```bash
#!/bin/bash
# Fix leading spaces in metrics.py lines 170, 176
sed -i '170s/^ //' shared/utils/python/metrics.py
sed -i '176s/^ //' shared/utils/python/metrics.py
echo "✅ Fixed metrics.py syntax errors"
```

---

## Summary

| Priority | Count | Estimated Fix Time | Blockers? |
|---|---|---|---|
| **Critical** | 23 | 6-8 hours | Yes - prevent execution |
| **High** | 38 | 8-12 hours | Yes - cause runtime failures |
| **Medium** | 48 | 10-15 hours | No - degraded functionality |
| **Low** | 18 | 4-6 hours | No - code quality only |
| **TOTAL** | **127** | **28-41 hours** | |

**Recommended Approach**: Fix in phases following the [Fix Priority Order](#fix-priority-order) above.

**Quick Wins** (< 5 minutes each):
1. Issue 1: metrics.py syntax (2 lines)
2. Issue 5: executor config typo (1 line)
3. Issues 18-23: Remove asyncio dependencies (1 command)
4. Issue 17: Docker compose port fix (1 line)

**After Quick Wins**: Integration test pass rate should improve from 79.8% → ~85%

---

**Navigation**:
- **Parent**: [PROJECT_STATE.md](./PROJECT_STATE.md) (Master Project State)
- **System Status**: [CURRENT_STATE.md](./CURRENT_STATE.md) (Test results, service health)
- **Commands**: [INTEGRATION_GUIDE.md](./INTEGRATION_GUIDE.md) (Deployment commands)
- **Full Report**: [ERRORS_TO_FIX.md](./ERRORS_TO_FIX.md) (Complete 127-issue breakdown)
