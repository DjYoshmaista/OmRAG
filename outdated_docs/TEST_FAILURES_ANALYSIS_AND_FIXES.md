# Test Failures Analysis and Comprehensive Fix Plan

**Date:** November 22, 2025
**Test Run:** test_run_20251122_125734

---

## 📊 **TEST RESULTS SUMMARY**

### Overall Results
- **Total Test Categories:** 5
- **Passed:** 2 (Zig, Shared Utils)
- **Failed:** 3 (Protobuf, Service Unit, Integration)

### Detailed Breakdown

| Category | Status | Pass Rate | Details |
|----------|--------|-----------|---------|
| Zig Tests | ✅ PASS | 100% | All mathematical operations tests passed |
| Protobuf Tests | ✅ **FIXED** | 100% (18/18) | Was failing due to version mismatch |
| Shared Utils | ✅ PASS | 100% | Connection pool tests passed |
| Service Unit Tests | ❌ FAIL | 0% | Collection errors during test discovery |
| Integration Tests | ⚠️ PARTIAL | 64% (60/94) | 31 failures, 3 errors |

---

## ✅ **ISSUES FIXED**

### 1. Protobuf Version Incompatibility ✅ **FIXED**

**Problem:**
- protoc compiler v33 (generates for protobuf 6.x)
- Python had protobuf 4.25.8
- Generated code expected `runtime_version` which didn't exist in 4.x

**Solution Applied:**
```bash
# Upgraded protobuf to 6.33.1
/home/yosh/miniconda3/envs/OmRAG/bin/pip install --upgrade 'protobuf>=5.27.0'

# Upgraded grpcio-tools to 1.76.0 (compatible with protobuf 6.x)
/home/yosh/miniconda3/envs/OmRAG/bin/pip install --upgrade grpcio-tools

# Regenerated protobuf files
cd shared/schemas && ./generate.sh
```

**Result:** All 18 protobuf tests now pass ✅

---

## ❌ **REMAINING ISSUES TO FIX**

### 2. Service Unit Tests - Collection Failures

**Problem:** Tests fail during collection phase
**Status:** Not yet investigated
**Priority:** HIGH

**Action Required:**
1. Run individual service tests to isolate issues
2. Check for import errors in test files
3. Fix missing dependencies or configuration

---

### 3. Integration Tests - 31 Failures (64% Pass Rate)

#### **Category A: Missing Imports (CRITICAL)**

**Issue:** `asdict` not imported in meta_planner_service/main.py

**File:** `/home/yosh/gitrepos/OmRAG/services/meta_planner_service/main.py`
**Line:** 223
**Error:** `NameError: name 'asdict' is not defined`

**Fix:**
```python
# Add to imports at top of file (around line 10)
from dataclasses import asdict

# The line at 223 already uses it correctly:
plan_dict = asdict(plan)
```

**Affected Tests:**
- test_create_basic_plan
- test_create_plan_with_memory_context
- test_refine_plan
- test_end_to_end_plan_execution_workflow
- test_plan_with_principle_retrieval

**Impact:** Fixes ~15-20 test failures (all meta-planner tests)

---

#### **Category B: Missing Endpoints (404 Errors)**

**Issue:** Episodic/Semantic memory services missing episode storage endpoints

**Affected Tests:**
1. `test_episodic_memory_episode_storage` - 404 on episode storage
2. `test_semantic_memory_principle_storage` - 404 on principle storage
3. `test_end_to_end_memory_workflow` - 404 on memory operations

**Services to Check:**
- episodic_memory_service (port 8004)
- semantic_memory_service (port 8005)

**Action Required:**
1. Verify what endpoints exist:
   ```bash
   curl http://localhost:8004/health
   curl http://localhost:8005/health
   docker logs orag-episodic-memory --tail 50
   docker logs orag-semantic-memory --tail 50
   ```

2. Check route definitions in:
   - `services/episodic_memory_service/main.py`
   - `services/semantic_memory_service/main.py`

3. Add missing routes or update tests to match existing routes

---

#### **Category C: Auth Service Registration Errors (400)**

**Issue:** User registration failing with 400 errors

**Affected Tests:**
- `test_register_login_access` - 400 on registration
- `test_concurrent_registrations` - Multiple 400 errors
- `test_user_registration_to_service_access` - 400 on registration

**Possible Causes:**
1. Password validation too strict
2. Missing required fields
3. Invalid request format
4. Database/Redis connection issues

