# Quick Start: Testing & GitHub Actions

**TL;DR:** You just pushed code. Here's how to check if tests passed and what to do about failures.

---

## 1. Check GitHub Actions (30 seconds)

### Go to your repository's Actions tab:
```
https://github.com/DjYoshmaista/OmRAG/actions
```

### You'll see something like this:

```
┌───────────────────────────────────────────────────────────┐
│ O-RAG Test Suite                                          │
│                                                           │
│ ✅ Testing newest updates...    #42  main  5 minutes ago │
│    9 jobs • 35m 12s                                      │
│                                                           │
│ or                                                        │
│                                                           │
│ ❌ Testing newest updates...    #42  main  5 minutes ago │
│    2 failed, 7 passed • 28m 45s                          │
└───────────────────────────────────────────────────────────┘
```

### What the symbols mean:
- **✅ Green checkmark** = All tests passed! You're good to go!
- **❌ Red X** = Some tests failed. Click to see which ones.
- **🟡 Yellow dot** = Tests currently running. Wait a few minutes.
- **⚪ Gray circle** = Tests queued/waiting to start.

---

## 2. If Tests Are Running 🟡 (Wait)

**What's happening:**
- GitHub is setting up fresh servers
- Installing dependencies
- Running your tests

**How long it takes:**
- Usually: 30-45 minutes total
- Fastest jobs: 5 minutes (Zig tests, security scan)
- Slowest jobs: 25-30 minutes (Docker builds)

**What to do:**
- ☕ Grab coffee
- Check back in 10 minutes
- You'll get an email when it finishes

---

## 3. If All Tests Passed ✅ (Celebrate!)

**Congratulations!** Your code is:
- ✅ Passing all tests
- ✅ Following code quality standards
- ✅ Security-scanned and clean
- ✅ Ready for deployment

**What to do next:**
- Continue with next development phase
- Or review the test reports for coverage stats

---

## 4. If Some Tests Failed ❌ (Don't Panic!)

### This is NORMAL on first run! Here's what to check:

### Step 1: Click on the failed workflow run

You'll see which jobs failed:
```
┌─────────────────────────────────────────────────┐
│ JOBS (9)                     Duration    Status │
├─────────────────────────────────────────────────┤
│ ✅ zig-tests                 5m 23s      Passed │
│ ✅ python-unit-tests (3.11)  11m 45s     Passed │
│ ✅ python-unit-tests (3.12)  12m 03s     Passed │
│ ❌ integration-tests          8m 12s     Failed │  ← Click this
│ ⚠️  docker-build (partial)   28m 10s     Partial│
│ ⚠️  code-quality              4m 10s     Warning│
│ ✅ security-scan             3m 45s      Passed │
│ ✅ coverage                  8m 33s      Passed │
│ ⏭️  full-test-suite          Skipped            │
└─────────────────────────────────────────────────┘
```

### Step 2: Read the error message

Click on the failed job → Find the red ❌ step → Read the error:

```
Run integration tests

================= FAILURES =================
____ test_vector_store_integration _________

ConnectionError: Cannot connect to Milvus
  File "tests/integration/test_vector_store.py", line 45
```

### Step 3: Check if it's an "Expected Failure"

| Error | Expected? | Fix |
|-------|-----------|-----|
| **Missing requirements.txt** | ✅ Yes | Create the file (see below) |
| **Service not running** | ✅ Yes | Mock the service (see below) |
| **Formatting issues** | ✅ Yes | Run `black .` |
| **Import error** | ✅ Yes | Install dependencies |
| **Zig test failed** | ❌ NO! | 🚨 Core code broken! |
| **Protocol buffer error** | ❌ NO! | 🚨 Schema broken! |

---

## 5. Common Fixes (Quick Solutions)

### Fix #1: Missing requirements.txt

**Error:**
```
ERROR: Could not open requirements file
docker-build (vector-store-service): FAILED
```

**Fix:**
```bash
cd services/vector_store_service
cat > requirements.txt << 'EOF'
aiohttp>=3.9.0
httpx>=0.25.0
redis>=5.0.0
pymilvus>=2.3.0
prometheus-client>=0.19.0
protobuf>=4.25.0
EOF

git add requirements.txt
git commit -m "Add requirements.txt for vector_store_service"
git push -u djyoshmaista main
```

**Repeat for each service that failed.**

### Fix #2: Code Formatting Issues

**Error:**
```
code-quality: FAILED
Black would reformat 15 files
```

**Fix:**
```bash
# Auto-format all Python code
black .

# Check what changed
git diff

# Commit
git add -A
git commit -m "Format code with Black"
git push -u djyoshmaista main
```

### Fix #3: Service Connection Errors (Unit Tests)

**Error:**
```
ConnectionError: [Errno 111] Connection refused
test_vector_store_service.py:45: ConnectionError
```

**This is expected!** Unit tests shouldn't connect to real services.

**Fix:** Update tests to use mocks (see `documentation/TESTING_GUIDE.md`)

### Fix #4: Integration Tests Failing

**Error:**
```
integration-tests: FAILED
Cannot connect to Milvus on localhost:19530
```

**In GitHub Actions:** The workflow provides Redis/Milvus containers automatically. If failing, it's usually a configuration issue.

**Locally:** Start test services first:
```bash
docker-compose -f docker-compose.test.yml up -d
pytest tests/integration/ -v
docker-compose -f docker-compose.test.yml down
```

---

## 6. Running Tests Locally (Before Pushing)

