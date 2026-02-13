# Distillation Service

**Retrieval ranking optimization service for O-RAG.**

The Distillation Service enhances retrieval quality through multiple ranking algorithms (BM25, cosine similarity, hybrid) and optional cross-encoder reranking. It provides the final layer of optimization before results are returned to users.

---

## Overview

The distillation process refines retrieval results through intelligent ranking:

```
Vector Search → Initial Results → Ranking → Reranking → Optimized Results
  (Milvus)      (Top 100)         (BM25/Cosine/Hybrid)  (Cross-encoder)
```

### Key Features

- ✅ **Multiple Ranking Algorithms**: BM25, Cosine Similarity, Hybrid
- ✅ **Cross-Encoder Reranking**: Deep semantic relevance scoring
- ✅ **Feature Extraction**: For learning-to-rank model training
- ✅ **Algorithm Comparison**: A/B testing different rankers
- ✅ **Flexible Configuration**: Tune weights and parameters
- ✅ **Memory Service Integration**: Direct retrieval and ranking

---

## Architecture

### Components

1. **Rankers** (`rankers.py`):
   - `BM25Ranker`: Probabilistic text matching
   - `CosineRanker`: Embedding similarity
   - `HybridRanker`: Weighted combination
   - `CrossEncoderReranker`: Deep reranking
   - `FeatureExtractor`: LTR feature computation

2. **Distiller** (`distiller.py`):
   - Main orchestrator
   - Coordinates ranking and reranking
   - Integrates with memory services
   - Feature extraction for ML

3. **HTTP API** (`main.py`):
   - RESTful endpoints
   - Request validation
   - Error handling
   - Monitoring

---

## Ranking Algorithms

### 1. BM25 (Best Matching 25)

**What it is**: Probabilistic ranking function based on term frequency and document frequency.

**Formula**:
```
BM25(q,d) = Σ IDF(qi) · (f(qi,d) · (k1 + 1)) / (f(qi,d) + k1 · (1 - b + b · |d|/avgdl))
```

Where:
- `f(qi,d)`: Term frequency of qi in document d
- `|d|`: Document length
- `avgdl`: Average document length in corpus
- `k1`: Term frequency saturation (default: 1.5)
- `b`: Length normalization (default: 0.75)
- `IDF(qi)`: Inverse document frequency

**When to use**:
- Text-heavy retrieval
- Keyword matching important
- Have term statistics available

**Pros**:
- Handles term frequency well
- Length normalization
- Proven performance on text

**Cons**:
- Requires corpus statistics
- Doesn't capture semantics
- Sensitive to vocabulary mismatch

### 2. Cosine Similarity

**What it is**: Measures angle between query and document embedding vectors.

**Formula**:
```
cosine(q,d) = (q · d) / (||q|| · ||d||)
```

**When to use**:
- Semantic similarity important
- Embeddings available
- Vocabulary mismatch likely

**Pros**:
- Captures semantic similarity
- Robust to paraphrasing
- Fast with precomputed embeddings

**Cons**:
- Ignores term importance
- No length normalization
- Relies on embedding quality

### 3. Hybrid Ranking

**What it is**: Weighted combination of BM25 and cosine similarity.

**Formula**:
```
hybrid(q,d) = w_bm25 · BM25(q,d) + w_cos · cosine(q,d)
```

Default weights: `w_bm25 = 0.4`, `w_cos = 0.6`

**When to use**:
- Want both lexical and semantic matching
- Best overall performance
- Have both text and embeddings

**Pros**:
- Combines strengths of both
- Tunable weights
- Better than either alone

**Cons**:
- Requires both text and embeddings
- More complex
- Needs weight tuning

### 4. Cross-Encoder Reranking

**What it is**: Deep neural model that jointly encodes query and document for fine-grained scoring.

**Architecture**: BERT-based cross-attention between query and document.

**When to use**:
- After initial retrieval
- Quality more important than speed
- Top results need refinement

**Pros**:
- Highest accuracy
- Captures complex interactions
- State-of-the-art performance

**Cons**:
- Computationally expensive
- Not suitable for large candidate sets
- Requires GPU for speed

---

## API Endpoints

### Health Check

```bash
GET /health
```

**Response**:
```json
{
  "service": "distillation",
  "version": "0.1.0",
  "status": "healthy",
  "corpus_fitted": true,
  "reranker_enabled": true,
  "reranker_loaded": true
}
```

---

### Rank Documents

Rank provided documents for a query.

```bash
POST /rank
```