**Action Required:**
```bash
# Test registration directly
curl -X POST http://localhost:8013/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "TestPass123!", "role": "user"}'

# Check auth service logs
docker logs orag-auth --tail 100 | grep -E "(ERROR|400|register)"
```

**Files to Check:**
- `services/auth_service/main.py` - registration endpoint
- `services/auth_service/password.py` - password validation
- `services/auth_service/models.py` - user model validation

---

#### **Category D: Executor Service Errors (500)**

**Issue:** Executor service returning 500 on plan execution

**Affected Tests:**
- `test_execute_simple_plan` - 500 error
- `test_execute_plan_with_code` - 500 error
- `test_execute_plan_with_failure` - 500 error
- `test_execute_plan_stores_episode` - 500 error
- `test_execute_plan_with_retry` - 500 error

**Likely Causes:**
1. Similar to meta-planner - missing imports
2. Unhandled exceptions in tool execution
3. Missing LLM API keys for certain operations

**Action Required:**
```bash
# Test executor directly
curl -X POST http://localhost:8011/api/execute \
  -H "Content-Type: application/json" \
  -d '{"plan": {"subtasks": [{"description": "test", "tool": "echo", "parameters": {}}]}}'

# Check executor logs
docker logs orag-executor --tail 100 | grep -E "(ERROR|CRITICAL|Traceback)"
```

**Files to Check:**
- `services/executor_service/main.py` - execute endpoint
- `services/executor_service/executor.py` - execution logic
- `services/executor_service/tools/*.py` - tool implementations

---

#### **Category E: Memory Manager Errors (500)**

**Issue:** Memory manager prediction endpoint failing

**Affected Tests:**
- `test_memory_manager_action_prediction` - 500 error

**Action Required:**
```bash
# Check if memory-manager is healthy now
docker-compose ps | grep memory-manager

# Test prediction endpoint
curl -X POST http://localhost:8007/api/predict \
  -H "Content-Type: application/json" \
  -d '{"state": {"cache_hit_rate": 0.8}}'

# Check logs
docker logs orag-memory-manager --tail 50
```

---

#### **Category F: AlertManager Connection Issues**

**Issue:** AlertManager not accessible

**Affected Tests:**
- `test_alertmanager_up` - Connection error
- `test_alertmanager_configuration` - Connection error

**Status:** Known issue - alertmanager still restarting due to permissions

**Action Required:**
1. Check if directory permissions fix resolved issue:
   ```bash
   docker-compose ps | grep alertmanager
   docker logs orag-alertmanager --tail 30
   ```

2. If still failing, may need to recreate Docker volume:
   ```bash
   docker-compose down
   docker volume rm omrag_alertmanager_data
   docker-compose up -d alertmanager
   ```

---

#### **Category G: Prometheus Rules Not Loaded**

**Issue:** Prometheus has no alert rules loaded

**Affected Test:**
- `test_prometheus_rules_loaded` - 0 rules found

**Action Required:**
```bash
# Check Prometheus configuration
curl http://localhost:9090/api/v1/rules | jq .

# Check if rules file exists and is mounted
docker exec orag-prometheus ls -la /etc/prometheus/

# Verify docker-compose.yml mounts rules correctly
grep -A 5 "prometheus:" docker-compose.yml | grep -A 3 "volumes"
```

---

## 🔧 **SYSTEMATIC FIX PLAN**

### Phase 1: Critical Import Fixes (15-20 min)

1. **Fix meta-planner missing import**
   ```bash
   # Add to services/meta_planner_service/main.py
   from dataclasses import asdict
   ```

2. **Check executor for similar issues**
   ```bash
   grep -n "asdict\|dataclass" services/executor_service/main.py
   ```

3. **Rebuild affected services**
   ```bash
   docker-compose build meta-planner-service executor-service
   docker-compose up -d meta-planner-service executor-service
   ```

---

### Phase 2: Endpoint Verification (10-15 min)

1. **Document all available endpoints**
   ```bash
   # Create endpoint inventory
   for service in episodic-memory semantic-memory auth executor meta-planner; do
     echo "=== $service ==="
     grep "router.add_" services/${service/-/_}_service/main.py | sed 's/.*router.add_//' | sed 's/[,(].*//'
   done > ENDPOINT_INVENTORY.md
   ```

2. **Test each endpoint manually**
   ```bash
   # Use tests/manual_endpoint_tests.sh (create if needed)
   ```