### Run ALL tests (what GitHub Actions does):
```bash
cd /home/yosh/gitrepos/OmRAG
python tests/run_test_suite.py --verbose
```

### Run ONLY Zig tests:
```bash
cd /home/yosh/gitrepos/OmRAG/shared/zig_libs
zig build test
```

### Run ONLY Python tests:
```bash
cd /home/yosh/gitrepos/OmRAG
pytest services/vector_store_service/tests/ -v
```

### Check code quality:
```bash
# Format check
black --check .

# Auto-format
black .

# Linting
flake8 .
```

---

## 7. Test Results Summary - What to Expect

### First Push (Realistic Expectations)

| Job | Expected Status | Notes |
|-----|----------------|-------|
| **zig-tests** | ✅ PASS | Core math is solid |
| **python-unit-tests** | ✅ PASS | Most should work |
| **integration-tests** | ❌ FAIL | Needs service config |
| **docker-build** | ⚠️ PARTIAL | Some missing requirements.txt |
| **code-quality** | ⚠️ WARNING | Formatting issues |
| **security-scan** | ✅ PASS | No vulnerabilities |
| **coverage** | ℹ️ 40-60% | Baseline established |
| **full-test-suite** | ⏭️ SKIP | Depends on others |

**Overall: 4-5 jobs passing on first run is EXCELLENT!**

### After Fixes (Goal)

| Job | Target Status |
|-----|--------------|
| **zig-tests** | ✅ PASS |
| **python-unit-tests** | ✅ PASS |
| **integration-tests** | ✅ PASS |
| **docker-build** | ✅ PASS |
| **code-quality** | ✅ PASS |
| **security-scan** | ✅ PASS |
| **coverage** | ✅ >70% |
| **full-test-suite** | ✅ PASS |

---

## 8. Troubleshooting Decision Tree

```
┌─────────────────────────────┐
│ Check GitHub Actions        │
│ Is it green ✅?             │
└──────┬──────────────────────┘
       │
   YES │  NO
       │  │
       │  ▼
       │  ┌─────────────────────────────┐
       │  │ Which job failed?           │
       │  └──┬──────────────────────────┘
       │     │
       │     ├─ zig-tests ❌ → 🚨 STOP! Core code broken
       │     │                   Fix immediately
       │     │
       │     ├─ docker-build ⚠️ → Missing requirements.txt
       │     │                    Create files + push
       │     │
       │     ├─ code-quality ⚠️ → Run `black .` + push
       │     │
       │     ├─ integration ❌ → Expected first time
       │     │                   Fix service mocking
       │     │
       │     └─ security ❌ → Check dependencies
       │                     Update vulnerable packages
       │
       ▼
   ┌─────────────────────────────┐
   │ All green! ✅               │
   │ Continue development        │
   └─────────────────────────────┘
```

---

## 9. Quick Commands Cheat Sheet

```bash
# View GitHub Actions status (CLI)
gh run list
gh run view <id>

# Run all tests locally
cd /home/yosh/gitrepos/OmRAG
python tests/run_test_suite.py --verbose

# Run only Zig tests
cd shared/zig_libs && zig build test

# Run only service tests
pytest services/*/tests/ -v

# Format code
black .

# Check formatting without changing
black --check .

# Lint code
flake8 .

# Fix and push
git add -A
git commit -m "Fix failing tests"
git push -u djyoshmaista main
```

---

## 10. Getting Help

### Where to Look

1. **GitHub Actions Guide** (detailed): `documentation/GITHUB_ACTIONS_GUIDE.md`
2. **Testing Guide** (comprehensive): `documentation/TESTING_GUIDE.md`
3. **Docker Guide**: `DOCKER.md`
4. **This file** (quick reference): `QUICK_START_TESTING.md`

### Interpreting Specific Errors

**"No module named..."**
→ Missing dependency. Install it: `pip install <package>`

**"Connection refused"**
→ Service not running. Use mocks in unit tests, or start services for integration tests.

**"Black would reformat..."**
→ Run `black .` to auto-fix.

**"requirements.txt not found"**
→ Create the file with dependencies.

**"Test timed out"**
→ Service taking too long. Check if mock is hanging.

---

## Summary - Your Next Steps

### Right Now:

1. **Go to GitHub Actions:**
   ```
   https://github.com/DjYoshmaista/OmRAG/actions
   ```

2. **Click on the most recent run** (should be from your push a few minutes ago)

3. **Wait for it to finish** (yellow dots → green ✅ or red ❌)

4. **Check results:**
   - All green? → Celebrate! 🎉
   - Some red? → Read error messages, apply fixes above

### Expected Timeline:

```
Now:              Tests running... 🟡
+10 minutes:      Some jobs done
+20 minutes:      Most jobs done
+35 minutes:      All jobs complete ✅/❌
```

### Most Likely Outcome:

```
✅ 5-6 jobs pass (Zig, Python, security)
❌ 2-3 jobs fail (Docker builds, integration)
⚠️  1-2 jobs warn (code quality)
```

**This is TOTALLY NORMAL and EXPECTED!**

The important thing is:
- ✅ Core tests pass (Zig, Python unit tests)
- ✅ Workflow runs successfully
- ✅ You get feedback on what to fix

You can then iterate:
1. Fix issues locally
2. Run tests locally to verify
3. Push again
4. Repeat until all green

**Expected iterations to all-green: 2-3 pushes** (totally normal!)

---

**For detailed explanations, see:** `documentation/GITHUB_ACTIONS_GUIDE.md`
