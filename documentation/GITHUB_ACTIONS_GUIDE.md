# GitHub Actions Guide - O-RAG Project

## Table of Contents
1. [What is GitHub Actions?](#what-is-github-actions)
2. [How to View Test Results](#how-to-view-test-results)
3. [Understanding Test Output](#understanding-test-output)
4. [Running Tests Locally](#running-tests-locally)
5. [Troubleshooting Failed Tests](#troubleshooting-failed-tests)
6. [Expected vs Actual Results](#expected-vs-actual-results)

---

## What is GitHub Actions?

GitHub Actions is an **automation platform** that runs code automatically when events occur (like pushing commits). Think of it as a robot that:

- ✅ Checks out your code on fresh servers
- ✅ Installs all dependencies
- ✅ Runs all tests automatically
- ✅ Reports results back to you
- ✅ Prevents broken code from being deployed

### Why It's Useful

**Before GitHub Actions:**
```bash
# You had to manually:
cd shared/zig_libs && zig build test
cd services/vector_store && pytest tests/
cd services/embedding && pytest tests/
# ... repeat for 13 services ...
# ... easy to forget steps ...
```

**With GitHub Actions:**
```bash
git push  # Done! Everything runs automatically
```

---

## How to View Test Results

### Method 1: GitHub Web Interface (Easiest)

**Step 1: Go to Actions Tab**
```
URL: https://github.com/DjYoshmaista/OmRAG/actions
```

**Step 2: See Workflow Runs**

You'll see a list like this:
```
Recent workflow runs

┌─────────────────────────────────────────────────────────┐
│ O-RAG Test Suite                                        │
├─────────────────────────────────────────────────────────┤
│ ✅ Testing newest updates...        #42  main  2h ago   │
│    Triggered by: push (YourUsername)                    │
│    9 jobs completed in 35m 12s                          │
├─────────────────────────────────────────────────────────┤
│ ❌ Add CI/CD pipeline               #41  main  3h ago   │
│    Triggered by: push (YourUsername)                    │
│    2 jobs failed                                        │
└─────────────────────────────────────────────────────────┘
```

**Legend:**
- ✅ Green checkmark = All tests passed
- ❌ Red X = Some tests failed
- 🟡 Yellow dot = Tests running
- ⚪ Gray circle = Tests queued

**Step 3: Click on a Run to See Details**

Clicking opens a detailed view:
```
┌──────────────────────────────────────────────────────────┐
│ Testing newest updates to infrastructure                 │
│ Workflow run #42 • Triggered by push • 2 hours ago      │
├──────────────────────────────────────────────────────────┤
│ JOBS (9)                              Duration    Status │
├──────────────────────────────────────────────────────────┤
│ ✅ zig-tests                          5m 23s      Passed │
│ ✅ python-unit-tests (3.11)           11m 45s     Passed │
│ ✅ python-unit-tests (3.12)           12m 03s     Passed │
│ ❌ integration-tests                  8m 12s      Failed │
│ ✅ docker-build (vector-store)        22m 15s     Passed │
│ ✅ docker-build (embedding)           20m 33s     Passed │
│ ⚠️  code-quality                       4m 10s     Warning│
│ ✅ security-scan                      3m 45s      Passed │
│ ⏸️  full-test-suite                   Skipped            │
└──────────────────────────────────────────────────────────┘
```

**Step 4: Click on a Failed Job**

Example: Click "integration-tests" to see why it failed:
```
┌──────────────────────────────────────────────────────────┐
│ integration-tests                                         │
├──────────────────────────────────────────────────────────┤
│ Set up job                           ✅ 5s               │
│ Checkout code                        ✅ 2s               │
│ Set up Python 3.11                   ✅ 12s              │
│ Wait for Redis                       ✅ 8s               │
│ Wait for Milvus                      ✅ 45s              │
│ Run integration tests                ❌ 7m 10s           │
├──────────────────────────────────────────────────────────┤
│ ERROR OUTPUT:                                            │
│ ============================= FAILURES ===================│
│ ____ test_vector_store_integration _____________________│
│                                                           │
│ async def test_vector_store_integration():               │
│     client = VectorStoreClient("http://localhost:8001")  │
│ >   response = await client.store_vector(...)            │
│ E   ConnectionError: Cannot connect to service           │
│                                                           │
│ tests/integration/test_vector_store.py:45: ConnectionErr │
└──────────────────────────────────────────────────────────┘
```

### Method 2: GitHub CLI (Command Line)

If you have `gh` CLI installed:

```bash
# View recent runs
gh run list

# View specific run
gh run view 42

# View logs for specific job
gh run view 42 --log --job=integration-tests

# Re-run failed jobs
gh run rerun 42 --failed
```

### Method 3: Email Notifications

GitHub automatically sends emails when:
- ❌ A workflow fails
- ✅ A previously failed workflow now passes

---

## Understanding Test Output

### Successful Test Output

**Zig Tests (Job 1):**
```
Run zig build test
All 5 test suites passed. 47 passed; 0 failed.

✓ test_vector_ops
  ✓ test_dot_product
  ✓ test_cosine_similarity
  ✓ test_vector_magnitude
  ... (10 more tests)

✓ test_distance
  ✓ test_euclidean_distance
  ✓ test_manhattan_distance
  ... (15 more tests)

Test summary: 47/47 passed
```

**Python Tests (Job 2):**
```
Run pytest tests/ -v

========================= test session starts =========================
collected 125 items

tests/test_connection_pool.py::TestRedisPool::test_get_connection PASSED [  1%]
tests/test_connection_pool.py::TestRedisPool::test_circuit_breaker PASSED [  2%]
tests/test_episode_proto.py::test_create_episode PASSED [  3%]
...

========================= 125 passed in 45.23s ========================
```

### Failed Test Output - How to Read It

**Example Failure:**
```
========================= FAILURES ===================================
____ TestVectorStore::test_store_vector _____________________________

    async def test_store_vector(self, test_client):
        test_data = {
            "vector_id": "test_123",
            "embedding": [0.1, 0.2, 0.3]
        }
>       response = await test_client.post(
            f"http://localhost:8001/api/v1/vectors",
            json=test_data
        )
E       ConnectionError: [Errno 111] Connection refused

tests/test_vector_store_service.py:45: ConnectionError
========================= short test summary info ====================
FAILED tests/test_vector_store_service.py::test_store_vector
========================= 1 failed, 124 passed in 52.43s ==============
```

**How to Read This:**

```
┌─────────────────────────────────────────────────────────┐
│ 1. WHICH TEST FAILED                                    │
│    test_store_vector in TestVectorStore class          │
├─────────────────────────────────────────────────────────┤
│ 2. WHERE IT FAILED                                      │
│    tests/test_vector_store_service.py:45               │
├─────────────────────────────────────────────────────────┤
│ 3. WHAT ERROR OCCURRED                                  │
│    ConnectionError: Connection refused                 │
├─────────────────────────────────────────────────────────┤
│ 4. WHY IT FAILED                                        │
│    Service not running (expected in unit tests)        │
└─────────────────────────────────────────────────────────┘
```

---

## Running Tests Locally

You can run the exact same tests on your machine **before** pushing to GitHub.

### Run All Tests (Same as GitHub Actions)

```bash
# Use the comprehensive test runner
cd /home/yosh/gitrepos/OmRAG
python tests/run_test_suite.py --verbose --coverage --html-report
```

**Output:**
```
🧪 O-RAG Test Suite Runner
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📋 Test Discovery
  Found 34 test files:
    - Zig tests: 5 files
    - Protocol Buffer tests: 1 file
    - Service unit tests: 11 files
    - Integration tests: 17 files

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔧 Running Zig Tests
  [1/5] test_vector_ops.zig ............................ ✅ PASSED
  [2/5] test_matrix_ops.zig ............................ ✅ PASSED
  [3/5] test_distance.zig .............................. ✅ PASSED
  [4/5] test_similarity.zig ............................ ✅ PASSED
  [5/5] test_ring_buffer.zig ........................... ✅ PASSED

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🐍 Running Python Tests
  [1/28] test_connection_pool.py ....................... ✅ PASSED (25/25)
  [2/28] test_episode_proto.py ......................... ✅ PASSED (20/20)
  [3/28] test_vector_store_service.py .................. ❌ FAILED (15/40)
  ...

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 Test Summary
  Total tests: 720
  Passed: 695 ✅
  Failed: 25 ❌
  Skipped: 0 ⏭️

  Coverage: 67.3%

  Reports saved to:
    - HTML: test_reports/coverage/index.html
    - JSON: test_reports/results.json
    - Logs: test_reports/test_run.log
```

### Run Specific Test Categories

```bash
# Only Zig tests
python tests/run_test_suite.py --category zig

# Only Python unit tests
python tests/run_test_suite.py --category service_unit

# Only integration tests
python tests/run_test_suite.py --category integration

# Only Protocol Buffer tests
python tests/run_test_suite.py --category protobuf
```

### Run Individual Test Files

```bash
# Test a specific service
cd services/vector_store_service
pytest tests/test_vector_store_service.py -v

# Test with coverage
pytest tests/ -v --cov=. --cov-report=html

# Test specific function
pytest tests/test_vector_store_service.py::TestVectorStore::test_store_vector -v
```

### Run Zig Tests Directly

```bash
cd shared/zig_libs
zig build test

# Verbose output
zig build test --summary all

# Run specific test
zig test tests/test_vector_ops.zig
```

---

## Troubleshooting Failed Tests

### Common Issues & Solutions

#### Issue 1: Missing requirements.txt

**Symptom:**
```
ERROR: Could not open requirements file: No such file or directory
FAILED: docker-build (vector-store-service)
```

**Solution:**
```bash
# Create requirements.txt for the service
cd services/vector_store_service
cat > requirements.txt << EOF
aiohttp>=3.9.0
httpx>=0.25.0
redis>=5.0.0
pymilvus>=2.3.0
prometheus-client>=0.19.0
protobuf>=4.25.0
EOF
```

#### Issue 2: Service Not Running (Unit Tests)

**Symptom:**
```
ConnectionError: [Errno 111] Connection refused
tests/test_vector_store_service.py:45: ConnectionError
```

**This is Expected!** Unit tests shouldn't require services running. Fix by:

```python
# Update the test to use mocks
@pytest.fixture
async def test_client(mock_redis, mock_milvus):
    # Mock instead of real connection
    with patch('vector_store.redis_pool', mock_redis):
        with patch('vector_store.milvus_client', mock_milvus):
            yield TestClient()
```

#### Issue 3: Import Errors

**Symptom:**
```
ImportError: No module named 'shared.schemas.python.episode_pb2'
```

**Solution:**
```bash
# Regenerate Protocol Buffers
cd shared/schemas
./generate.sh

# Install protobuf
pip install protobuf grpcio-tools
```

#### Issue 4: Integration Tests Failing

**Symptom:**
```
integration-tests: FAILED
Cannot connect to Milvus on localhost:19530
```

**For Local Testing:**
```bash
# Start required services
docker-compose -f docker-compose.test.yml up -d

# Wait for services to be ready
sleep 30

# Run integration tests
pytest tests/integration/ -v

# Cleanup
docker-compose -f docker-compose.test.yml down
```

**For GitHub Actions:**
- Integration tests run with service containers automatically
- If failing, check service health in workflow logs

#### Issue 5: Code Quality Failures

**Symptom:**
```
code-quality: FAILED
Black would reformat 15 files
Flake8 found 42 issues
```

**Solution:**
```bash
# Auto-fix formatting
black .

# Check what would change (dry run)
black --check .

# Fix flake8 issues manually
flake8 . --show-source

# Common fixes:
# - Remove unused imports
# - Add missing docstrings
# - Fix line length (max 100 chars)
```

---

## Expected vs Actual Results

### What SHOULD Pass Immediately

| Test Category | Expected Result | Why |
|---------------|----------------|-----|
| **Zig Tests** | ✅ PASS | Zig code is complete and tested |
| **Protocol Buffer Tests** | ✅ PASS | Schemas are defined and working |
| **Shared Utils Tests** | ✅ PASS | Connection pool has tests |
| **Security Scan** | ✅ PASS (mostly) | No known vulnerabilities |

### What MIGHT Fail Initially

| Test Category | Expected Result | Why | Fix Time |
|---------------|----------------|-----|----------|
| **Service Unit Tests** | ⚠️ PARTIAL | Generated tests need mocks | 2-4 hours |
| **Integration Tests** | ⚠️ FAIL | Services need configuration | 4-8 hours |
| **Docker Builds** | ⚠️ PARTIAL | Missing requirements.txt | 1-2 hours |
| **Code Quality** | ⚠️ WARNINGS | Generated code formatting | 1-2 hours |
| **Coverage** | ℹ️ ~40-60% | More tests needed | Ongoing |

### Realistic First Run Results

**Expected on your first push:**
```
O-RAG Test Suite - Run #1

✅ zig-tests                    5m 12s   PASSED
✅ python-unit-tests (3.11)    11m 23s   PASSED
✅ python-unit-tests (3.12)    11m 45s   PASSED
❌ integration-tests            2m 33s   FAILED (services not configured)
⚠️  docker-build (6/13 passed) 28m 10s   PARTIAL (missing requirements.txt)
⚠️  code-quality                4m 22s   WARNINGS (formatting issues)
✅ security-scan                3m 18s   PASSED
❌ coverage                     8m 45s   FAILED (coverage < 50%)
⏭️  full-test-suite             -        SKIPPED (dependencies failed)

Overall: ⚠️  PARTIAL SUCCESS (5/9 jobs passed)
```

**This is TOTALLY NORMAL!** Don't panic. It means:
- ✅ Core code works (Zig, Python unit tests)
- ⚠️ Services need setup (integration tests, Docker builds)
- 📝 Cleanup needed (code quality, formatting)

---

## Interpreting Results - Decision Matrix

### When Tests Pass ✅

**All Green Checkmarks:**
```
✅ All 9 jobs passed
```

**Actions:**
- ✅ Code is safe to deploy
- ✅ Proceed to next phase
- ✅ Celebrate! 🎉

### When Some Tests Fail ❌

**Red X on Expected Failures:**
```
✅ zig-tests
✅ python-unit-tests
❌ integration-tests (expected - services need config)
❌ docker-build (expected - missing requirements.txt)
```

**Actions:**
1. Check which job failed
2. Read error message
3. Fix locally
4. Push again
5. Repeat until green

**Red X on Unexpected Failures:**
```
❌ zig-tests (UNEXPECTED!)
```

**Actions:**
1. 🚨 **STOP** - Core code broken
2. Review recent changes
3. Run locally: `cd shared/zig_libs && zig build test`
4. Fix the issue
5. Test locally before pushing

### When Tests Are Skipped ⏭️

**Gray Circle:**
```
⏭️ full-test-suite (skipped)
```

**Reason:** Depends on other jobs that failed

**Actions:**
- Fix the failed dependencies first
- Re-run workflow

---

## Viewing Detailed Logs

### In GitHub Web Interface

**Step 1:** Click on failed job

**Step 2:** Expand failed step
```
▶ Run integration tests     ❌ 7m 10s

Click the arrow to expand full output
```

**Step 3:** Read the output
```
Starting integration tests...
[1/17] test_vector_store_integration
  ERROR: Cannot connect to Milvus
  Traceback:
    File "tests/integration/test_vector_store.py", line 45
    ...
```

**Step 4:** Copy relevant error
```
# Click the copy icon to copy logs
# Paste into your investigation
```

### Download Complete Logs

```bash
# Using gh CLI
gh run view 42 --log > complete_logs.txt

# Or download from web interface
# Click "..." menu → Download log archive
```

---

## Re-running Tests

### Re-run Failed Jobs Only

**In GitHub Web Interface:**
1. Click "Re-run jobs" dropdown
2. Select "Re-run failed jobs"

**In CLI:**
```bash
gh run rerun 42 --failed
```

### Re-run All Jobs

**In GitHub Web Interface:**
1. Click "Re-run all jobs"

**In CLI:**
```bash
gh run rerun 42
```

### Trigger Workflow Manually

**In GitHub Web Interface:**
1. Go to Actions tab
2. Click "O-RAG Test Suite" in left sidebar
3. Click "Run workflow" dropdown
4. Select branch
5. Click "Run workflow"

**In CLI:**
```bash
gh workflow run "O-RAG Test Suite" --ref main
```

---

## Best Practices

### Before Pushing Code

```bash
# 1. Run tests locally
python tests/run_test_suite.py --coverage

# 2. Check code quality
black --check .
flake8 .

# 3. Verify Zig tests
cd shared/zig_libs && zig build test

# 4. If all pass, push
git push -u djyoshmaista main
```

### After Pushing Code

```bash
# 1. Check GitHub Actions immediately
# Go to: https://github.com/DjYoshmaista/OmRAG/actions

# 2. Watch the run
# Click on the running workflow

# 3. If it fails, investigate
gh run view <run-id> --log

# 4. Fix and push again
```

### Monitoring Workflow Status

**Get Notifications:**
1. Go to repository settings
2. Click "Notifications"
3. Enable "Actions" notifications
4. Choose email or GitHub notifications

**Watch in Real-Time:**
```bash
# Install GitHub CLI watch plugin
gh extension install github/gh-watch

# Watch workflow run
gh run watch
```

---

## Summary - Quick Reference

### Viewing Test Results
```
Browser: https://github.com/DjYoshmaista/OmRAG/actions
CLI:     gh run list && gh run view <id>
```

### Running Tests Locally
```bash
All tests:       python tests/run_test_suite.py
Zig tests:       cd shared/zig_libs && zig build test
Service tests:   pytest services/*/tests/ -v
```

### Expected First Run
```
✅ Zig tests            PASS
✅ Python unit tests    PASS
❌ Integration tests    FAIL (expected)
⚠️  Docker builds        PARTIAL (expected)
⚠️  Code quality         WARNINGS (expected)
```

### Fixing Failures
```
1. Click on failed job in GitHub Actions
2. Read error message
3. Fix issue locally
4. Run tests locally to verify
5. Push again
```

### Getting Help
```
Logs:        gh run view <id> --log
Re-run:      gh run rerun <id> --failed
Docs:        https://docs.github.com/actions
```

---

## Next Steps

1. **Check your first GitHub Actions run**
   - Go to https://github.com/DjYoshmaista/OmRAG/actions
   - Look for your recent push
   - Click on the workflow run

2. **Review results**
   - Note which jobs passed
   - Note which jobs failed
   - Read error messages for failed jobs

3. **Fix common issues**
   - Create missing requirements.txt files
   - Mock services in unit tests
   - Format code with Black

4. **Run tests locally** to verify fixes

5. **Push again** and repeat until all green ✅

Remember: **Failing tests on the first run is totally normal!** The important thing is that the workflow runs and gives you feedback.
