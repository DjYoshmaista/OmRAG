# BETA LIST — OmRAG Size-Reduction & Consolidation
**Generated:** 2026-02-13  
**Phase:** Prime (Planning)  
**Assignee:** @prometheus  
**Status:** PENDING — all items submitted for review before Derivation

---

## Purpose

This beta-list contains every actionable change proposed by the Prime Phase audit.  
Each item is assigned to **@prometheus** for tracking through the Derivation Phase.  
Items are grouped by impact bucket per the performance policy:

- **🟢 INCLUDE** — <5% performance impact (auto-approved by policy)
- **🟡 CONSIDER** — 5% to <20% impact (submit for consideration)
- **🔴 SIGNIFICANT** — Impactful but significant savings (include with full effects + implementation details)

---

## 🟢 INCLUDE — Auto-Eligible (<5% Impact)

| Beta-ID | Master-ID | Description | Assigned | Status |
|---------|-----------|-------------|----------|--------|
| B-01 | M-01 | Delete 30 `*.bak`/`*.backup` files across `services/` and `shared/` | @prometheus | ⬜ pending |
| B-02 | M-02 | Delete 4 empty service stubs (`training_service/`, `knowledge_base_service/`, `gpu_router_service/`, `agent_management_service/`) | @prometheus | ⬜ pending |
| B-03 | M-03 | Delete `outdated_docs/` directory (23 files, 240 KB) | @prometheus | ⬜ pending |
| B-04 | M-04 | Delete root stale files: `CONFIG_FIXES_SUMMARY.md`, `ERRORS.md`, `ISSUE_RESOLUTION_SUMMARY.md`, `QUICK_FIX_PROTOBUF.md`, `fix_unit_tests.py`, orphan `package-lock.json` | @prometheus | ⬜ pending |
| B-05 | M-05 | Delete `fix_scripts/` directory (9 scripts, 56 KB) | @prometheus | ⬜ pending |
| B-06 | M-06 | Delete `test_logs/`, `test_reports/`, `docker_validation_logs/` | @prometheus | ⬜ pending |
| B-07 | M-07 | Add `shared/venv/` to `.gitignore` | @prometheus | ⬜ pending |
| B-08 | M-08 | Add `shared/zig_libs/.zig-cache/`, `shared/zig_libs/zig-out/` to `.gitignore` | @prometheus | ⬜ pending |
| B-09 | M-09 | Add `shared/schemas/{cpp,java,go}/` to `.gitignore` | @prometheus | ⬜ pending |
| B-10 | M-10 | Remove `__pycache__/` from tracking; verify `.gitignore` | @prometheus | ⬜ pending |
| B-11 | M-11 | Confirm `frontend/node_modules/` in `.gitignore` | @prometheus | ⬜ pending |
| B-12 | M-12 | Delete `.ruff_cache/`, `.pytest_cache/`, `.benchmarks/` from tracking | @prometheus | ⬜ pending |

---

## 🟡 CONSIDER — Submit for Decision (5–20% Impact)

| Beta-ID | Master-ID | Description | Impact Assessment | Assigned | Status |
|---------|-----------|-------------|-------------------|----------|--------|
| B-13 | M-13 | Archive/delete `documentation/dev/` (42 files, 712 KB) | Loss of historical session reports (all superseded by newer docs) | @prometheus | ⬜ pending |
| B-14 | M-14 | Consolidate 6 root `requirements-*.txt` into clean tiered structure | Changes `pip install` workflow for devs | @prometheus | ⬜ pending |
| B-15 | M-15 | Audit & deduplicate `scripts/` — remove overlapping fix scripts | 5 overlapping docker-fix scripts; may break remembered workflows | @prometheus | ⬜ pending |
| B-16 | M-16 | Remove `GEMINI.md` from root (80 KB AI session notes) | No functional impact unless referenced as AI prompt context | @prometheus | ⬜ pending |
| B-17 | M-17 | Refactor compose duplication: extract `docker-compose.base.yml` shared between `.yml` and `.prod.yml` | Compose invocation changes from `docker compose up` to `docker compose -f base.yml -f dev.yml up` | @prometheus | ⬜ pending |
| B-18 | M-18 | Convert remaining single-stage Dockerfiles to multi-stage | ~5% build time increase, ~20-40% image size decrease | @prometheus | ⬜ pending |

---

## 🔴 SIGNIFICANT — Impactful with Major Savings

### B-19 (M-19): Git History Repack & Large Object Cleanup

| Field | Detail |
|-------|--------|
| **Current State** | `.git/` = 1.5 GB. Pack size = 1.46 GiB across 6 packs. Only 5 total commits visible. |
| **Proposed Action** | (a) `git gc --aggressive`; (b) If large blobs identified: BFG Repo Cleaner to strip binaries/models from history |
| **Est. Savings** | 200 MB – 1 GB depending on packable content |
| **Performance Impact** | None at runtime. Clone time reduced proportionally. |
| **Risk** | Rewriting history = all existing clones invalidated. REQUIRES `git push --force` to remote. |
| **Prerequisite** | Full backup of `.git/`. Coordinate with all collaborators. |
| **Assigned** | @prometheus |
| **Status** | ⬜ pending |

