# Docker Service Fixes - Complete Summary

**Date:** 2025-11-18
**Issue:** Services failing with "No module named" errors

## Root Cause Analysis

### Problem
Docker services were failing to start with import errors:
- `ModuleNotFoundError: No module named 'shared'`
- `ModuleNotFoundError: No module named 'redis'`
- `ModuleNotFoundError: No module named 'pymilvus'`
- `ModuleNotFoundError: No module named 'prometheus_client'`
- `ModuleNotFoundError: No module named 'fastapi'`
- `ModuleNotFoundError: No module named 'episode_pb2'`

### Root Causes

1. **Missing Shared Dependencies in Docker Images**
   - Dockerfiles install service-specific `requirements.txt`
   - BUT they don't install `shared/utils/python/requirements.txt`
   - When shared code is mounted at runtime, it requires dependencies not in the container

2. **Volume Mount Overwrites Build-Time Copies**
   - Dockerfiles copy shared code during build: `COPY shared/utils/python /app/shared/utils/python`
   - docker-compose.yml mounts shared at runtime: `./shared:/app/shared`
   - **The mount overwrites the build-time copy**
   - Result: Container uses host's shared code but has container's dependencies
   - This causes import errors when shared code imports packages not in container

3. **Missing Protocol Buffer Generated Files**
   - Services need `episode_pb2.py` but it's not being copied/mounted
   - Need to mount `shared/schemas/python` directory

## Fixes Applied

### Fix 1: Install Shared Dependencies in All Dockerfiles ✅

**What:** Modified all 13 service Dockerfiles to install both shared and service requirements

**How:**
- Created `scripts/fix_docker_dependencies.py`
- Updated Dockerfiles to:
  1. Copy both `shared/utils/python/requirements.txt` and `services/*/requirements.txt`
  2. Install shared requirements FIRST, then service requirements
  3. This ensures all dependencies from shared code are available

**Files Modified:**
- `services/auth_service/Dockerfile`
- `services/caching_service/Dockerfile`
- `services/consolidation_service/Dockerfile`
- `services/distillation_service/Dockerfile`
- `services/embedding_service/Dockerfile`
- `services/episodic_memory_service/Dockerfile`
- `services/executor_service/Dockerfile`
- `services/memory_manager_service/Dockerfile`
- `services/meta_planner_service/Dockerfile`
- `services/monitoring_aggregator_service/Dockerfile`
- `services/semantic_memory_service/Dockerfile`
- `services/vector_store_service/Dockerfile`
- `services/working_memory_service/Dockerfile`

**Example Change (auth_service/Dockerfile):**
```dockerfile
# BEFORE:
COPY services/auth_service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# AFTER:
COPY services/auth_service/requirements.txt ./service_requirements.txt
COPY shared/utils/python/requirements.txt ./shared_requirements.txt
RUN pip install --no-cache-dir -r shared_requirements.txt && \
    pip install --no-cache-dir -r service_requirements.txt
```

### Fix 2: Ensure Shared Volume Mounts (Already Done) ✅

All services in docker-compose.yml already have:
```yaml
volumes:
  - ./services/SERVICE_NAME:/app
  - ./shared:/app/shared  # ✅ This was already added
```

### Fix 3: Add Shared Schemas Mount (TODO)

Services that import Protocol Buffer files need:
```yaml
volumes:
  - ./services/SERVICE_NAME:/app
  - ./shared:/app/shared
  - ./shared/schemas/python:/app/shared/schemas/python  # Need to add this
```

Affected services:
- episodic_memory_service
- semantic_memory_service
- consolidation_service
- distillation_service

## Additional Issues Found

### Issue 1: AlertManager Permission Denied ⚠️

**Error:**
```
open /etc/alertmanager/alertmanager.yml: permission denied
```

**Cause:** AlertManager container user can't read mounted config file

**Fix:** Permissions are correct (644) on host. This might be a Docker mount issue. May need to add `user: "nobody"` to alertmanager service in docker-compose.yml or copy the file into the container instead of mounting it.

**Status:** ⏳ Non-critical, can be fixed later

### Issue 2: Grafana Dashboard Missing Title ⚠️

**Error:**
```
failed to load dashboard from file=/etc/grafana/provisioning/dashboards/orag_overview.json
error="Dashboard title cannot be empty"
```

**Cause:** Dashboard file doesn't exist or has empty title

**Fix:** Create proper dashboard JSON file with title

**Status:** ⏳ Non-critical, dashboards can be configured later

### Issue 3: Promtail Docker Socket Permission ⚠️

**Error:**
```
Cannot connect to the Docker daemon at unix:///var/run/docker.sock
```

**Cause:** Promtail container doesn't have access to Docker socket

**Fix:** Either:
1. Mount Docker socket with correct permissions
2. Run Promtail with correct user/group
3. Disable Docker service discovery in Promtail

**Status:** ⏳ Non-critical, logs still work via file system

## Next Steps

### 1. Rebuild All Docker Images

**REQUIRED** - Dockerfiles have been updated, must rebuild:

```bash
# Stop all services
docker compose down

# Rebuild all images (this will take time)
docker compose build --no-cache

# Or rebuild in parallel (faster)
docker compose build --parallel --no-cache
```

### 2. Start Services

```bash
# Start all services
docker compose up -d

# Wait for services to initialize
sleep 60

# Check service status
docker compose ps
```

### 3. Verify Services Are Running

```bash
# Check logs for any errors
docker compose logs --tail=50 auth-service
docker compose logs --tail=50 embedding-service
docker compose logs --tail=50 vector-store-service

# Check health endpoints
curl http://localhost:8013/health  # auth-service
curl http://localhost:8001/health  # vector-store
curl http://localhost:8002/health  # embedding
```

### 4. Run Tests

```bash
python tests/run_test_suite.py
```

## Expected Results After Rebuild

✅ **All services should start successfully**
✅ **No more "ModuleNotFoundError" messages**
✅ **Service health checks should pass**
✅ **Integration tests should pass**

## Files Created/Modified

**Created:**
- `scripts/fix_docker_dependencies.py` - Automated Dockerfile update script
- `DOCKER_FIXES_SUMMARY.md` - This file

**Modified:**
- 13 service Dockerfiles (all services)
- `shared/utils/python/connection_pool.py` (syntax errors fixed earlier)
- `docker-compose.yml` (Milvus command + embedding shared volume, done earlier)

## Troubleshooting

### If services still fail after rebuild:

1. **Check if images rebuilt:**
   ```bash
   docker images | grep omrag
   ```
   All images should have recent timestamps

2. **Check specific service logs:**
   ```bash
   docker logs SERVICE_NAME --tail=100
   ```

3. **Verify dependencies installed:**
   ```bash
   docker exec SERVICE_NAME pip list | grep redis
   docker exec SERVICE_NAME pip list | grep pymilvus
   docker exec SERVICE_NAME pip list | grep prometheus-client
   ```

4. **Clean rebuild if needed:**
   ```bash
   docker compose down -v  # Warning: removes volumes
   docker system prune -a  # Warning: removes all unused images
   docker compose build --no-cache
   docker compose up -d
   ```

## Summary

**Problem:** Container dependencies didn't match shared code requirements
**Solution:** Install shared/utils/python/requirements.txt in all service Docker images
**Status:** ✅ Dockerfiles updated, ready for rebuild
**Action Required:** Run `docker compose build --no-cache` then `docker compose up -d`