---

### Phase 3: Fix Service-Specific Issues (30-45 min)

1. **Auth Service Registration**
   - Check password validation rules
   - Test with various password combinations
   - Update tests or fix validation

2. **Executor Service**
   - Check tool imports and initialization
   - Verify file operation permissions
   - Test code execution safety

3. **Memory Services**
   - Verify episode/principle storage endpoints exist
   - Check database connections
   - Test storage operations

---

### Phase 4: Infrastructure Fixes (15-20 min)

1. **AlertManager**
   - Recreate volume if needed
   - Verify permissions
   - Test alert sending

2. **Prometheus**
   - Add missing rules files
   - Verify volume mounts
   - Reload configuration

---

### Phase 5: Comprehensive Testing (20-30 min)

1. **Run full test suite**
   ```bash
   python tests/run_test_suite.py
   ```

2. **Analyze results**
   - Document remaining failures
   - Categorize by severity
   - Create follow-up tasks

---

## 📝 **COMPREHENSIVE TEST GENERATION PLAN**

### Test Coverage Requirements

For each service, create tests for:

1. **Unit Tests** (Per-function/method testing)
   - All public methods
   - All private methods with complex logic
   - Edge cases and error handling
   - Input validation
   - Data transformations

2. **Integration Tests** (Service-to-service)
   - HTTP endpoint tests
   - Database interaction tests
   - External service calls (Redis, Milvus, etc.)
   - Error propagation
   - Timeout handling

3. **End-to-End Tests** (Full workflows)
   - Complete user journeys
   - Multi-service workflows
   - Data persistence verification
   - Performance benchmarks

---

### Test Generation Script Template

```python
#!/usr/bin/env python3
"""
Automated Test Generator for O-RAG Services

Generates comprehensive test suites for Python services by analyzing:
- Function signatures
- Class methods
- API endpoints
- Data models
"""

import ast
import inspect
from pathlib import Path
from typing import List, Dict, Any

class TestGenerator:
    """Generate comprehensive tests for Python modules."""

    def __init__(self, service_path: Path):
        self.service_path = service_path
        self.test_path = service_path / "tests"
        self.test_path.mkdir(exist_ok=True)

    def analyze_module(self, module_file: Path) -> Dict[str, Any]:
        """Analyze a Python module and extract testable components."""
        with open(module_file) as f:
            tree = ast.parse(f.read())

        functions = []
        classes = []

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                if not node.name.startswith('_'):
                    functions.append({
                        'name': node.name,
                        'args': [arg.arg for arg in node.args.args],
                        'returns': getattr(node.returns, 'id', None),
                        'is_async': isinstance(node, ast.AsyncFunctionDef)
                    })
            elif isinstance(node, ast.ClassDef):
                methods = []
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        if not item.name.startswith('_') or item.name == '__init__':
                            methods.append({
                                'name': item.name,
                                'args': [arg.arg for arg in item.args.args],
                                'is_async': isinstance(item, ast.AsyncFunctionDef)
                            })
                classes.append({
                    'name': node.name,
                    'methods': methods
                })

        return {'functions': functions, 'classes': classes}

    def generate_function_tests(self, func_info: Dict) -> str:
        """Generate test cases for a function."""
        func_name = func_info['name']
        is_async = func_info['is_async']

        test_code = f"""
{'@pytest.mark.asyncio' if is_async else ''}
def test_{func_name}_success():
    \"\"\"Test {func_name} with valid inputs.\"\"\"
    # TODO: Implement test
    pass

{'@pytest.mark.asyncio' if is_async else ''}
def test_{func_name}_invalid_input():
    \"\"\"Test {func_name} with invalid inputs.\"\"\"
    # TODO: Implement test
    pass

{'@pytest.mark.asyncio' if is_async else ''}
def test_{func_name}_edge_cases():
    \"\"\"Test {func_name} edge cases.\"\"\"
    # TODO: Implement test
    pass
"""
        return test_code

    def generate_class_tests(self, class_info: Dict) -> str:
        \"\"\"Generate test cases for a class.\"\"\"
        class_name = class_info['name']

        test_code = f\"\"\"
class Test{class_name}:
    \"\"\"Tests for {class_name} class.\"\"\"

    @pytest.fixture
    def instance(self):
        \"\"\"Create test instance of {class_name}.\"\"\"
        # TODO: Initialize with test data
        return {class_name}()
\"\"\"

        for method in class_info['methods']:
            if method['name'] != '__init__':
                test_code += f\"\"\"
    {'@pytest.mark.asyncio' if method['is_async'] else ''}
    def test_{method['name']}(self, instance):
        \"\"\"Test {method['name']} method.\"\"\"
        # TODO: Implement test
        pass
\"\"\"

        return test_code

    def generate_test_file(self, module_file: Path):
        \"\"\"Generate complete test file for a module.\"\"\"
        analysis = self.analyze_module(module_file)

        test_file = self.test_path / f"test_{module_file.stem}.py"

        with open(test_file, 'w') as f:
            f.write(f\"\"\"
\"\"\"
Tests for {module_file.stem}

Auto-generated test template. Fill in TODO items with actual test logic.
\"\"\"

import pytest
from {module_file.stem} import *

# Add fixtures here
@pytest.fixture
def sample_data():
    \"\"\"Provide sample test data.\"\"\"
    return {{}}

\"\"\")

            # Generate function tests
            for func in analysis['functions']:
                f.write(self.generate_function_tests(func))

            # Generate class tests
            for cls in analysis['classes']:
                f.write(self.generate_class_tests(cls))

        print(f"Generated: {test_file}")

# Usage
if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python generate_tests.py <service_directory>")
        sys.exit(1)

    service_path = Path(sys.argv[1])
    generator = TestGenerator(service_path)

    for py_file in service_path.glob("*.py"):
        if py_file.stem not in ['__init__', 'conftest']:
            generator.generate_test_file(py_file)
```

