# Project Shortcomings (Updated: 2025-11-25)

## Documentation vs Reality Mismatch
- `TODO.md` states `training_service` is "0% Complete", but code and tests exist.
- `TODO.md` states `llm_config_service` is "Complete" but lacks integration tests in the main suite.
- `README.md` and `CLAUDE.md` require synchronization with the actual state of Phase 8.5.

## Testing Infrastructure - **MAJOR IMPROVEMENTS**
### ✅ RESOLVED:
- **Test Failures**: All 4 critical test failures fixed (benchmark fixtures, training service API contracts, pytest markers)
- **Minimal Test Coverage**: 3 services upgraded from ~17 lines to 650-950 lines each:
  - Caching Service: 715 lines (comprehensive L1/L2, TTL, eviction, compression)
  - Memory Manager: 698 lines (full RL agent, Gymnasium environment, all actions)
  - Meta Planner: 950 lines (memory retrieval, LLM integration, plan grounding)
- **Benchmark Infrastructure**: Created `tests/benchmarks/conftest.py` with proper fixtures

### ⚠️ REMAINING ISSUES:
- **Missing Dependencies**: Critical Python packages (`redis`, `bcrypt`, `celery`) still need verification
- **Integration Test Gaps**: Phase 8.5 services tests exist but not fully integrated into E2E workflows
- **Benchmarks**: Infrastructure created but actual benchmarks not yet implemented (planned)

## Deployment
- **Kubernetes**: Phase 9 (Kubernetes) is pending. No manifests exist.
- **CI/CD**: While `TODO.md` mentions GitHub Actions, the local environment parity (running `act` or similar) is not documented.

## Codebase
- **Mocks vs Real**: Phase 8.5 uses mock clients. Transition to real clients is scheduled for Week 8 but needs careful tracking to ensure tests are updated from mocks to real integration tests.
