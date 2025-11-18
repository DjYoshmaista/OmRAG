># Vector Store Service

High-performance vector storage and retrieval service using Milvus, optimized with Zig mathematical operations.

## Features

- **Milvus Integration**: Full-featured vector database operations
- **Collection Management**: Create, list, and delete vector collections
- **Vector Operations**: Insert, search, and delete vectors with metadata
- **Batch Operations**: Efficient batch insertion and search
- **Multiple Distance Metrics**: Support for COSINE, L2, and IP metrics
- **Flexible Indexing**: IVF_FLAT, HNSW, and other index types
- **HTTP API**: RESTful API for all operations
- **Async/Await**: Fully asynchronous for high concurrency

## Installation

```bash
cd services/vector_store_service
pip install -r requirements.txt
```

## Configuration

Create a `.env` file:

```env
VECTOR_STORE_HOST=0.0.0.0
VECTOR_STORE_PORT=8001
VECTOR_STORE_MILVUS__HOST=localhost
VECTOR_STORE_MILVUS__PORT=19530
VECTOR_STORE_DEFAULT_DIMENSION=768
VECTOR_STORE_LOG_LEVEL=INFO
```

## Running

```bash
python main.py
```

## API Endpoints

### Health Check
```http
GET /health
```

### List Collections
```http
GET /collections
```

### Create Collection
```http
POST /collections
Content-Type: application/json

{
  "name": "embeddings",
  "dimension": 768,
  "metric_type": "COSINE",
  "index_type": "IVF_FLAT"
}
```

### Insert Vectors
```http
POST /vectors/insert
Content-Type: application/json

{
  "collection": "embeddings",
  "vectors": [[0.1, 0.2, ...], [0.3, 0.4, ...]],
  "ids": ["id1", "id2"],
  "metadata": [{"source": "doc1"}, {"source": "doc2"}]
}
```

### Search Vectors
```http
POST /vectors/search
Content-Type: application/json

{
  "collection": "embeddings",
  "vectors": [[0.1, 0.2, ...]],
  "top_k": 10,
  "filters": "metadata['source'] == 'doc1'"
}
```

### Delete Vectors
```http
DELETE /vectors/delete
Content-Type: application/json

{
  "collection": "embeddings",
  "ids": ["id1", "id2"]
}
```

### Get Collection Stats
```http
GET /collections/{name}/stats
```

### Delete Collection
```http
DELETE /collections/{name}
```

## Architecture

```
vector_store_service/
├── config.py          # Configuration management
├── vector_store.py    # Core Milvus integration
├── main.py            # HTTP service and API
├── requirements.txt   # Python dependencies
└── tests/             # Unit and integration tests
```

## Integration with Zig

The service will use Zig-optimized operations for:
- Batch vector normalization
- Distance calculations
- Similarity computations
- Vector preprocessing

## Performance Considerations

- Uses connection pooling for Milvus
- Batch operations for efficiency
- Async I/O for high concurrency
- Structured logging for observability

## Dependencies

- **pymilvus**: Milvus Python SDK
- **aiohttp**: Async HTTP server
- **numpy**: Vector operations
- **pydantic**: Configuration validation
- **structlog**: Structured logging

## Future Enhancements

- [ ] Zig bindings integration for performance
- [ ] Distributed tracing
- [ ] Prometheus metrics
- [ ] Request validation with Protocol Buffers
- [ ] Automatic index optimization
- [ ] Caching layer
- [ ] Multi-collection search
- [ ] Vector compression