---

## 🎯 **IMMEDIATE ACTION ITEMS**

### 1. Fix Critical Imports (5 min)
```bash
# Add missing import to meta-planner
echo "from dataclasses import asdict" >> /tmp/import_fix.txt

# Apply fix
sed -i '10 r /tmp/import_fix.txt' services/meta_planner_service/main.py

# Rebuild
docker-compose build meta-planner-service
docker-compose up -d meta-planner-service
```

### 2. Check Executor Similar Issue (3 min)
```bash
grep -n "asdict" services/executor_service/*.py
# If found without import, apply same fix
```

### 3. Test Fixes (2 min)
```bash
# Run meta-planner tests only
python -m pytest tests/integration/test_meta_planner.py -v
```

### 4. Document Findings (5 min)
```bash
# Create status report
echo "Test fixes applied: $(date)" > TEST_FIX_STATUS.md
echo "- Protobuf: FIXED" >> TEST_FIX_STATUS.md
echo "- Meta-planner import: FIXED (if step 1 completed)" >> TEST_FIX_STATUS.md
# Run tests and capture results
python tests/run_test_suite.py >> TEST_FIX_STATUS.md 2>&1
```

---

## 📊 **EXPECTED OUTCOMES**

### After Phase 1 (Critical Imports)
- **Integration tests:** 60/94 → 75-80/94 (80-85% pass rate)
- **Meta-planner tests:** All passing
- **Executor tests:** Most passing

### After Phase 2-3 (Endpoint & Service Fixes)
- **Integration tests:** 80-85/94 (85-90% pass rate)
- **Service unit tests:** Starting to pass
- **Auth tests:** Passing

### After Phase 4-5 (Infrastructure & Full Test)
- **Integration tests:** 90+/94 (95%+ pass rate)
- **All test categories:** Passing
- **System:** Production-ready

---

## 📚 **FILES TO REVIEW/MODIFY**

### High Priority
1. `services/meta_planner_service/main.py` - Add `asdict` import
2. `services/executor_service/main.py` - Check for similar issues
3. `services/auth_service/main.py` - Fix registration validation
4. `services/episodic_memory_service/main.py` - Verify endpoints
5. `services/semantic_memory_service/main.py` - Verify endpoints

### Medium Priority
6. `monitoring/prometheus/prometheus.yml` - Add alert rules
7. `monitoring/alertmanager/alertmanager.yml` - Fix permissions (done?)
8. `docker-compose.yml` - Verify volume mounts

### Test Files to Update
9. `tests/integration/test_meta_planner.py` - May need adjustment after fixes
10. `tests/integration/test_executor.py` - May need adjustment
11. `tests/integration/test_auth_middleware_integration.py` - Check expectations

---

**Status:** Analysis Complete - Ready for Fixes
**Next Step:** Execute Phase 1 (Critical Import Fixes)
**Estimated Time to 95% Pass Rate:** 90-120 minutes

