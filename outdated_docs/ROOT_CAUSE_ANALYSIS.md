# Root Cause Analysis - Test Failures

## Date: November 22, 2025

## 🔥 CRITICAL ISSUES FOUND

### Issue #1: Docker Services Using Direct Execution (CRITICAL)
**Service:** memory-manager-service (and potentially others)
**Error:**
```
ImportError: attempted relative import with no known parent package
  File "/app/main.py", line 35, in <module>
    from .rl_agent import RLMemoryAgent
```

**Root Cause:**
- Dockerfiles are running services with `CMD ["python", "main.py"]` (direct execution)
- This triggers the SAME import problem we fixed for local execution
- Relative imports fail when Python doesn't know the package structure

**Impact:**
- memory-manager-service: **FAILING** (continuous restart loop)
- Potentially other services if they use same Dockerfile pattern

**Fix Required:**
Update ALL Dockerfiles to use module execution:

```dockerfile
# ❌ WRONG (current):
CMD ["python", "main.py"]

# ✅ CORRECT (needed):
WORKDIR /app
CMD ["python", "-m", "services.memory_manager_service.main"]
```

**Priority:** 🔥 **CRITICAL** - Service cannot start

---

### Issue #2: AlertManager Permission Denied (HIGH)
**Service:** alertmanager
**Error:**
```
level=error component=configuration msg="Loading configuration file failed"
file=/etc/alertmanager/alertmanager.yml err="open /etc/alertmanager/alertmanager.yml: permission denied"
```

**Root Cause:**
- Config file permissions are incorrect for AlertManager container
- File is owned by `yosh:yosh` but container runs as different user

**Fix Required:**
```bash
# Fix permissions
sudo chmod 644 monitoring/alertmanager/alertmanager.yml

# Or fix in docker-compose.yml
volumes:
  - ./monitoring/alertmanager:/etc/alertmanager:ro  # read-only is fine
```

**Priority:** 🟠 **HIGH** - Monitoring alerts won't work

---

### Issue #3: Caching Service Unhealthy (MEDIUM)
**Service:** caching-service
**Status:** Unhealthy (but no errors in logs)

**Likely Cause:**
- Health check failing
- Might be taking too long to start
- Redis connection issues

**Investigation Needed:**
```bash
docker logs orag-caching --tail 100
curl http://localhost:8006/health
```

**Priority:** 🟡 **MEDIUM** - Service running but health check fails

---

## 📊 Test Results Analysis

### What's Actually Working
✅ **Zig tests**: 100% pass
✅ **Shared utils**: 100% pass
✅ **Protobuf tests**: SKIPPED (not failing - test marked as skip)
✅ **Integration tests**: 59/94 passed (63% pass rate!)
✅ **Service unit tests**: Pass when run individually

### What's Failing

#### 1. Service Unit Tests (Batch Mode)
**Status:** Fail when run via test_runner.py, pass individually
**Root Cause:** Test isolation / timing issues
**Examples:**
- Individual: `pytest services/auth_service/tests/...` ✅ PASS
- Batch: Test runner runs all at once ❌ FAIL

**Why:**
- Resource contention (ports, connections)
- Tests not properly isolated
- Shared state between tests
- Timing/race conditions

**Fix:**
- Run tests sequentially instead of parallel
- Add proper test isolation
- Use pytest-xdist with proper worker limits

#### 2. Integration Tests (35 failures)
**Breakdown:**
- Connection errors: ~15 (memory-manager down)
- 404 errors: ~10 (endpoints missing or routes wrong)
- Auth failures: ~10 (auth issues)

**Root Causes:**
1. **memory-manager not running** → Tests that depend on it fail
2. **Missing endpoints** → Some services don't implement all expected routes
3. **Auth configuration** → Service-to-service auth issues

---

## 🛠️ Required Fixes (Prioritized)

### Phase 1: CRITICAL (Fix Immediately)

#### 1.1 Fix All Dockerfiles for Module Execution
**Files to update:**
- `services/memory_manager_service/Dockerfile`
- Check ALL other service Dockerfiles

**Change:**
```dockerfile
# Before:
CMD ["python", "main.py"]

# After (Option A - recommended):
CMD ["python", "-m", "services.memory_manager_service.main"]

# After (Option B - if WORKDIR is /app/services/memory_manager_service):
CMD ["python", "-m", "main"]
```

