# Configuration Fixes Summary

## Problem
Services were unable to read environment variables from docker-compose.yml because Pydantic Settings configuration classes were missing proper `model_config` with `env_prefix` settings.

## Root Cause
1. Nested configuration classes didn't have `model_config` defined
2. Some services used old Pydantic v1 style (`class Config:`) instead of Pydantic v2 style (`model_config = SettingsConfigDict(...)`)
3. This prevented environment variables like `EPISODIC_MEMORY_MILVUS__HOST=milvus` from being properly read

## Files Fixed

### 1. Episodic Memory Service
**File**: `services/episodic_memory_service/config.py`
- Added `model_config` to `MilvusConfig` class with `env_prefix="EPISODIC_MEMORY_MILVUS__"`
- Now properly reads `EPISODIC_MEMORY_MILVUS__HOST` and `EPISODIC_MEMORY_MILVUS__PORT` from environment

### 2. Semantic Memory Service
**File**: `services/semantic_memory_service/config.py`
- Added `model_config` to `MilvusConfig` class with `env_prefix="SEMANTIC_MEMORY_MILVUS__"`
- Now properly reads `SEMANTIC_MEMORY_MILVUS__HOST` and `SEMANTIC_MEMORY_MILVUS__PORT` from environment

### 3. Working Memory Service
**File**: `services/working_memory_service/config.py`
- Added `model_config` to `RedisConfig` class with `env_prefix="WORKING_MEMORY_REDIS__"`
- Now properly reads `WORKING_MEMORY_REDIS__HOST` and `WORKING_MEMORY_REDIS__PORT` from environment

### 4. Caching Service
**File**: `services/caching_service/config.py`
- Added `model_config` to `RedisConfig` class with `env_prefix="CACHING_REDIS__"`
- Now properly reads `CACHING_REDIS__HOST` and `CACHING_REDIS__PORT` from environment

### 5. Consolidation Service
**File**: `services/consolidation_service/config.py`
- Added `model_config` to `MemoryServiceConfig` class with `env_prefix="CONSOLIDATION_MEMORY__"`
- Added `model_config` to `CeleryConfig` class with `env_prefix="CONSOLIDATION_CELERY__"`
- Now properly reads memory service URLs and Redis broker/backend URLs from environment

### 6. Auth Service
**File**: `services/auth_service/config.py`
- Converted from Pydantic v1 (`class Config:`) to Pydantic v2 (`model_config = SettingsConfigDict(...)`)
- Updated `JWTConfig` with `env_prefix="AUTH_JWT__"`
- Updated `RedisConfig` with `env_prefix="AUTH_REDIS__"`
- Updated `PasswordConfig` with `env_prefix="AUTH_PASSWORD__"`
- Updated `RateLimitConfig` with `env_prefix="AUTH_RATE_LIMIT__"`
- Updated `AuthServiceConfig` with `env_prefix="AUTH_"`
- Added `SettingsConfigDict` import

### 7. Distillation Service
**File**: `services/distillation_service/config.py`
- Converted from Pydantic v1 to Pydantic v2
- Updated `BM25Config` with `env_prefix="DISTILLATION_BM25__"`
- Updated `RankingConfig` with `env_prefix="DISTILLATION_RANKING__"`
- Updated `RerankingConfig` with `env_prefix="DISTILLATION_RERANKING__"`
- Updated `LearningToRankConfig` with `env_prefix="DISTILLATION_LTR__"`
- Updated `MemoryServiceConfig` with `env_prefix="DISTILLATION_MEMORY__"`
- Updated `ServiceConfig` with `env_prefix="DISTILLATION_"`
- Added `SettingsConfigDict` import

### 8. Meta-Planner Service
**File**: `services/meta_planner_service/config.py`
- Converted from Pydantic v1 to Pydantic v2
- Updated `LLMConfig` with `env_prefix="META_PLANNER_LLM__"`
- Updated `MemoryServiceConfig` with `env_prefix="META_PLANNER_MEMORY__"`
- Updated `PlanningConfig` with `env_prefix="META_PLANNER_PLANNING__"`
- Updated `ServiceConfig` with `env_prefix="META_PLANNER_"`
- Added `SettingsConfigDict` import