**Request**:
```json
{
  "query": "How to fix Python circular import?",
  "documents": [
    {
      "id": "doc1",
      "text": "Python circular imports occur when two modules import each other...",
      "embedding": [0.1, 0.2, ...]
    },
    {
      "id": "doc2",
      "text": "To resolve circular dependencies, refactor shared code...",
      "embedding": [0.15, 0.25, ...]
    }
  ],
  "query_embedding": [0.12, 0.22, ...],
  "algorithm": "hybrid",
  "top_k": 10,
  "rerank": true
}
```

**Response**:
```json
{
  "query": "How to fix Python circular import?",
  "algorithm": "hybrid",
  "reranked": true,
  "results": [
    {
      "document": {
        "id": "doc2",
        "text": "To resolve circular dependencies...",
        "embedding": [...]
      },
      "score": 0.952,
      "id": "doc2"
    },
    {
      "document": {
        "id": "doc1",
        "text": "Python circular imports occur...",
        "embedding": [...]
      },
      "score": 0.874,
      "id": "doc1"
    }
  ],
  "count": 2
}
```

**Parameters**:
- `query` (required): Query text
- `documents` (required): List of documents to rank
- `query_embedding` (optional): Precomputed query embedding
- `algorithm` (optional): `"bm25"`, `"cosine"`, or `"hybrid"` (default: from config)
- `top_k` (optional): Number of results (default: 10)
- `rerank` (optional): Apply cross-encoder reranking (default: true)

---

### Retrieve and Rank

Retrieve from memory services and rank results.

```bash
POST /retrieve_and_rank
```

**Request**:
```json
{
  "query": "debugging strategies for Python",
  "collection": "episodic",
  "algorithm": "hybrid",
  "top_k": 10,
  "rerank": true,
  "filter": {
    "category": "debugging",
    "domain": "python"
  }
}
```

**Response**: Same format as `/rank`

**Parameters**:
- `query` (required): Query text
- `collection` (required): `"episodic"` or `"semantic"`
- `algorithm` (optional): Ranking algorithm
- `top_k` (optional): Number of results (default: 10)
- `rerank` (optional): Apply reranking (default: true)
- `filter` (optional): Filters for memory retrieval

---

### Fit Corpus

Fit BM25 ranker on document corpus.

```bash
POST /corpus/fit
```

**Request**:
```json
{
  "documents": [
    {"id": "1", "text": "Document text here"},
    {"id": "2", "text": "Another document"}
  ]
}
```

**Response**:
```json
{
  "success": true,
  "corpus_size": 1000,
  "vocab_size": 5000,
  "avgdl": 150.5
}
```

---

### Corpus Statistics

```bash
GET /corpus/stats
```

**Response**:
```json
{
  "fitted": true,
  "corpus_size": 1000,
  "vocab_size": 5000,
  "avgdl": 150.5
}
```

---

### Extract Features

Extract ranking features for learning-to-rank.

```bash
POST /features/extract
```

**Request**:
```json
{
  "query": "Python import error",
  "documents": [...],
  "query_embedding": [...]
}
```

**Response**:
```json
{
  "query": "Python import error",
  "features": [
    {
      "doc_id": "1",
      "cosine_similarity": 0.85,
      "bm25_score": 12.5,
      "query_length": 3,
      "doc_length": 150,
      "term_overlap": 2,
      "term_overlap_ratio": 0.667,
      "query_coverage": 0.667,
      "doc_coverage": 0.013
    }
  ],
  "count": 1
}
```

**Features Extracted**:
- `cosine_similarity`: Embedding similarity score
- `bm25_score`: BM25 relevance score
- `query_length`: Number of query terms
- `doc_length`: Number of document terms
- `term_overlap`: Number of shared terms
- `term_overlap_ratio`: Overlap / query terms
- `query_coverage`: How much of query is covered
- `doc_coverage`: How much of document matches

---

### Compare Algorithms

Compare multiple ranking algorithms on same query.

```bash
POST /compare
```

**Request**:
```json
{
  "query": "debugging Python",
  "documents": [...],
  "algorithms": ["bm25", "cosine", "hybrid"],
  "top_k": 10
}
```

**Response**:
```json
{
  "query": "debugging Python",
  "comparisons": {
    "bm25": {
      "results": [...],
      "count": 10
    },
    "cosine": {
      "results": [...],
      "count": 10
    },
    "hybrid": {
      "results": [...],
      "count": 10
    }
  },
  "overlap": {
    "bm25_cosine": 0.7,
    "bm25_hybrid": 0.8,
    "cosine_hybrid": 0.9
  }
}
```

---

### Get Configuration

```bash
GET /config
```

**Response**:
```json
{
  "ranking": {
    "algorithm": "hybrid",
    "cosine_weight": 0.6,
    "bm25_weight": 0.4,
    "normalize_scores": true
  },
  "bm25": {
    "k1": 1.5,
    "b": 0.75,
    "epsilon": 0.25
  },
  "reranking": {
    "enabled": true,
    "model_name": "cross-encoder/ms-marco-MiniLM-L-6-v2",
    "top_k_for_rerank": 100
  }
}
```

