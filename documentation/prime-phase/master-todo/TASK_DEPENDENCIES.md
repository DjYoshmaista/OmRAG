# TASK DEPENDENCY MAP

**Date:** 2026-02-13
**Legend:** `A → B` means "A must complete before B can start"

---

## Critical Path (longest chain)

```
B-1.1 (diagnose git blobs) → M-10.1 (analyze pack) → M-10.2 (filter-repo) → M-10.3 (gc --aggressive)
                                                         ↑
                                              B-5.1 (rollback doc)
                                              B-5.2 (tag pre-slimming-backup)
                                              B-5.3 (collaborator notification)
```

## Dependency Graph

### Layer 0: No Dependencies (can start immediately, in parallel)
```
M-2.1  Delete *.bak files
M-2.2  Delete *.backup files
M-2.3  Delete build.zig.bak
M-3.1  Remove agent_management_service/    (after B-1.4 confirms no imports)
M-3.2  Remove gpu_router_service/
M-3.3  Remove knowledge_base_service/
M-3.4  Remove training_service/
M-3.5  Remove services/.benchmarks/
M-4.1  Archive GEMINI.md
M-4.2  Archive CONFIG_FIXES_SUMMARY.md
M-4.3  Archive ERRORS.md
M-4.4  Archive ISSUE_RESOLUTION_SUMMARY.md
M-4.5  Archive QUICK_FIX_PROTOBUF.md
M-4.6  Remove fix_unit_tests.py
M-4.7  Evaluate outdated_docs/
M-5.1  Remove fix_scripts/
M-8.4  Remove stale package-lock.json
B-1.1  Git blob diagnosis
B-1.2  Docker disk audit
B-1.3  Tracked file manifest
B-1.4  Placeholder import safety check
B-5.2  Tag pre-slimming-backup
```

### Layer 1: Depends on Layer 0 diagnostics
```
B-1.4 → M-3.1, M-3.2, M-3.3, M-3.4   (safety gate)
B-1.1 → M-10.1                          (need blob data)
```

### Layer 2: .gitignore changes (BEFORE removing tracked files)
```
M-9.1  (add zig-cache, zig-out, test_io, schemas/go|cpp|java to .gitignore)
M-9.2  (add *.bak, *.backup patterns to .gitignore)
  ↓
M-1.1 through M-1.6  (git rm --cached for each)
M-1.7 is M-9.1 (same task)
```

### Layer 3: Docker changes
```
M-9.3 → M-6.1 → M-6.2      (.dockerignore first, then compose restructure)
M-6.3 independent             (profiles can be added in parallel)
M-6.4 independent
M-6.5 independent
M-7.1 → M-7.3               (audit first, then apply --no-cache-dir)
M-7.4 independent             (shared base image is separate decision)
```

### Layer 4: Requirements
```
M-8.1, M-8.2, M-8.5 independent (can be parallel)
M-8.3 independent
```

### Layer 5: Monitoring separation
```
M-12.1 → M-12.2             (create monitoring.yml, then remove from main)
B-3.2 depends on M-6.1       (docs update after compose change)
B-3.3 depends on M-6.x + M-12.x
```

### Layer 6: Git history (LAST — destructive)
```
M-10.1 → M-10.2 → M-10.3
B-5.1 + B-5.2 + B-5.3 → M-10.2  (safety prereqs)
```

### Layer 7: Post-Derivation
```
All M-tasks → B-2.1, B-2.2, B-2.3  (verification scripts)
All M-tasks → B-3.1, B-3.4          (documentation updates)
B-2.1 → B-4.2                       (CI step needs the script)
B-2.3 → B-4.3
M-1.4–M-1.6 → B-4.1
```

---

## Execution Waves (Recommended Order)

| Wave | Tasks | Description |
|------|-------|-------------|
| **Wave 0** | B-1.1–B-1.4, B-5.2 | Diagnostics + safety tag |
| **Wave 1** | M-9.1, M-9.2, M-9.3 | .gitignore + .dockerignore hardening |
| **Wave 2** | M-1.1–M-1.6, M-2.1–M-2.3 | Remove tracked artifacts + dead files |
| **Wave 3** | M-3.1–M-3.5, M-4.1–M-4.7, M-5.1–M-5.3, M-8.4 | Placeholder dirs, docs, scripts, stale files |
| **Wave 4** | M-6.1–M-6.5, M-12.1–M-12.2 | Docker compose restructure |
| **Wave 5** | M-7.1–M-7.4, M-8.1–M-8.3, M-8.5 | Docker images + requirements |
| **Wave 6** | B-2.1–B-2.3, B-3.1–B-3.5 | Verification scripts + docs |
| **Wave 7** | M-10.1–M-10.3, B-5.1, B-5.3 | Git history cleanup (REQUIRES USER APPROVAL) |
| **Wave 8** | B-4.1–B-4.3, B-5.4 | CI/CD + final validation |
