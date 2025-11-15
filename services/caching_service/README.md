# Caching Service

**High-performance multi-layer caching with L1 (in-memory LRU) and L2 (Redis) tiers.**

The Caching Service provides intelligent caching with automatic cache promotion, hot key detection, compression, and Lua-scripted atomic operations.

---

## Features

- ✅ **Multi-Layer Cache**: L1 (in-memory LRU) + L2 (Redis) with automatic promotion
- ✅ **Smart Eviction**: LRU eviction policy with TTL support
- ✅ **Atomic Operations**: Lua scripts for complex Redis operations
- ✅ **Hot Key Detection**: Automatically identifies frequently accessed keys
- ✅ **Cache Warming**: Proactive batch cache population
- ✅ **Compression**: Automatic compression for large values (>1KB)
- ✅ **Metrics**: Detailed hit rates, latencies, and memory usage
- ✅ **Batch Operations**: Multi-get and multi-set for efficiency

---

## Architecture

```
┌─────────────────────────────────────────────┐
│         Caching Service                     │
├─────────────────────────────────────────────┤
│                                             │
│  ┌────────────────┐     ┌────────────────┐ │
│  │  L1 Cache      │     │  L2 Cache      │ │
│  │  (LRU)         │ --> │  (Redis)       │ │
│  │  In-Memory     │     │  Persistent    │ │
│  │  Max: 10K      │     │  TTL-based     │ │
│  └────────────────┘     └────────────────┘ │
│                                             │
│  ┌───────────────────────────────────────┐ │
│  │  Features:                            │ │
│  │  - Auto promotion (L2 → L1)           │ │
│  │  - Hot key detection                  │ │
│  │  - Compression (msgpack + zlib)       │ │
│  │  - Lua atomic operations              │ │
│  └───────────────────────────────────────┘ │
└─────────────────────────────────────────────┘
```

### Cache Flow

1. **GET Request**:
   - Check L1 (in-memory) → **Fast path** (~1μs)
   - If miss, check L2 (Redis) → **Slow path** (~1ms)
   - If L2 hit, promote to L1 for future fast access
   - Track access count for hot key detection

2. **SET Request**:
   - Write to L1 (in-memory)
   - Write to L2 (Redis) with TTL
   - Serialize with msgpack
   - Compress if value > 1KB

3. **Eviction**:
   - L1: LRU eviction when max size exceeded
   - L2: TTL-based expiration by Redis

---

## API Endpoints

### Health Check

```bash
GET /health
```

**Response**:
```json
{
  "service": "caching",
  "version": "0.1.0",
  "status": "healthy",
  "redis_connected": true,
  "l1_size": 1250,
  "l1_hit_rate": 0.85
}
```

---

### Get Value

```bash
POST /get
```

**Request**:
```json
{
  "key": "embedding:document123"
}
```

**Response**:
```json
{
  "found": true,
  "key": "embedding:document123",
  "value": [0.123, 0.456, 0.789, ...]
}
```

---

### Set Value

```bash
POST /set
```

**Request**:
```json
{
  "key": "embedding:document123",
  "value": [0.123, 0.456, 0.789, ...],
  "ttl": 3600,
  "l1_only": false
}
```

**Response**:
```json
{
  "success": true,
  "key": "embedding:document123"
}
```

**Parameters**:
- `ttl` (optional): Time to live in seconds (default: 3600)
- `l1_only` (optional): Store only in L1 cache (default: false)

---

### Delete Value

```bash
POST /delete
```

**Request**:
```json
{
  "key": "embedding:document123"
}
```

**Response**:
```json
{
  "deleted": true,
  "key": "embedding:document123"
}
```

---

### Check Exists

```bash
POST /exists
```

**Request**:
```json
{
  "key": "embedding:document123"
}
```

**Response**:
```json
{
  "exists": true,
  "key": "embedding:document123"
}
```

---

### Multi-Get (Batch Retrieval)

```bash
POST /multi_get
```

**Request**:
```json
{
  "keys": [
    "embedding:doc1",
    "embedding:doc2",
    "embedding:doc3"
  ]
}
```

**Response**:
```json
{
  "count": 2,
  "values": {
    "embedding:doc1": [0.1, 0.2, ...],
    "embedding:doc3": [0.3, 0.4, ...]
  }
}
```

*Note: Missing keys are omitted from the response.*

---

### Multi-Set (Batch Storage)

```bash
POST /multi_set
```

**Request**:
```json
{
  "items": {
    "embedding:doc1": [0.1, 0.2, ...],
    "embedding:doc2": [0.3, 0.4, ...],
    "embedding:doc3": [0.5, 0.6, ...]
  },
  "ttl": 7200
}
```

**Response**:
```json
{
  "success": true,
  "count": 3
}
```