---

## Configuration

Environment variables (prefix: `DISTILLATION_`):

```bash
# Service
DISTILLATION_HOST=0.0.0.0
DISTILLATION_PORT=8009

# Ranking
DISTILLATION_RANKING__ALGORITHM=hybrid  # bm25, cosine, hybrid, learned
DISTILLATION_RANKING__COSINE_WEIGHT=0.6
DISTILLATION_RANKING__BM25_WEIGHT=0.4
DISTILLATION_RANKING__NORMALIZE_SCORES=true

# BM25
DISTILLATION_BM25__K1=1.5
DISTILLATION_BM25__B=0.75
DISTILLATION_BM25__EPSILON=0.25

# Reranking
DISTILLATION_RERANKING__ENABLED=true
DISTILLATION_RERANKING__MODEL_NAME=cross-encoder/ms-marco-MiniLM-L-6-v2
DISTILLATION_RERANKING__TOP_K_FOR_RERANK=100
DISTILLATION_RERANKING__BATCH_SIZE=32
DISTILLATION_RERANKING__DEVICE=cpu  # or cuda/xpu

# Memory Services
DISTILLATION_MEMORY__EPISODIC_MEMORY_URL=http://localhost:8004
DISTILLATION_MEMORY__SEMANTIC_MEMORY_URL=http://localhost:8005
DISTILLATION_MEMORY__VECTOR_STORE_URL=http://localhost:8002
DISTILLATION_MEMORY__EMBEDDING_URL=http://localhost:8001

# Logging
DISTILLATION_LOG_LEVEL=INFO
```

---

## Running the Service

### Prerequisites

1. **Python 3.11+**
2. **Embedding Service** (for query embeddings)
3. **Memory Services** (for retrieve_and_rank)

### Install Dependencies

```bash
cd services/distillation_service
pip install -r requirements.txt
```

### Start Service

```bash
# Basic
python main.py

# With custom config
DISTILLATION_PORT=9000 python main.py

# Enable GPU reranking
DISTILLATION_RERANKING__DEVICE=xpu python main.py
```

Service will start on `http://localhost:8009`.

---

## Usage Examples

### Basic Ranking

```bash
curl -X POST http://localhost:8009/rank \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Python debugging tips",
    "documents": [
      {
        "id": "1",
        "text": "Use print statements and logging for debugging Python code",
        "embedding": [0.1, 0.2, 0.3]
      },
      {
        "id": "2",
        "text": "The pdb module provides an interactive debugger for Python",
        "embedding": [0.15, 0.25, 0.35]
      }
    ],
    "algorithm": "hybrid",
    "top_k": 5
  }'
```

### Retrieve and Rank from Memory

```bash
curl -X POST http://localhost:8009/retrieve_and_rank \
  -H "Content-Type: application/json" \
  -d '{
    "query": "How to handle exceptions in Python?",
    "collection": "semantic",
    "top_k": 10,
    "filter": {
      "domain": "python",
      "category": "error_handling"
    }
  }'
```

### Compare Algorithms

```bash
curl -X POST http://localhost:8009/compare \
  -H "Content-Type: application/json" \
  -d '{
    "query": "machine learning basics",
    "documents": [...],
    "algorithms": ["bm25", "cosine", "hybrid"],
    "top_k": 10
  }'
```

---

## Performance

### Ranking Speed

- **BM25**: ~1ms per document
- **Cosine**: ~0.1ms per document (with precomputed embeddings)
- **Hybrid**: ~1ms per document
- **Cross-encoder reranking**: ~50ms per document (CPU), ~5ms (GPU)

### Recommendations

- Use **hybrid** for best quality/speed tradeoff
- Enable **reranking** for top results (limit to top 100 candidates)
- **Fit BM25 corpus** once at startup for large document sets
- Use **GPU** for cross-encoder if available

### Resource Usage

- **Memory**: ~500MB base + ~1GB per cross-encoder model
- **CPU**: High during BM25 scoring
- **GPU**: Optional for reranking acceleration

---

## Algorithm Selection Guide

| Scenario | Recommended Algorithm | Rerank? |
|----------|----------------------|---------|
| **Keyword matching** | BM25 | No |
| **Semantic search** | Cosine | Yes |
| **General purpose** | Hybrid | Yes |
| **High precision needed** | Hybrid | Yes (required) |
| **Large candidate sets** | Hybrid | No (too slow) |
| **Real-time latency critical** | Cosine | No |
| **Offline batch processing** | Hybrid | Yes |

---

## Integration with Other Services

### With Episodic Memory

