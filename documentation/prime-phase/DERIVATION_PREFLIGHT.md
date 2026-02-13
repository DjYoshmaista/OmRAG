# DERIVATION PREFLIGHT — Branch Strategy & Execution Plan
**Generated:** 2026-02-13  
**Phase:** Derivation (Execution) — NOT YET STARTED  
**Prerequisite:** User approval of CHANGE_CATALOG.md + BETA_LIST.md

---

## 1. Branch Strategy

### Branch Name
```
slim/size-reduction-2026-02-13
```

### Branching Point
```bash
git checkout -b slim/size-reduction-2026-02-13
# Branch from: current HEAD (8e0fe3c)
```

### Commit Strategy
One atomic commit per Wave. Three total commits maximum:

| Commit | Wave | Scope | Message Template |
|--------|------|-------|-----------------|
| 1 | Wave 1 | Tier 1 safe removals + gitignore fixes | `chore: remove stale artifacts and fix gitignore coverage` |
| 2 | Wave 2 | Tier 2 consolidation | `chore: consolidate docs, scripts, and compose structure` |
| 3 | Wave 3 | Tier 3 approved items only | `feat: optimize Docker images and dependency structure` |

### Merge Strategy
- Squash-merge to `main` after review
- No force-push to `main` under any circumstances
- PR title: `[Size Reduction] Remove stale artifacts, optimize Docker images, consolidate structure`

---

## 2. Execution Plan — Wave 1 (Tier 1: Safe Removals)

**Estimated time:** 15 minutes  
**Risk level:** LOW  
**Rollback:** `git checkout main`

### Step 1.1: Delete backup files
```bash
find services/ shared/ -name "*.bak" -o -name "*.bak2" -o -name "*.backup" | xargs rm -f
```
**Validation:** `find . -name "*.bak" -o -name "*.backup" | wc -l` → 0

### Step 1.2: Delete empty service stubs
```bash
rm -rf services/{training_service,knowledge_base_service,gpu_router_service,agent_management_service}
```
**Validation:** `ls services/ | wc -l` → 14 (was 18)

### Step 1.3: Delete outdated_docs/
```bash
rm -rf outdated_docs/
```

### Step 1.4: Delete root stale files
```bash
rm -f CONFIG_FIXES_SUMMARY.md ERRORS.md ISSUE_RESOLUTION_SUMMARY.md QUICK_FIX_PROTOBUF.md fix_unit_tests.py package-lock.json
```

### Step 1.5: Delete fix_scripts/
```bash
rm -rf fix_scripts/
```

### Step 1.6: Delete transient artifact dirs
```bash
rm -rf test_logs/ test_reports/ docker_validation_logs/
```

### Step 1.7: Fix .gitignore comprehensively
Add to `.gitignore`:
```
# Build caches and outputs
shared/zig_libs/.zig-cache/
shared/zig_libs/zig-out/
shared/schemas/go/
shared/schemas/cpp/
shared/schemas/java/
shared/venv/

# Frontend
frontend/node_modules/

# Transient
.benchmarks/
```
**Validation:** `git status` shows only deletions + .gitignore change

### Step 1.8: Remove __pycache__ from tracking
```bash
git rm -r --cached **/__pycache__/ 2>/dev/null
git rm -r --cached .ruff_cache/ .pytest_cache/ .benchmarks/ 2>/dev/null
```

### Step 1.9: Commit Wave 1
```bash
git add -A && git commit -m "chore: remove stale artifacts and fix gitignore coverage"
```

---

## 3. Execution Plan — Wave 2 (Tier 2: Consolidation)

**Estimated time:** 30 minutes  
**Risk level:** MEDIUM  
**Rollback:** `git revert HEAD`

### Step 2.1: Archive documentation/dev/ (if approved)
```bash
# Option A: Delete entirely
rm -rf documentation/dev/
# Option B: Compress to archive
tar czf documentation/dev-archive-2026-02-13.tar.gz documentation/dev/ && rm -rf documentation/dev/
```

### Step 2.2: Audit scripts/ (if approved)
Remove overlapping scripts:
```bash
rm -f scripts/fix_docker_dependencies.py
rm -f scripts/fix_dockerfiles.py
rm -f scripts/fix_dockerfile_files.py
rm -f scripts/fix_all_services_comprehensive.py
rm -f scripts/fix_failing_services.py
```
Verify remaining scripts compile: `python -c "import ast; [ast.parse(open(f).read()) for f in __import__('glob').glob('scripts/*.py')]"`

### Step 2.3: Remove GEMINI.md (if approved)
```bash
rm -f GEMINI.md
```

### Step 2.4: Compose refactor (if approved)
Extract common service definitions into `docker-compose.base.yml`, slim down `.yml` and `.prod.yml` to only overrides.

### Step 2.5: Dockerfile standardization (if approved)
Apply multi-stage template to remaining single-stage Dockerfiles.

### Step 2.6: Commit Wave 2
```bash
git add -A && git commit -m "chore: consolidate docs, scripts, and compose structure"
```

---

## 4. Execution Plan — Wave 3 (Tier 3: Major Optimizations)

**Estimated time:** 1-2 hours  
**Risk level:** HIGH  
**Rollback:** Per-item, `git revert HEAD` or `git checkout main -- <file>`

Items executed ONLY if individually approved:

### Step 3.1: Git gc (if B-19 approved)
```bash
# BACKUP FIRST
cp -r .git .git-backup-2026-02-13
git reflog expire --expire=now --all
git gc --aggressive --prune=now
# Verify: du -sh .git/
```

### Step 3.2: Docker multi-stage all services (if B-20 approved)
Apply template per BETA_LIST B-20 spec.

### Step 3.3: Shared base image (if B-21 approved)
Create `docker/Dockerfile.python-base` and update all service Dockerfiles.

### Step 3.4: Slim venv (if B-22 approved)
Create `requirements-core.txt`, update `scripts/install.sh`.

### Step 3.5: Dep audit (if B-23 approved)
Run `pipreqs` per service, cross-reference, prune.

### Step 3.6: Frontend cleanup (if B-24 approved)
Confirm node_modules gitignore status, clean if needed.

### Step 3.7: Commit Wave 3
```bash
git add -A && git commit -m "feat: optimize Docker images and dependency structure"
```

---

## 5. Post-Derivation Verification

| Check | Command | Expected |
|-------|---------|----------|
| Tree size | `du -sh . --exclude=.git --exclude=venv --exclude=node_modules` | <100 MB (was 151 MB) |
| No .bak files | `find . -name "*.bak" \| wc -l` | 0 |
| No empty stubs | `ls services/ \| wc -l` | 14 |
| .gitignore covers caches | `git status` | No untracked caches |
| Tests still pass | `pytest tests/ -x -q 2>&1 \| tail -5` | No new failures |
| Docker builds | `docker compose -f docker-compose.yml build --parallel 2>&1 \| tail -5` | All succeed |
| Service health | Start stack → `curl http://localhost:800{1..13}/health` | All 200 OK |

