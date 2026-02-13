# O-RAG Testing Guide

**Comprehensive Guide to Testing the O-RAG System**

**Last Updated:** November 16, 2025

---

## Table of Contents

1. [Overview](#overview)
2. [Testing Framework](#testing-framework)
3. [Running Tests](#running-tests)
4. [Adding New Tests](#adding-new-tests)
5. [Test Organization](#test-organization)
6. [Continuous Integration](#continuous-integration)
7. [Best Practices](#best-practices)

---

## Overview

O-RAG uses a comprehensive, modular testing framework that supports:

- **Auto-discovery** - Automatically finds and runs all tests
- **Template-based generation** - Easy creation of new test files
- **Multi-language support** - Zig, Python, Protocol Buffers
- **Comprehensive logging** - Terminal + file output
- **Coverage analysis** - HTML and terminal reports
- **Parallel execution** - Faster test runs
- **Customizable execution** - Run specific categories, services, or tests

### Test Statistics

- **Total Test Files:** 100+ files
- **Zig Tests:** 5 files (60+ test cases)
- **Python Unit Tests:** 13 service files + 3 shared utility files
- **Integration Tests:** 10+ files (252+ test cases)
- **Total Test Cases:** 500+ test cases

---

## Testing Framework

### Architecture

```
tests/
├── templates/               # Test templates
│   └── service_test_template.py
├── tools/                   # Test generators
│   └── generate_service_tests.py
├── integration/             # Integration tests
│   ├── test_auth_middleware_integration.py
│   ├── test_system_with_auth.py
│   └── ...
├── run_test_suite.py        # Master test runner
└── pytest.ini              # Pytest configuration

services/
└── */tests/                # Service-specific unit tests
    └── test_*.py

shared/
├── zig_libs/tests/         # Zig library tests
│   └── test_*.zig
├── schemas/tests/          # Protocol Buffer tests
│   └── test_*.py
└── utils/python/tests/     # Shared utility tests
    └── test_*.py
```

### Components

1. **Test Template** (`tests/templates/service_test_template.py`)
   - Standardized structure for service tests
   - Includes fixtures, common tests, helpers
   - Copy and customize for each service

2. **Test Generator** (`tests/tools/generate_service_tests.py`)
   - Automatically creates test files from template
   - Discovers service endpoints
   - Generates test methods for each endpoint

3. **Test Suite Runner** (`tests/run_test_suite.py`)
   - Unified interface for running all tests
   - Auto-discovery of test files
   - Comprehensive logging and reporting
   - Support for coverage, parallel execution, HTML reports

4. **Pytest Configuration** (`tests/pytest.ini`)
   - Test discovery patterns
   - Markers for test categorization
   - Coverage settings
   - Output formatting

---

## Running Tests

### Quick Start

```bash
# Run all tests
python tests/run_test_suite.py

# Run with coverage
python tests/run_test_suite.py --coverage

# Run specific category
python tests/run_test_suite.py --category unit
python tests/run_test_suite.py --category integration

# Run specific service
python tests/run_test_suite.py --service auth_service

# Dry run (show what would be tested)
python tests/run_test_suite.py --dry-run
```

### Detailed Examples

#### 1. Run All Tests with Coverage

```bash
python tests/run_test_suite.py --coverage --html-report
```

**Output:**
- Terminal output with test results
- Log file in `test_logs/test_run_TIMESTAMP.log`
- HTML coverage report in `test_reports/coverage/index.html`
- JSON report in `test_reports/`

#### 2. Run Integration Tests Only

```bash
python tests/run_test_suite.py --category integration
```

**Runs:**
- `tests/integration/test_auth_middleware_integration.py`
- `tests/integration/test_system_with_auth.py`
- All other integration test files

#### 3. Run Tests for Specific Service

```bash
python tests/run_test_suite.py --service embedding_service
```

**Runs:**
- `services/embedding_service/tests/test_embedding_service.py`

#### 4. Run Tests in Parallel

```bash
# Use 4 worker processes
python tests/run_test_suite.py --parallel 4
```

**Note:** Requires `pytest-xdist`:
```bash
pip install pytest-xdist
```

#### 5. Run with Custom Pytest Arguments

```bash
# Run specific test function
python tests/run_test_suite.py -- -k test_health_endpoint

# Run with verbose output and show print statements
python tests/run_test_suite.py -- -v -s

# Run and stop on first failure
python tests/run_test_suite.py -- -x

# Run slow tests only
python tests/run_test_suite.py -- -m slow
```

#### 6. List All Tests

```bash
python tests/run_test_suite.py --list
```

**Output:**
```
📋 Discovered Tests:
================================================================================

ZIG (5 files):
  - shared/zig_libs/tests/test_vector_ops.zig
  - shared/zig_libs/tests/test_matrix_ops.zig
  - shared/zig_libs/tests/test_distance.zig
  - shared/zig_libs/tests/test_similarity.zig
  - shared/zig_libs/tests/test_ring_buffer.zig

PROTOBUF (1 files):
  - shared/schemas/tests/test_episode_proto.py

SERVICE_UNIT (13 files):
  - services/auth_service/tests/test_auth_service.py
  - services/vector_store_service/tests/test_vector_store_service.py
  ...
```

### Running Individual Test Categories

#### Zig Tests

```bash
cd shared/zig_libs
zig build test
```

#### Protocol Buffer Tests

```bash
cd shared/schemas
pytest tests/test_episode_proto.py -v
```

#### Service Unit Tests

```bash
cd services/auth_service
pytest tests/test_auth_service.py -v
```

#### Integration Tests

```bash
cd tests/integration
pytest test_auth_middleware_integration.py -v
```

---

## Adding New Tests

### Method 1: Using the Test Generator (Recommended)

For new services:

```bash
# Generate tests for a specific service
python tests/tools/generate_service_tests.py --service my_new_service

# Generate tests for all services without tests
python tests/tools/generate_service_tests.py --all

# Dry run (see what would be generated)
python tests/tools/generate_service_tests.py --service my_new_service --dry-run
```

**What it creates:**
- `services/my_new_service/tests/test_my_new_service.py`
- `services/my_new_service/tests/__init__.py`
- Auto-generated test methods for all discovered endpoints

**Next steps:**
1. Review generated file
2. Fill in TODO sections with actual test data
3. Add service-specific assertions
4. Run tests: `pytest services/my_new_service/tests/ -v`

### Method 2: Manual Test Creation

#### Step 1: Copy Template

```bash
cp tests/templates/service_test_template.py services/my_service/tests/test_my_service.py
```

#### Step 2: Customize for Your Service

```python
# Update configuration
SERVICE_NAME = "my-service"
SERVICE_PORT = 8014
```

#### Step 3: Add Service-Specific Tests

```python
class TestMyServiceEndpoints:
    """Test my service endpoints."""

    @pytest.mark.asyncio
    async def test_create_resource(self, test_client):
        """Test creating a resource."""
        # Arrange
        test_data = {"name": "Test Resource"}

        # Act
        response = await test_client.post(
            f"http://{SERVICE_HOST}:{SERVICE_PORT}/api/v1/resources",
            json=test_data,
            headers={"Authorization": "Bearer test_token"}
        )

        # Assert
        assert response.status_code == 201
        data = response.json()
        assert "resource_id" in data
        assert data["name"] == "Test Resource"
```

#### Step 4: Run Your Tests

```bash
pytest services/my_service/tests/test_my_service.py -v
```

### Adding Integration Tests

Create file in `tests/integration/`:

```python
# tests/integration/test_my_feature_integration.py

import pytest
import httpx

@pytest.mark.integration
@pytest.mark.asyncio
async def test_end_to_end_workflow():
    """Test complete workflow across services."""
    async with httpx.AsyncClient() as client:
        # Step 1: Authenticate
        auth_response = await client.post(...)

        # Step 2: Use service A
        service_a_response = await client.post(...)

        # Step 3: Use service B
        service_b_response = await client.get(...)

        # Assert workflow completed
        assert service_b_response.status_code == 200
```

### Adding Zig Tests

Create file in `shared/zig_libs/tests/`:

```zig
// tests/test_my_feature.zig

const std = @import("std");
const testing = std.testing;
const my_module = @import("my_module");

test "my feature works correctly" {
    const result = my_module.myFunction();
    try testing.expect(result == expected_value);
}
```

Update `build.zig` to include the new test:

```zig
const test_my_feature = b.addTest(.{
    .root_source_file = .{ .path = "tests/test_my_feature.zig" },
    .target = target,
    .optimize = optimize,
});

test_step.dependOn(&test_my_feature.step);
```

---

## Test Organization

### Test Categories

Tests are organized into categories using pytest markers:

#### Unit Tests

- **`@pytest.mark.unit`** - Tests for individual functions/classes
- Fast execution
- No external dependencies (use mocks)

```python
@pytest.mark.unit
@pytest.mark.asyncio
async def test_password_hashing():
    """Test password hashing function."""
    password_mgr = PasswordManager()
    hash1 = password_mgr.hash_password("password123")
    assert password_mgr.verify_password("password123", hash1)
```

#### Integration Tests

- **`@pytest.mark.integration`** - Tests across multiple services
- Requires services to be running
- Tests real interactions

```python
@pytest.mark.integration
@pytest.mark.asyncio
async def test_auth_flow():
    """Test complete authentication flow."""
    # Register → Login → Access protected resource
    ...
```

#### Slow Tests

- **`@pytest.mark.slow`** - Long-running tests
- Skip with: `pytest -m "not slow"`

```python
@pytest.mark.slow
@pytest.mark.asyncio
async def test_large_batch_processing():
    """Test processing 10,000 items."""
    ...
```

#### Dependency Markers

Mark tests that require specific dependencies:

- **`@pytest.mark.redis`** - Requires Redis
- **`@pytest.mark.milvus`** - Requires Milvus
- **`@pytest.mark.llm`** - Requires LLM API access
- **`@pytest.mark.docker`** - Requires Docker

```python
@pytest.mark.redis
@pytest.mark.asyncio
async def test_redis_caching():
    """Test Redis caching functionality."""
    ...
```

### Test Structure

All tests follow the **AAA (Arrange-Act-Assert)** pattern:

```python
@pytest.mark.asyncio
async def test_example(self, test_client):
    """Test example function."""
    # ARRANGE - Setup test data and preconditions
    test_data = {"key": "value"}
    expected_result = "expected"

    # ACT - Perform the action being tested
    response = await test_client.post("/api/endpoint", json=test_data)

    # ASSERT - Verify the results
    assert response.status_code == 200
    assert response.json()["result"] == expected_result
```

---

## Continuous Integration

### GitHub Actions (Recommended)

Create `.github/workflows/tests.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    services:
      redis:
        image: redis:7-alpine
        ports:
          - 6379:6379

      milvus:
        image: milvusdb/milvus:latest
        ports:
          - 19530:19530

    steps:
      - uses: actions/checkout@v3

      - name: Set up Zig
        uses: goto-bus-stop/setup-zig@v2
        with:
          version: 0.11.0

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-asyncio pytest-cov pytest-html pytest-xdist

      - name: Run tests
        run: |
          python tests/run_test_suite.py --coverage --parallel 4 --html-report

      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          files: ./test_reports/coverage/coverage.xml

      - name: Upload test results
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: test-results
          path: test_reports/
```

### Pre-commit Hooks

Create `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: local
    hooks:
      - id: run-tests
        name: Run O-RAG Tests
        entry: python tests/run_test_suite.py --category unit
        language: system
        pass_filenames: false
        always_run: true
```

---

## Best Practices

### 1. Test Naming

Use descriptive test names following this pattern:

```
test_<action>_<expected_result>

Examples:
- test_create_user_returns_user_id
- test_invalid_token_rejected
- test_health_endpoint_returns_200
```

### 2. Test Independence

Each test should be independent:

```python
# ❌ BAD - Tests depend on each other
async def test_create_user():
    global user_id
    user_id = create_user()

async def test_get_user():
    get_user(user_id)  # Depends on previous test

# ✅ GOOD - Each test is independent
async def test_create_user():
    user_id = create_user()
    assert user_id is not None

async def test_get_user():
    user_id = create_user()  # Create in this test
    user = get_user(user_id)
    assert user.id == user_id
```

### 3. Use Fixtures

Use fixtures for common setup:

```python
@pytest.fixture
async def test_user():
    """Create a test user."""
    user = await create_user("testuser", "test@example.com")
    yield user
    await delete_user(user.id)  # Cleanup

async def test_user_login(test_user):
    response = await login(test_user.username, "password")
    assert response.status_code == 200
```

### 4. Mock External Dependencies

Mock external services to keep tests fast and reliable:

```python
@pytest.fixture
def mock_llm_api():
    with patch('services.meta_planner.openai_client') as mock:
        mock.chat.completions.create.return_value = MockResponse(...)
        yield mock

async def test_plan_generation(mock_llm_api):
    plan = await generate_plan("Build API")
    assert plan is not None
    mock_llm_api.chat.completions.create.assert_called_once()
```

### 5. Test Error Cases

Don't just test the happy path:

```python
async def test_invalid_input_rejected():
    """Test that invalid input is rejected."""
    response = await client.post("/api/endpoint", json={})
    assert response.status_code == 400
    assert "error" in response.json()

async def test_unauthorized_access_denied():
    """Test that unauthorized access is denied."""
    response = await client.get("/api/protected")
    assert response.status_code == 401
```

### 6. Use Parametrized Tests

Test multiple scenarios efficiently:

```python
@pytest.mark.parametrize("password,expected_valid", [
    ("weak", False),
    ("NoDigits!", False),
    ("Valid123!", True),
    ("AnotherGood1@", True),
])
async def test_password_validation(password, expected_valid):
    is_valid = validate_password(password)
    assert is_valid == expected_valid
```

### 7. Write Clear Assertions

```python
# ❌ BAD - Unclear what failed
assert len(results) > 0

# ✅ GOOD - Clear message
assert len(results) > 0, f"Expected results but got none"

# ✅ BETTER - Specific assertion
assert len(results) == 5, f"Expected 5 results, got {len(results)}"
```

### 8. Keep Tests Fast

- Use mocks for external services
- Avoid sleeps/waits when possible
- Run slow tests separately with markers

```python
# Fast test with mocks
@pytest.mark.unit
async def test_embedding_generation_fast(mock_embedding_model):
    embedding = await generate_embedding("text")
    assert len(embedding) == 768

# Slow test with real API (marked)
@pytest.mark.slow
@pytest.mark.llm
async def test_embedding_generation_real():
    embedding = await generate_embedding("text")
    assert len(embedding) == 768
```

---

## Troubleshooting

### Common Issues

#### 1. Import Errors

**Problem:** `ModuleNotFoundError: No module named 'shared'`

**Solution:**
```bash
# Set PYTHONPATH
export PYTHONPATH=$PYTHONPATH:$(pwd)

# Or add to pytest.ini (already configured)
pythonpath = . shared services
```

#### 2. Async Tests Failing

**Problem:** `RuntimeError: Event loop is closed`

**Solution:**
Use `@pytest.mark.asyncio` and ensure `pytest-asyncio` is installed:

```bash
pip install pytest-asyncio
```

#### 3. Service Connection Failures

**Problem:** Tests fail with connection refused

**Solution:**
Ensure services are running or use mocks:

```python
@pytest.fixture
def mock_service():
    with patch('httpx.AsyncClient.post') as mock:
        mock.return_value = MockResponse(status_code=200)
        yield mock
```

#### 4. Slow Test Execution

**Problem:** Tests take too long

**Solution:**
- Run in parallel: `--parallel 4`
- Skip slow tests: `-m "not slow"`
- Use mocks instead of real services

---

## Summary

**Test Coverage:**
- ✅ 60+ Zig library tests
- ✅ 13 service unit test files (auto-generated)
- ✅ 252+ integration tests
- ✅ Protocol Buffer tests
- ✅ Shared utility tests

**Total: 500+ test cases**

**Testing Tools:**
- ✅ Template-based test generation
- ✅ Auto-discovery test runner
- ✅ Coverage reporting
- ✅ Parallel execution
- ✅ HTML reports
- ✅ Comprehensive logging

**Next Steps:**
1. Fill in TODO sections in generated tests
2. Add service-specific test cases
3. Set up CI/CD pipeline
4. Achieve 80%+ code coverage

---

**For more information:**
- See `tests/templates/service_test_template.py` for test structure
- See `tests/run_test_suite.py --help` for runner options
- See `documentation/FUNCTIONAL_COMPONENTS_MAP.md` for all testable components