```python
# Retrieve episodes and rank
response = await client.post(
    "http://localhost:8009/retrieve_and_rank",
    json={
        "query": "debugging strategies",
        "collection": "episodic",
        "filter": {"success": True},
        "top_k": 10
    }
)
results = response.json()
```

### With Semantic Memory

```python
# Retrieve principles and rank
response = await client.post(
    "http://localhost:8009/retrieve_and_rank",
    json={
        "query": "code optimization patterns",
        "collection": "semantic",
        "top_k": 5
    }
)
principles = response.json()["results"]
```

### Custom Documents

```python
# Rank your own documents
response = await client.post(
    "http://localhost:8009/rank",
    json={
        "query": "query text",
        "documents": custom_docs,
        "algorithm": "hybrid",
        "rerank": True
    }
)
```

---

## Troubleshooting

### Reranker Not Loading

```
Error: Failed to load cross-encoder
```

**Solution**: Install sentence-transformers:
```bash
pip install sentence-transformers
```

Or disable reranking:
```bash
export DISTILLATION_RERANKING__ENABLED=false
```

### BM25 Not Fitted

```
{"error": "BM25 not fitted"}
```

**Solution**: Fit corpus first:
```bash
curl -X POST http://localhost:8009/corpus/fit \
  -H "Content-Type: application/json" \
  -d '{"documents": [...]}'
```

Or service will auto-fit on first request.

### Low Ranking Quality

**Solutions**:
1. Enable reranking: `DISTILLATION_RERANKING__ENABLED=true`
2. Tune hybrid weights: Increase cosine weight for semantic search
3. Fit BM25 on larger corpus
4. Use better embeddings (larger model)

---

## Monitoring

The Distillation Service includes comprehensive monitoring integration.

### Metrics Endpoint

```http
GET /metrics
```

Exposes Prometheus-formatted metrics including:

**Standard HTTP Metrics**:
- `http_requests_total{service="distillation",method,endpoint,status}` - Total requests
- `http_request_duration_seconds{service="distillation",method,endpoint}` - Request latency histogram
- `http_requests_in_progress{service="distillation",method,endpoint}` - In-progress requests

**Service Health**:
- `service_up{service="distillation"}` - Health status (1=healthy, 0=unhealthy)
- `service_info{service="distillation",version="1.0.0",tier="intelligence"}` - Service metadata

### Structured Logging

All logs are emitted in JSON format using `structlog`:

```json
{
  "timestamp": "2025-11-16T12:00:00.123456Z",
  "level": "INFO",
  "service": "distillation",
  "event": "request_processed",
  "endpoint": "/api/v1/endpoint",
  "duration": 0.045,
  "success": true
}
```

### Actionable Events

Critical events are logged with `actionable=true` for automated response triggers:

```json
{
  "timestamp": "2025-11-16T12:00:00.123456Z",
  "level": "ERROR",
  "service": "distillation",
  "event": "critical_error",
  "category": "error",
  "actionable": true,
  "severity": "high"
}
```

Retrieve via Monitoring Aggregator:
```bash
curl "http://localhost:8012/api/v1/events/actionable?window_minutes=60"
```

### Viewing Metrics

**Prometheus**: `http://localhost:9090`
```promql
# Request rate
rate(http_requests_total{service="distillation"}[5m])

# Error rate
rate(http_requests_total{service="distillation",status=~"5.."}[5m])

# 95th percentile latency
histogram_quantile(0.95, rate(http_request_duration_seconds_bucket{service="distillation"}[5m]))
```

**Grafana**: `http://localhost:3000` (admin/admin)
- Pre-configured dashboard for Distillation Service
- Intelligence tier overview dashboard
- System-wide overview

**Monitoring Aggregator**: `http://localhost:8012`
```bash
# Get distillation metrics
curl http://localhost:8012/api/v1/services/distillation

# Get intelligence tier overview
curl http://localhost:8012/api/v1/tiers/intelligence
```

### Log Queries

**Loki/Grafana**: Query logs with LogQL
```logql
# All distillation logs
{service="distillation"}

# Error logs only
{service="distillation"} | json | level="ERROR"

# Specific events
{service="distillation"} | json | event="request_processed"

# Average latency
avg_over_time({service="distillation"} | json | unwrap duration [5m])
```

See `documentation/MONITORING_GUIDE.md` for comprehensive monitoring documentation.

## Future Enhancements

- [ ] **Learning-to-Rank**: Train custom ranking models
- [ ] **Query Expansion**: Enhance queries with synonyms
- [ ] **Negative Sampling**: Filter irrelevant results
- [ ] **Personalization**: User-specific ranking
- [ ] **A/B Testing Framework**: Automated algorithm comparison
- [ ] **Caching**: Cache ranking results

---

**Version**: 0.1.0
**Status**: Production-ready
**Last Updated**: 2025-11-13
