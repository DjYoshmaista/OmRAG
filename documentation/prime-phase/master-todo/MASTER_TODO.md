# MASTER TODO — OmRAG Size-Reduction & Consolidation
**Generated:** 2026-02-13  
**Phase:** Prime (Planning)  
**Status:** AWAITING APPROVAL — no code changes until approval gate clears

---

## Inventory Snapshot

| Sector | Current Size | Notes |
|--------|-------------|-------|
| Working tree (excl .git, venv, node_modules) | ~151 MB | Tracked + untracked artifacts |
| `.git/` | 1.5 GB | Pack files dominate |
| `venv/` | 8.1 GB | Local only, not tracked |
| `frontend/node_modules/` | 239 MB | Should be .gitignored |
| `shared/zig_libs/.zig-cache/` | 105 MB | Build cache |
| `shared/zig_libs/zig-out/` | 7.2 MB | Build output |
| `shared/schemas/{cpp,java,go}/` | 27.1 MB | Generated protobuf (non-Python) |
| `shared/venv/` | 12 MB | Secondary venv (untracked?) |
| `outdated_docs/` | 240 KB | 23 stale files |
| `*.bak` / `*.backup` files | ~30 files | Spread across services |
| Empty service stubs | 4 dirs | 0 bytes each (contain only empty `shared/`) |
| `fix_scripts/` | 56 KB | 9 one-off fix scripts |
| `test_logs/` + `test_reports/` + `docker_validation_logs/` | ~900 KB | Transient artifacts |
| Root-level stale docs | ~160 KB | CONFIG_FIXES_SUMMARY.md, ERRORS.md, etc. |
| `__pycache__/` dirs (non-venv) | ~12 dirs, ~20 KB | Should be gitignored |
| `package-lock.json` (root) | 4 KB | Orphan (no root package.json) |

---

## Task Registry

### TIER 1 — Safe Removals (<5% perf impact, size-only wins)

| ID | Task | Est. Savings | Deps |
|----|------|-------------|------|
| M-01 | Delete all `*.bak`, `*.bak2`, `*.backup` files (30 files across services + shared) | ~200 KB on disk, cleaner tree | None |
| M-02 | Delete 4 empty service stubs: `training_service/`, `knowledge_base_service/`, `gpu_router_service/`, `agent_management_service/` | 0 bytes (clutter) | None |
| M-03 | Delete `outdated_docs/` directory (23 stale session/fix reports already superseded by `documentation/`) | 240 KB | None |
| M-04 | Delete root-level stale files: `CONFIG_FIXES_SUMMARY.md`, `ERRORS.md`, `ISSUE_RESOLUTION_SUMMARY.md`, `QUICK_FIX_PROTOBUF.md`, `fix_unit_tests.py`, orphan `package-lock.json` | ~40 KB | None |
| M-05 | Delete `fix_scripts/` directory (9 one-off fix scripts from Nov 2025, no longer needed) | 56 KB | None |
| M-06 | Delete `test_logs/`, `test_reports/`, `docker_validation_logs/` (transient CI artifacts) | ~900 KB | None |
| M-07 | Add `shared/venv/` to `.gitignore` (secondary venv, 12 MB) | 12 MB (if tracked) | None |
| M-08 | Ensure `shared/zig_libs/.zig-cache/`, `shared/zig_libs/zig-out/` are in `.gitignore` | 112 MB (if any tracked) | None |
| M-09 | Ensure `shared/schemas/{cpp,java,go}/` generated outputs are in `.gitignore` | 27 MB (if any tracked) | None |
| M-10 | Clean `__pycache__/` dirs in tracked tree (non-venv); confirm `.gitignore` coverage | ~20 KB | None |
| M-11 | Ensure `frontend/node_modules/` is in `.gitignore` | 239 MB (if any tracked) | None |
| M-12 | Delete `.ruff_cache/`, `.pytest_cache/`, `.benchmarks/` from tracked tree | ~130 KB | None |

### TIER 2 — Consolidation & Cleanup (5-20% workflow impact, moderate savings)

| ID | Task | Est. Savings | Deps | Impact |
|----|------|-------------|------|--------|
| M-13 | Consolidate `documentation/dev/` (712 KB, 42 files of session/fix reports) → archive or delete | 712 KB | None | Dev doc loss (superseded) |
| M-14 | Consolidate 6 root requirements files into tiered structure; remove duplicates between root `requirements-*.txt` and service-level `requirements.txt` | Cleaner dep tree | M-01 | Install workflow change |
| M-15 | Audit & deduplicate `scripts/` — many scripts overlap (e.g., `fix_docker_dependencies.py` + `fix_dockerfiles.py` + `fix_dockerfile_files.py` + `fix_all_services_comprehensive.py` + `fix_failing_services.py`) | ~50 KB, reduced confusion | M-05 | Script references |
| M-16 | Remove `GEMINI.md` (80 KB) from root if purely AI-session notes | 80 KB | None | None if not referenced |
| M-17 | Deduplicate compose files: `docker-compose.yml` and `docker-compose.prod.yml` are 90%+ identical — extract shared base or use `extends` | Maintenance win | None | Compose workflow |
| M-18 | Standardize remaining Dockerfiles to multi-stage pattern (some still single-stage) | Image size wins | None | Build time (~5%) |

### TIER 3 — Significant Savings with Functional Impact (need implementation details)

| ID | Task | Est. Savings | Deps | Impact |
|----|------|-------------|------|--------|
| M-19 | Git history repack / aggressive gc / BFG filter for large objects in `.git/` (1.5 GB pack) | Up to ~1 GB | BACKUP FIRST | Clone size, history |
| M-20 | Python multi-stage Dockerfile optimization for ALL 12 Python services (not just caching + memory_manager) | ~30-50% per image | M-18 | Build time |
| M-21 | Shared base image for Python services (common deps in one base layer) | Layer dedup across 12 images | M-20 | Registry strategy |
| M-22 | `venv/` recreation via `requirements-slim.txt` (CPU-only, no ML heavy deps) for dev | Up to 5+ GB | M-14 | ML functionality |
| M-23 | Prune unused Python deps from service requirements (audit actual imports vs listed deps) | Variable | M-14 | Risk of missing dep |
| M-24 | Frontend tree analysis — `frontend/apps/` is empty, `frontend/packages/` is 704 KB; evaluate if 239 MB `node_modules` justified | 239 MB locally | None | Frontend build |

---

## Dependency Graph

```
M-01 ──→ M-14 ──→ M-22
                  ──→ M-23
M-05 ──→ M-15

M-18 ──→ M-20 ──→ M-21

All Tier 1 (M-01 through M-12): Independent, parallelizable
Tier 2: M-13 through M-18 mostly independent
Tier 3: M-19 standalone; M-20→M-21 chain; M-22→M-23 chain
```

---

## Execution Order (Recommended)

1. **Wave 1** (Tier 1, all parallel): M-01 → M-12
2. **Wave 2** (Tier 2, post Wave 1): M-13 → M-18
3. **Wave 3** (Tier 3, requires approval per item): M-19 → M-24