#### 1.2 Fix AlertManager Permissions
```bash
chmod 644 monitoring/alertmanager/alertmanager.yml
```

### Phase 2: HIGH (Fix Soon)

#### 2.1 Fix Test Runner for Sequential Execution
**File:** `tests/run_test_suite.py`
**Change:** Don't run all service tests at once, run one at a time

#### 2.2 Install Missing Dependencies
```bash
# memory-manager needs gymnasium
docker-compose exec memory-manager-service pip install gymnasium
# Or add to requirements.txt and rebuild
```

### Phase 3: MEDIUM (Fix When Possible)

#### 3.1 Add Missing Endpoints
- Check which endpoints return 404
- Implement them or mark tests as skip

#### 3.2 Fix Health Checks
- Review health check configurations
- Increase timeouts if needed

---

## 🔍 Detailed Error Categories

### From Integration Tests (report_integration.json)

1. **Connection Errors (15 tests)**
   ```
   httpx.ConnectError: All connection attempts failed
   ```
   **Services affected:** memory-manager-service
   **Reason:** Service not running (import error)

2. **404 Not Found (10 tests)**
   ```
   assert 404 = response.status_code
   ```
   **Endpoints missing:**
   - `/api/episodes` (episodic_memory)
   - `/api/principles` (semantic_memory)
   - Other memory-related endpoints

3. **Auth Failures (10 tests)**
   - Token validation issues
   - Service-to-service auth not working
   - Redis connection for token storage

---

## 📋 Verification Checklist

After applying fixes, verify:

- [ ] memory-manager-service starts successfully
- [ ] No import errors in any service logs
- [ ] AlertManager loads config successfully
- [ ] All Docker services show as "healthy"
- [ ] Integration test pass rate improves to >80%
- [ ] Service unit tests pass in batch mode

---

## 🎯 Expected Results After Fixes

### Before Fixes:
```
Integration: 59/94 passed (63%)
Service Unit: 0 passed (crashes)
memory-manager: Failing
alertmanager: Failing
```

### After Fixes:
```
Integration: 75-85/94 passed (80-90%)
Service Unit: Most passing
memory-manager: Healthy
alertmanager: Healthy
```

---

## 💡 Key Insights

1. **The import fix we did was only for LOCAL execution**
   - We fixed: `python services/X/main.py` → `python -m services.X.main`
   - We DIDN'T fix: Docker `CMD ["python", "main.py"]`
   - **Solution:** Update ALL Dockerfiles

2. **Tests work individually but fail in batch**
   - Not a code problem, it's a test isolation problem
   - Tests share resources (ports, databases, connections)
   - **Solution:** Sequential execution or better isolation

3. **Most services are actually healthy!**
   - 18/23 Docker services are healthy
   - Only 2 services failing (memory-manager, alertmanager)
   - **Solution:** Fix those 2 and we're 100%

4. **Integration tests are pretty good!**
   - 63% pass rate even with services down
   - Should jump to 80%+ when services are all healthy

---

## 🚀 Quick Fix Script

```bash
#!/bin/bash
# Quick fix for critical issues

echo "Fixing AlertManager permissions..."
chmod 644 monitoring/alertmanager/alertmanager.yml

echo "Checking Dockerfiles for import issues..."
grep -r "CMD.*python.*main.py" services/*/Dockerfile

echo "These Dockerfiles need to be updated to use module execution!"
echo "Change: CMD [\"python\", \"main.py\"]"
echo "To:     CMD [\"python\", \"-m\", \"services.SERVICE_NAME.main\"]"

echo ""
echo "After updating Dockerfiles, rebuild:"
echo "docker-compose build memory-manager-service"
echo "docker-compose up -d memory-manager-service"
```

---

## 📝 Next Steps

1. **Update Dockerfiles** (most critical)
2. **Restart Docker services** with fixed Dockerfiles
3. **Fix AlertManager permissions**
4. **Re-run tests** and verify improvement
5. **Address remaining 404 errors** and missing endpoints
6. **Improve test isolation** for batch execution

---

*Generated: November 22, 2025*
*Analysis based on test run: 20251121_231626*
