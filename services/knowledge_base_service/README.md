# Knowledge Base Service

The Knowledge Base Service manages document storage, chunking, embedding, and semantic search for the O-RAG system. It provides a complete API for creating, updating, and searching documents with multiple chunking strategies and automatic vector indexing.

**Status**: ✅ Week 3 Complete - Full Implementation
**Port**: 8016
**Tier**: Intelligence
**Dependencies**: Redis (DB 8), Vector Store Service (8001), Embedding Service (8002)

---

## 📋 Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [API Endpoints](#api-endpoints)
- [Data Models](#data-models)
- [Chunking Strategies](#chunking-strategies)
- [Configuration](#configuration)
- [Development](#development)
- [Testing](#testing)
- [Monitoring](#monitoring)
- [Integration](#integration)
- [Future Work](#future-work)

---

## ✨ Features

### Core Functionality
- **Document Management**: Create, read, update, delete documents with metadata
- **Automatic Chunking**: 4 chunking strategies (fixed-size, semantic, sliding window, recursive)
- **Vector Embeddings**: Automatic embedding generation for all chunks
- **Semantic Search**: Vector similarity search with filtering
- **Bulk Operations**: Batch document upload with progress tracking
- **Collection Management**: Organize documents into collections/namespaces

### Chunking Strategies
- **Fixed Size**: Split by character count with overlap
- **Semantic**: Split by paragraph boundaries, respecting semantic units
- **Sliding Window**: Overlapping windows for contextual continuity
- **Recursive**: Hierarchical splitting by separator priority (\n\n → \n → . → space)

### Integration (Mock in Week 1-7, Real in Week 8+)
- **Vector Store Service**: Store and search document embeddings
- **Embedding Service**: Generate vector representations

### Monitoring
- **Prometheus Metrics**: Document counts, search performance, chunking statistics
- **Structured Logging**: JSON logs with structlog
- **Health Checks**: Redis connection monitoring

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│         Knowledge Base Service (8016)               │
├─────────────────────────────────────────────────────┤
│                                                      │
│  ┌──────────────┐      ┌────────────────────┐     │
│  │   FastAPI    │─────▶│  KnowledgeBase     │     │
│  │   HTTP API   │      │    Manager         │     │
│  └──────────────┘      └────────────────────┘     │
│                               │                     │
│                               ▼                     │
│         ┌────────────────────────────────┐         │
│         │    DocumentChunker             │         │
│         │  • Fixed Size                  │         │
│         │  • Semantic (Paragraphs)       │         │
│         │  • Sliding Window              │         │
│         │  • Recursive (Separators)      │         │
│         └────────────────────────────────┘         │
│                               │                     │
│                               ▼                     │
│                        ┌────────────┐              │
│                        │   Redis    │              │
│                        │   DB 8     │              │
│                        └────────────┘              │
│                                                      │
│  ┌─────────────── Mock Clients ───────────────┐   │
│  │ ⚠ Week 1-7: Placeholder implementations    │   │
│  │ ✓ Week 8+: Real HTTP clients with httpx   │   │
│  │                                             │   │
│  │ • MockVectorStoreClient → Vector (8001)    │   │
│  │ • MockEmbeddingClient → Embedding (8002)   │   │
│  └─────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

---

## 🌐 API Endpoints

### Health & Monitoring

#### `GET /health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "knowledge-base-service",
  "version": "1.0.0",
  "dependencies": {
    "redis": "healthy"
  }
}
```

#### `GET /metrics`
Prometheus metrics endpoint.

---

### Document Management

#### `POST /api/v1/documents`
Create a new document.

**Request Body:**
```json
{
  "user_id": "user123",
  "collection_id": "my_docs",
  "title": "Sample Document",
  "content": "This is the document content...",
  "metadata": {
    "source": "upload",
    "author": "John Doe",
    "tags": ["important"]
  },
  "chunking_config": {
    "strategy": "semantic",
    "chunk_size": 512,
    "chunk_overlap": 50
  }
}
```

**Response (201):**
```json
{
  "document_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user123",
  "collection_id": "my_docs",
  "title": "Sample Document",
  "status": "pending",
  "created_at": "2025-11-25T10:00:00Z"
}
```

**cURL Example:**
```bash
curl -X POST http://localhost:8016/api/v1/documents \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "title": "Test Document",
    "content": "This is a test document."
  }'
```

---

#### `GET /api/v1/documents`
List documents for a user.

**Query Parameters:**
- `user_id` (required): User ID
- `collection_id` (optional): Filter by collection
- `status_filter` (optional): Filter by status

**Response (200):**
```json
[
  {
    "document_id": "550e8400-...",
    "user_id": "user123",
    "title": "Document 1",
    "status": "indexed",
    "chunk_count": 10,
    "created_at": "2025-11-25T10:00:00Z"
  }
]
```

---

#### `GET /api/v1/documents/{document_id}`
Get a specific document.

**Response (200):**
```json
{
  "document_id": "550e8400-...",
  "user_id": "user123",
  "title": "Document Title",
  "content": "Full document content...",
  "status": "indexed",
  "chunk_count": 10,
  "metadata": {
    "author": "John Doe"
  }
}
```

---

#### `PUT /api/v1/documents/{document_id}`
Update a document.

**Request Body:**
```json
{
  "title": "Updated Title",
  "content": "Updated content...",
  "metadata": {
    "author": "Jane Doe"
  }
}
```

**Response (200):**
Returns the updated document.

---

#### `DELETE /api/v1/documents/{document_id}`
Delete a document and all its chunks.

**Response (204):**
Document deleted successfully.

---

### Bulk Operations

#### `POST /api/v1/documents/bulk`
Bulk upload multiple documents.

**Request Body:**
```json
{
  "user_id": "user123",
  "collection_id": "bulk_docs",
  "documents": [
    {
      "user_id": "user123",
      "title": "Doc 1",
      "content": "Content 1..."
    },
    {
      "user_id": "user123",
      "title": "Doc 2",
      "content": "Content 2..."
    }
  ],
  "auto_index": true
}
```

**Response (201):**
```json
{
  "total_submitted": 2,
  "total_created": 2,
  "total_failed": 0,
  "document_ids": ["doc_id_1", "doc_id_2"],
  "errors": []
}
```

---

### Search

#### `POST /api/v1/search`
Search for relevant document chunks using semantic similarity.

**Request Body:**
```json
{
  "query": "How do I configure the system?",
  "user_id": "user123",
  "collection_id": "my_docs",
  "top_k": 10,
  "min_score": 0.5,
  "filters": {
    "author": "John Doe"
  }
}
```

**Response (200):**
```json
{
  "query": "How do I configure the system?",
  "total_results": 5,
  "results": [
    {
      "chunk_id": "chunk_123",
      "document_id": "doc_456",
      "content": "To configure the system...",
      "score": 0.89,
      "metadata": {}
    }
  ],
  "execution_time_ms": 125.5
}
```

---

## 📊 Data Models

### Document
```python
{
  "document_id": str,          # Auto-generated UUID
  "user_id": str,              # User identifier
  "collection_id": str | null, # Collection/namespace
  "title": str,                # Document title
  "content": str,              # Full document content
  "status": DocumentStatus,    # pending, processing, indexed, failed
  "metadata": DocumentMetadata,
  "chunking_config": ChunkingConfig,
  "chunk_count": int,
  "total_chars": int,
  "created_at": datetime,
  "updated_at": datetime,
  "indexed_at": datetime | null,
  "error_message": str | null
}
```

### ChunkingConfig
```python
{
  "strategy": ChunkingStrategy,  # fixed_size, semantic, sliding_window, recursive
  "chunk_size": int = 512,       # Target chunk size (50-4096)
  "chunk_overlap": int = 50,     # Overlap between chunks
  "min_chunk_size": int = 100,   # Minimum chunk size
  "max_chunks_per_doc": int | null,  # Max chunks per document
  "preserve_formatting": bool = False,
  "separators": List[str]        # For recursive strategy
}
```

### DocumentChunk
```python
{
  "chunk_id": str,              # Auto-generated UUID
  "document_id": str,           # Parent document ID
  "content": str,               # Chunk text content
  "chunk_index": int,           # Position in document
  "start_char": int,            # Start position in original
  "end_char": int,              # End position in original
  "embedding": List[float] | null,  # Vector embedding (768-dim)
  "metadata": dict,
  "created_at": datetime
}
```

---

## 🔧 Chunking Strategies

### Fixed Size
- **Best for**: Uniform processing, consistent chunk sizes
- **Configuration**: `chunk_size`, `chunk_overlap`
- **Behavior**: Splits by character count with optional overlap

### Semantic
- **Best for**: Text documents, articles, books
- **Configuration**: `chunk_size`, `chunk_overlap`
- **Behavior**: Splits on paragraph boundaries (\n\n), respects semantic units

### Sliding Window
- **Best for**: Dense information, contextual continuity
- **Configuration**: `chunk_size`, `chunk_overlap`
- **Behavior**: Creates overlapping windows with guaranteed overlap

### Recursive
- **Best for**: Structured documents, code, hierarchical content
- **Configuration**: `chunk_size`, `chunk_overlap`, `separators`
- **Behavior**: Tries separators in priority order (\n\n → \n → . → space)

---

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `PORT` | HTTP server port | `8016` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `REDIS_HOST` | Redis hostname | `localhost` |
| `REDIS_PORT` | Redis port | `6379` |
| `REDIS_DB_KB` | Redis DB index | `8` |
| `MAX_DOCUMENT_SIZE_MB` | Max document size | `10` |
| `MAX_CHUNK_SIZE` | Max chunk size | `4096` |
| `DEFAULT_CHUNK_SIZE` | Default chunk size | `512` |
| `DEFAULT_CHUNK_OVERLAP` | Default overlap | `50` |
| `MAX_CHUNKS_PER_DOCUMENT` | Max chunks per doc | `1000` |
| `MAX_BULK_UPLOAD_SIZE` | Max bulk upload docs | `100` |
| `DEFAULT_SEARCH_TOP_K` | Default search results | `10` |
| `ENABLE_MOCK_CLIENTS` | Use mock integration clients | `true` |
| `VECTOR_STORE_SERVICE_URL` | Vector Store URL | `http://vector-store-service:8001` |
| `EMBEDDING_SERVICE_URL` | Embedding Service URL | `http://embedding-service:8002` |

### Redis Key Structure

- **Documents**: `kb:doc:{document_id}`
- **Chunks**: `kb:chunk:{document_id}:{chunk_id}`
- **User Documents**: `kb:user_docs:{user_id}` (set)
- **Collections**: `kb:collection:{collection_id}` (set)

---

## 🔧 Development

### Running Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export REDIS_HOST=localhost
export REDIS_DB_KB=8

# Run the service
python -m services.knowledge_base_service.main
```

### Docker Build

```bash
# Build image
docker build -t orag-knowledge-base-service -f services/knowledge_base_service/Dockerfile .

# Run container
docker run -p 8016:8016 \
  -e REDIS_HOST=redis \
  -e REDIS_DB_KB=8 \
  orag-knowledge-base-service
```

---

## 🧪 Testing

### Run Tests

```bash
# Run all tests
pytest services/knowledge_base_service/tests/

# Run with coverage
pytest services/knowledge_base_service/tests/ --cov=services/knowledge_base_service --cov-report=html

# Run specific test file
pytest services/knowledge_base_service/tests/test_models.py
pytest services/knowledge_base_service/tests/test_chunking.py
pytest services/knowledge_base_service/tests/test_kb_manager.py
pytest services/knowledge_base_service/tests/test_main.py
```

### Test Structure

- **test_models.py**: Pydantic model validation tests (80+ tests)
- **test_chunking.py**: Document chunking strategy tests (40+ tests)
- **test_kb_manager.py**: Business logic tests with Redis (15+ tests)
- **test_main.py**: API endpoint integration tests (20+ tests)
- **conftest.py**: Shared fixtures and test infrastructure

### Test Coverage Target
**Goal**: 80%+ coverage across all modules

---

## 📈 Monitoring

### Prometheus Metrics

```python
# Request Metrics
kb_service_requests_total{method, endpoint, status}
kb_service_request_duration_seconds{method, endpoint}

# Document Metrics
kb_documents_total{user_id, collection_id, status}
kb_documents_active{collection_id}
kb_document_size_bytes{collection_id}
kb_document_processing_duration_seconds{status}

# Chunk Metrics
kb_chunks_total{chunking_strategy}
kb_chunks_per_document{chunking_strategy}
kb_chunk_size_chars{chunking_strategy}

# Search Metrics
kb_searches_total{user_id, collection_id}
kb_search_duration_seconds{collection_id}
kb_search_results_count{collection_id}

# Integration Metrics
kb_vector_store_calls_total{operation, status}
kb_embedding_calls_total{operation, status}
```

### Example Queries

```promql
# Active documents per collection
kb_documents_active

# Average document processing time
rate(kb_document_processing_duration_seconds_sum[5m]) /
rate(kb_document_processing_duration_seconds_count[5m])

# Search latency (95th percentile)
histogram_quantile(0.95, kb_search_duration_seconds_bucket)

# Document creation rate
rate(kb_documents_total[5m])
```

---

## 🔗 Integration

### Mock Clients (Week 1-7)

All integrations use **mock clients** with clear ⚠ MOCK warnings:

- **MockVectorStoreClient**: Simulates vector storage and similarity search
- **MockEmbeddingClient**: Returns random normalized vectors

### Real Implementation (Week 8+)

In Week 8, mock clients will be replaced with real HTTP implementations:

```python
# Week 8+: Real Vector Store Client
class VectorStoreClient:
    async def insert_vectors(self, vectors, ids, metadata):
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/v1/collections/{self.collection}/vectors/insert",
                json={"vectors": vectors, "ids": ids, "metadata": metadata}
            )
            return response.json()
```

### Integration Points

1. **Vector Store Service** (Port 8001):
   - Insert document chunk embeddings
   - Search for similar chunks
   - Delete chunk vectors

2. **Embedding Service** (Port 8002):
   - Encode single texts
   - Batch encode document chunks
   - Generate query embeddings for search

---

## 🚀 Future Work

### Week 8+ (Real Integration)

- [ ] Replace MockVectorStoreClient with real HTTP client
- [ ] Replace MockEmbeddingClient with real HTTP client
- [ ] Implement retry logic for failed integrations
- [ ] Add circuit breaker for external service calls
- [ ] Implement webhook notifications for document processing

### Additional Features

- [ ] Document format support (PDF, DOCX, HTML)
- [ ] OCR integration for image-based documents
- [ ] Automatic language detection
- [ ] Document version control
- [ ] Chunk deduplication
- [ ] Advanced search filters (date range, metadata queries)
- [ ] Document summarization
- [ ] Multi-modal embeddings (text + images)

---

## 📚 Additional Resources

- **Main Documentation**: `/documentation/COMPREHENSIVE_REFERENCE.md`
- **Architecture**: `/documentation/ARCHITECTURE.md`
- **Development Roadmap**: `/documentation/DEVELOPMENT_ROADMAP.md`

---

**Version**: 1.0.0
**Last Updated**: 2025-11-26
**Maintainer**: O-RAG Development Team