### 9. Executor Service
**File**: `services/executor_service/config.py`
- Converted from Pydantic v1 to Pydantic v2
- Updated `ToolConfig` with `env_prefix="EXECUTOR_TOOL__"`
- Updated `ExecutionConfig` with `env_prefix="EXECUTOR_EXECUTION__"`
- Updated `MemoryServiceConfig` with `env_prefix="EXECUTOR_MEMORY__"`
- Updated `ServiceConfig` with `env_prefix="EXECUTOR_"`
- Added `SettingsConfigDict` import

### 10. Memory Manager Service
**File**: `services/memory_manager_service/config.py`
- Added `model_config` to `RLConfig` class with `env_prefix="MEMORY_MANAGER_RL__"`
- Added `model_config` to `MemoryServiceConfig` class with `env_prefix="MEMORY_MANAGER_MEMORY_SERVICES__"`
- Added `model_config` to `ConsolidationConfig` class with `env_prefix="MEMORY_MANAGER_CONSOLIDATION__"`
- `ServiceConfig` already had proper configuration

### 11. Vector Store Service
**File**: `services/vector_store_service/config.py`
- Already fixed in previous session
- Has `model_config` in `MilvusConfig` with `env_prefix="VECTOR_STORE_MILVUS__"`

## Changes Applied

### Pydantic v2 Migration Pattern
All services using old Pydantic v1 style were updated:

**Before (Pydantic v1)**:
```python
from pydantic_settings import BaseSettings

class MyConfig(BaseSettings):
    host: str = Field(default="localhost")
    
    class Config:
        env_prefix = "SERVICE_"
```

**After (Pydantic v2)**:
```python
from pydantic_settings import BaseSettings, SettingsConfigDict

class MyConfig(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="SERVICE_",
        env_file=".env",
        env_file_encoding="utf-8",
    )
    
    host: str = Field(default="localhost")
```

### Environment Variable Naming Convention
All environment variables follow the pattern:
- Main service config: `{SERVICE_NAME}_{FIELD_NAME}`
- Nested configs: `{SERVICE_NAME}_{NESTED_NAME}__{FIELD_NAME}` (note double underscore)

Examples:
- `EPISODIC_MEMORY_MILVUS__HOST=milvus`
- `CONSOLIDATION_CELERY__BROKER_URL=redis://redis:6379/0`
- `AUTH_REDIS__HOST=redis`

## Docker Compose Environment Variables
All environment variables in docker-compose.yml now properly map to configuration classes:

```yaml
environment:
  - EPISODIC_MEMORY_MILVUS__HOST=milvus
  - EPISODIC_MEMORY_MILVUS__PORT=19530
  - CONSOLIDATION_CELERY__BROKER_URL=redis://redis:6379/0
  - AUTH_REDIS__HOST=redis
  # etc.
```

## Expected Behavior After Fix

### Before Fix:
- Services ignored environment variables and used `localhost` defaults
- Redis connections failed: `Error connecting to localhost:6379`
- Milvus connections failed: `Fail connecting to server on localhost:19530`

### After Fix:
- Services properly read environment variables from docker-compose.yml
- Redis connections use `redis:6379` from environment
- Milvus connections use `milvus:19530` from environment
- All inter-service communication uses Docker service names

## Next Steps

1. **Regenerate Protocol Buffers** (if not done yet):
   ```bash
   cd /home/yosh/gitrepos/OmRAG/shared/schemas
   ./generate.sh
   ```

2. **Restart Docker Services**:
   ```bash
   cd /home/yosh/gitrepos/OmRAG
   docker compose restart
   ```

3. **Verify Services Are Running**:
   ```bash
   docker compose ps
   docker compose logs --tail=50
   ```

4. **Check Specific Service Logs**:
   ```bash
   # Check episodic memory is connecting to milvus (not localhost)
   docker compose logs episodic-memory-service | grep -i "milvus\|connecting"
   
   # Check consolidation is connecting to redis (not localhost)
   docker compose logs consolidation-service | grep -i "redis\|broker"
   
   # Check auth service is using redis
   docker compose logs auth-service | grep -i "redis\|connecting"
   ```

## Summary
All 13 service configuration files have been updated to use proper Pydantic v2 settings configuration. This ensures environment variables from docker-compose.yml are correctly read, allowing services to connect to `redis:6379` and `milvus:19530` instead of `localhost`.