---

### Cache Warming

Proactively populate cache with frequently needed data.

```bash
POST /warm
```

**Request**:
```json
{
  "items": {
    "frequent_query:1": {"results": [...]},
    "frequent_query:2": {"results": [...]},
    "popular_doc:100": {"embedding": [...]}
  },
  "ttl": 14400
}
```

**Response**:
```json
{
  "success": true,
  "items_cached": 3
}
```

---

### Clear Cache

**Warning**: Clears all cached data (L1 and L2).

```bash
POST /clear
```

**Response**:
```json
{
  "success": true,
  "message": "Cache cleared (L1 and L2)"
}
```

---

### Get Hot Keys

Retrieve list of frequently accessed keys (hot keys).

```bash
GET /hot_keys
```

**Response**:
```json
{
  "hot_keys": [
    "embedding:popular_doc",
    "search_result:common_query"
  ],
  "count": 2
}
```

*Hot keys are detected when access count exceeds threshold (default: 100) within time window (default: 60s).*

---

### Get Statistics

```bash
GET /stats
```

**Response**:
```json
{
  "statistics": {
    "l1": {
      "size": 1250,
      "max_size": 10000,
      "hit_count": 8500,
      "miss_count": 1500,
      "hit_rate": 0.85
    },
    "l2": {
      "used_memory": 52428800,
      "used_memory_human": "50M",
      "maxmemory": 2147483648
    },
    "metrics": {
      "l1_hits": 8500,
      "l1_misses": 1500,
      "l2_hits": 1200,
      "l2_misses": 300,
      "total_sets": 2000,
      "overall_hit_rate": 0.97,
      "hot_key_count": 15
    }
  }
}
```

---

## Configuration

Environment variables (prefix: `CACHING_`):

```bash
# Service
CACHING_HOST=0.0.0.0
CACHING_PORT=8006

# Redis
CACHING_REDIS__HOST=localhost
CACHING_REDIS__PORT=6379
CACHING_REDIS__DB=0
CACHING_REDIS__PASSWORD=
CACHING_REDIS__MAX_CONNECTIONS=50

# L1 Cache (In-Memory)
CACHING_L1__MAX_SIZE=10000
CACHING_L1__TTL=300
CACHING_L1__EVICTION_POLICY=lru

# L2 Cache (Redis)
CACHING_L2__DEFAULT_TTL=3600
CACHING_L2__MAX_TTL=86400
CACHING_L2__KEY_PREFIX=orag:cache:

# Hot Key Detection
CACHING_HOT_KEY__ENABLE=true
CACHING_HOT_KEY__THRESHOLD=100
CACHING_HOT_KEY__WINDOW_SECONDS=60

# Cache Warming
CACHING_WARMING__ENABLE=true
CACHING_WARMING__BATCH_SIZE=100

# Compression
CACHING_ENABLE_COMPRESSION=true
CACHING_COMPRESSION_THRESHOLD=1024

# Logging
CACHING_LOG_LEVEL=INFO
```

---

## Running the Service

### Install Dependencies

```bash
cd services/caching_service
pip install -r requirements.txt
```

### Start Redis (Required)

```bash
# Using Docker
docker run -d --name redis -p 6379:6379 redis:7-alpine

# Or using system package manager
sudo systemctl start redis
```

### Run Service

```bash
python main.py
```

Service will start on `http://localhost:8006`.

---

## Usage Examples

### 1. Cache Embeddings

```bash
# Store embedding
curl -X POST http://localhost:8006/set \
  -H "Content-Type: application/json" \
  -d '{
    "key": "embedding:doc_123",
    "value": [0.123, 0.456, 0.789],
    "ttl": 7200
  }'

# Retrieve embedding
curl -X POST http://localhost:8006/get \
  -H "Content-Type: application/json" \
  -d '{"key": "embedding:doc_123"}'
```

### 2. Batch Cache Search Results

```bash
curl -X POST http://localhost:8006/multi_set \
  -H "Content-Type: application/json" \
  -d '{
    "items": {
      "search:query1": {"results": ["doc1", "doc2"]},
      "search:query2": {"results": ["doc3", "doc4"]},
      "search:query3": {"results": ["doc5", "doc6"]}
    },
    "ttl": 1800
  }'
```

### 3. Warm Cache for Common Queries

```bash
curl -X POST http://localhost:8006/warm \
  -H "Content-Type: application/json" \
  -d '{
    "items": {
      "frequent_embedding:1": [0.1, 0.2, 0.3],
      "frequent_embedding:2": [0.4, 0.5, 0.6],
      "frequent_embedding:3": [0.7, 0.8, 0.9]
    },
    "ttl": 14400
  }'
```

### 4. Monitor Hot Keys

