# Embedding Service

High-performance text embedding generation service using transformer models, with optional ONNX optimization and Zig-accelerated post-processing.

## Features

- **Transformer Models**: Support for any sentence-transformers model
- **Multiple Backends**: PyTorch (default) and ONNX Runtime
- **Batch Processing**: Efficient batch encoding
- **Caching**: LRU cache for frequently requested embeddings
- **Similarity Computation**: Single and batch similarity calculations
- **HTTP API**: RESTful API for all operations
- **Async/Await**: Fully asynchronous for high concurrency

## Installation

```bash
cd services/embedding_service
pip install -r requirements.txt
```

## Configuration

Create a `.env` file:

```env
EMBEDDING_HOST=0.0.0.0
EMBEDDING_PORT=8002
EMBEDDING_MODEL__NAME=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_MODEL__DIMENSION=384
EMBEDDING_MODEL__DEVICE=cpu
EMBEDDING_CACHE__ENABLED=true
EMBEDDING_CACHE__MAX_SIZE=10000
EMBEDDING_LOG_LEVEL=INFO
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

### Embed Text
```http
POST /embed
Content-Type: application/json

{
  "texts": ["Hello world", "How are you?"]
}
```

Response:
```json
{
  "embeddings": [[0.1, 0.2, ...], [0.3, 0.4, ...]],
  "dimension": 384,
  "count": 2
}
```

### Batch Embed
```http
POST /embed/batch
Content-Type: application/json

{
  "texts": ["Text 1", "Text 2", "Text 3"],
  "batch_size": 32
}
```

### Compute Similarity
```http
POST /similarity
Content-Type: application/json

{
  "embedding1": [0.1, 0.2, ...],
  "embedding2": [0.3, 0.4, ...]
}
```

Or for batch similarity:
```http
POST /similarity
Content-Type: application/json

{
  "embedding1": [0.1, 0.2, ...],
  "embeddings2": [[0.3, 0.4, ...], [0.5, 0.6, ...]]
}
```

### Model Info
```http
GET /model/info
```

### Clear Cache
```http
POST /cache/clear
```

## Architecture

```
embedding_service/
├── config.py          # Configuration management
├── embedder.py        # Core embedding logic
├── main.py            # HTTP service and API
├── requirements.txt   # Python dependencies
└── tests/             # Unit and integration tests
```

## Supported Models

Any model from sentence-transformers is supported, including:

- `sentence-transformers/all-MiniLM-L6-v2` (384 dim, fast)
- `sentence-transformers/all-mpnet-base-v2` (768 dim, quality)
- `sentence-transformers/multi-qa-MiniLM-L6-cos-v1` (384 dim, QA)
- Custom fine-tuned models

## Performance Optimizations

- **Batch Processing**: Automatic batching for efficiency
- **Caching**: LRU cache for repeated texts
- **ONNX Runtime**: Optional ONNX backend for faster inference
- **Zig Integration**: Planned integration with Zig math libs for similarity

## Integration with Zig

Future integration points:
- Batch normalization using Zig vector operations
- Fast cosine similarity computation
- Top-K similarity search
- Vector preprocessing

## Dependencies

- **sentence-transformers**: Embedding model library
- **torch**: PyTorch backend
- **aiohttp**: Async HTTP server
- **numpy**: Numerical operations
- **pydantic**: Configuration validation
- **structlog**: Structured logging

## Future Enhancements

- [ ] ONNX model conversion and loading
- [ ] Zig bindings for similarity computation
- [ ] GPU support with CUDA
- [ ] Model quantization for smaller memory footprint
- [ ] Distributed inference across multiple workers
- [ ] Prometheus metrics
- [ ] Request batching with time-based windows
- [ ] Support for multiple models simultaneously