### B-20 (M-20): Multi-Stage Dockerfile Optimization for All 12 Python Services

| Field | Detail |
|-------|--------|
| **Current State** | Only `caching_service`, `memory_manager_service` are multi-stage. Others partially optimized. `vector_store_service` has a broken `COPY` (line 44 comment indicates removed invalid COPY). |
| **Proposed Action** | Standardize all 12 Python service Dockerfiles: builder stage (install deps) → runtime stage (copy venv + code only). Fix `vector_store_service` shared utils copy. |
| **Est. Savings** | 30-50% per image (removes gcc, g++, pip cache, build headers from runtime layer) |
| **Performance Impact** | Build time +5-10% (two stages). Runtime: 0% impact. |
| **Implementation** | Template: builder (`python:3.13-slim` + gcc) → `pip install --no-cache-dir` into `/opt/venv` → runtime (`python:3.13-slim` + copy `/opt/venv` + code). |
| **Assigned** | @prometheus |
| **Status** | ⬜ pending |

### B-21 (M-21): Shared Python Base Image

| Field | Detail |
|-------|--------|
| **Current State** | Each of 12 Python services builds its own `python:3.13-slim` base + common deps (aiohttp, pydantic, structlog, etc.) |
| **Proposed Action** | Create `omrag-python-base:3.13` image with shared deps. Each service extends it with service-specific deps only. |
| **Est. Savings** | Layer dedup = ~60-80% reduction in total registry storage across all 12 images |
| **Performance Impact** | Initial base build: +1 step. Per-service build: faster (smaller pip install). Runtime: 0%. |
| **Risk** | Base image version management. Dep conflicts if services need different versions. |
| **Assigned** | @prometheus |
| **Status** | ⬜ pending |

### B-22 (M-22): Slim venv Strategy for Dev

| Field | Detail |
|-------|--------|
| **Current State** | `venv/` = 8.1 GB. Includes ML libs (PyTorch, sentence-transformers, PIL, etc.) |
| **Proposed Action** | Create `requirements-core.txt` (API-only deps ~500 MB) and `requirements-ml-cpu.txt` (add sentence-transformers CPU-only). Reserve full `requirements-ml.txt` for GPU users. Update `scripts/install.sh` tiered selection. |
| **Est. Savings** | 3-6 GB for core-only devs; 1-2 GB for CPU-only ML devs |
| **Performance Impact** | ML features unavailable in core tier. CPU inference slower than GPU in cpu tier. |
| **Implementation** | Extend existing `BUILD_SLIMMING_TODO.md` Phase B plan. |
| **Assigned** | @prometheus |
| **Status** | ⬜ pending |

### B-23 (M-23): Dependency Audit — Prune Unused Packages

| Field | Detail |
|-------|--------|
| **Current State** | 6 root requirements files (298 total lines) + 12×2 service requirements. Heavy deps like `celery`, `apscheduler`, `databases`, `faker`, `sphinx` may not be used by all services. |
| **Proposed Action** | Run `pipreqs` or import analysis per service to identify unused deps. Remove from respective requirements. |
| **Est. Savings** | Variable per service. Potential 10-30% reduction in per-service venv size. |
| **Performance Impact** | Risk of runtime ImportError if analysis misses dynamic imports. |
| **Mitigation** | Run full test suite after pruning. Cross-reference with `ast_grep_search` for all import statements. |
| **Assigned** | @prometheus |
| **Status** | ⬜ pending |

### B-24 (M-24): Frontend Tree Analysis

| Field | Detail |
|-------|--------|
| **Current State** | `frontend/` = 239 MB (99.7% is `node_modules/`). `frontend/apps/` is empty (0 bytes). `frontend/packages/` = 704 KB (has types, ui, utils, api-client). |
| **Proposed Action** | (a) Confirm if frontend is actively developed or placeholder. (b) If placeholder: remove `node_modules/`, add to `.gitignore`. (c) If active: ensure `node_modules/` is not tracked, verify pnpm lockfile health. |
| **Est. Savings** | 239 MB local disk (node_modules should never be in git) |
| **Performance Impact** | None if node_modules is already gitignored (verify). Frontend build unaffected. |
| **Assigned** | @prometheus |
| **Status** | ⬜ pending |

---

## Summary Statistics

| Bucket | Count | Combined Est. Savings |
|--------|-------|-----------------------|
| 🟢 INCLUDE | 12 | ~280+ MB (gitignore) + cleanup |
| 🟡 CONSIDER | 6 | ~1 MB direct + workflow improvement |
| 🔴 SIGNIFICANT | 6 | 1-7+ GB depending on selections |
| **Total** | **24** | **Up to ~8 GB total possible** |

