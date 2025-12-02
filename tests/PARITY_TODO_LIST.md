## 1. Documentation Synchronization
- [x] Update `TODO.md` to reflect `training_service` implementation status (Moved from "Planned" to "In Progress/Complete").
- [x] Update `CLAUDE.md` and `AGENT.md` with references to new test documentation.

## 2. Test Infrastructure Repair - **SIGNIFICANTLY IMPROVED**
- [x] Install missing dependencies: `pip install redis bcrypt celery pytest-timeout`.
- [x] Ensure `__init__.py` exists in all test directories (Phase 8.5 services included).
- [x] Verify `docker-compose.test.yml` configuration for new services.
- [x] **NEW**: Fix pytest.ini markers (added `benchmark` marker)
- [x] **NEW**: Create `tests/benchmarks/conftest.py` with proper fixtures
- [x] **NEW**: Fix training service API contract issues (dataset model validation)

## 3. Integration Test Expansion - **COMPLETED & ENHANCED**
- [x] **LLM Config Service**:
    - [x] Create `tests/integration/test_llm_config.py`.
    - [x] Implement E2E test: Update config -> Meta-Planner sees change (Verified via mock notification).
- [x] **Training Service**:
    - [x] Create `tests/integration/test_training_service.py`.
    - [x] Implement E2E test: Create Job -> Status Update -> Completion.
    - [x] **FIXED**: Dataset payload validation (added `format` and `path` fields)
    - [x] **FIXED**: Job creation workflow (datasets created before jobs)

## 3.5 Unit Test Expansion - **NEW SECTION (2025-11-25)**
- [x] **Caching Service**: Expanded from 18 → 715 lines
    - [x] LRUCache tests (basic ops, TTL, eviction, stats)
    - [x] MultiLayerCache tests (L1/L2, promotion, batch ops)
    - [x] Compression tests (small/large values, complex types)
    - [x] Hot key detection and cache warming tests
    - [x] Error handling and concurrent access tests
- [x] **Memory Manager Service**: Expanded from 17 → 698 lines
    - [x] Gymnasium environment tests (all 6 actions, reward function)
    - [x] RL agent tests (PPO model, prediction, training)
    - [x] State update and action interpretation tests
    - [x] Model save/load and metrics tests
    - [x] Integration tests (agent + environment)
    - [x] Edge cases and performance tests
- [x] **Meta Planner Service**: Expanded from 17 → 950 lines
    - [x] Data class tests (SubTask, Plan)
    - [x] MemoryRetriever tests (episodes, principles, ranking)
    - [x] PlanGenerator tests (prompts, LLM integration, JSON parsing)
    - [x] PlanGrounder tests (validation, grounding logic)
    - [x] MetaPlanner integration tests (full workflow)
    - [x] Complex plan scenarios and edge cases

## 4. Benchmark Suite Creation - **INFRASTRUCTURE READY**
- [x] Initialize `tests/benchmarks/` directory.
- [x] Install `pytest-benchmark` and `locust`.
- [x] Create initial baseline benchmark for `api_gateway`.
- [x] **NEW**: Create `tests/benchmarks/conftest.py` with fixtures
- [x] **COMPLETE**: Implement micro-benchmarks (6 files created):
    - Vector Ops (Numpy vs Python)
    - Serialization (JSON vs MsgPack vs Pickle)
    - Token Bucket (Rate Limiting)
    - Cache Ops (LRU)
    - Embedding Generation (Mocked latency)
    - Ranking Algorithms (Sort)
- [ ] **PENDING**: Implement Locust load tests (2 files planned)
- [ ] **PENDING**: Setup benchmark CI integration

## 5. CI/CD Updates
- [x] Update `tests/run_test_suite.py` to explicitly support Phase 8.5 service groups.
- [ ] Add benchmark step to CI pipeline (optional, non-blocking).