```bash
curl http://localhost:8006/hot_keys
curl http://localhost:8006/stats
```

---

## Use Cases

### Embedding Service Integration

Cache generated embeddings to avoid re-computation:

```python
# Pseudo-code for embedding service
async def get_embedding(text: str):
    cache_key = f"embedding:{hash(text)}"

    # Check cache
    cached = await caching_service.get(cache_key)
    if cached:
        return cached

    # Generate embedding
    embedding = await model.encode(text)

    # Cache result
    await caching_service.set(cache_key, embedding, ttl=7200)

    return embedding
```

### Vector Store Integration

Cache frequent similarity search results:

```python
# Pseudo-code for vector store
async def search_similar(query_embedding, k=10):
    cache_key = f"search:{hash(query_embedding)}:k{k}"

    # Check cache
    cached = await caching_service.get(cache_key)
    if cached:
        return cached

    # Perform search
    results = await milvus.search(query_embedding, k)

    # Cache results
    await caching_service.set(cache_key, results, ttl=1800)

    return results
```

### LLM Response Caching

Cache LLM responses for identical prompts:

```python
async def get_llm_response(prompt: str):
    cache_key = f"llm:{hash(prompt)}"

    cached = await caching_service.get(cache_key)
    if cached:
        return cached

    response = await llm.generate(prompt)
    await caching_service.set(cache_key, response, ttl=3600)

    return response
```

---

## Performance Characteristics

| Operation | L1 Hit | L2 Hit | Miss |
|-----------|--------|--------|------|
| Latency | ~1μs | ~1ms | ~10ms+ |
| Throughput | 1M+ ops/sec | 100K ops/sec | Varies |

### Memory Usage

- **L1 Cache**: ~500MB (10K items, avg 50KB each)
- **L2 Cache**: Configurable (Redis maxmemory)
- **Compression**: ~50-70% size reduction for text/embeddings

### Hit Rates

With proper warming and TTL tuning:
- **L1 Hit Rate**: 80-90%
- **L2 Hit Rate**: 95-99%
- **Overall Hit Rate**: 97-99%

---

## Lua Scripts

The service uses Lua scripts for atomic Redis operations:

### 1. `conditional_set.lua`
Set key only if condition is met (NX/XX/ANY).

### 2. `multi_get.lua`
Atomic multi-key retrieval with access tracking.

### 3. `increment_access_count.lua`
Track access counts for hot key detection.

### 4. `cache_warming.lua`
Batch cache population in single Redis command.

---

## Hot Key Detection

**How it works**:
1. Every cache access increments a counter (Redis INCR)
2. Counter has TTL matching detection window (default: 60s)
3. If count exceeds threshold (default: 100), key is marked "hot"
4. Hot keys can be prefetched or given special treatment

**Benefits**:
- Identify popular data for pre-caching
- Optimize retrieval paths for frequent queries
- Inform cache warming strategies

---

## Monitoring

### Key Metrics

- **Hit Rates**: L1, L2, and overall cache hit rates
- **Latency**: P50, P95, P99 latencies per cache layer
- **Memory**: L1 size, L2 memory usage
- **Hot Keys**: Number and identity of frequently accessed keys

### Grafana Dashboard

Recommended metrics to track:
```
cache_requests_total{layer="l1"}
cache_hits_total{layer="l1"}
cache_misses_total{layer="l1"}
cache_hit_rate{layer="l1"}

cache_requests_total{layer="l2"}
cache_hits_total{layer="l2"}
cache_misses_total{layer="l2"}
cache_hit_rate{layer="l2"}

cache_size{layer="l1"}
cache_hot_keys_count
redis_memory_used_bytes
```

---

## Testing

```bash
# Run unit tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=. --cov-report=html

# Run integration tests (requires Redis)
pytest tests/integration/ -v
```

---

## Future Enhancements

- [ ] **TTL Sliding Window**: Extend TTL on access
- [ ] **LFU Eviction**: Least-Frequently-Used policy
- [ ] **Tiered TTL**: Different TTLs per cache layer
- [ ] **Cache Stampede Protection**: Locking for thundering herd
- [ ] **Distributed Cache Invalidation**: Pub/sub for multi-instance
- [ ] **Bloom Filters**: Reduce L2 misses
- [ ] **Write-Through Mode**: Ensure cache coherency
- [ ] **Prometheus Metrics**: Native metrics export

---

## References

- **Redis**: https://redis.io/
- **LRU Cache**: Least Recently Used eviction policy
- **Lua Scripting**: https://redis.io/docs/interact/programmability/eval-intro/
- **MessagePack**: https://msgpack.org/

---

**Version**: 0.1.0
**Status**: Production-ready
**Last Updated**: 2025-11-13
