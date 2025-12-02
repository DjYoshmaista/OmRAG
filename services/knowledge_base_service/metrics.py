"""
Prometheus metrics for Knowledge Base Service.

✓ FUNCTIONAL - Comprehensive metrics for monitoring document operations
"""
from prometheus_client import Counter, Histogram, Gauge, Summary


# ============================================================================
# Request Metrics
# ============================================================================

metrics_request_count = Counter(
    'kb_service_requests_total',
    'Total HTTP requests to Knowledge Base Service',
    ['method', 'endpoint', 'status']
)

metrics_request_duration = Histogram(
    'kb_service_request_duration_seconds',
    'HTTP request duration in seconds',
    ['method', 'endpoint'],
    buckets=(0.01, 0.05, 0.1, 0.5, 1.0, 2.5, 5.0, 10.0)
)


# ============================================================================
# Document Metrics
# ============================================================================

metrics_documents_total = Counter(
    'kb_documents_total',
    'Total documents created',
    ['user_id', 'collection_id', 'status']
)

metrics_documents_active = Gauge(
    'kb_documents_active',
    'Number of documents currently indexed',
    ['collection_id']
)

metrics_document_size_bytes = Histogram(
    'kb_document_size_bytes',
    'Document size distribution in bytes',
    ['collection_id'],
    buckets=(1024, 10240, 102400, 1048576, 10485760, 104857600)  # 1KB to 100MB
)

metrics_document_chars = Histogram(
    'kb_document_chars',
    'Document character count distribution',
    ['collection_id'],
    buckets=(100, 500, 1000, 5000, 10000, 50000, 100000)
)

metrics_document_processing_duration = Histogram(
    'kb_document_processing_duration_seconds',
    'Document processing duration (chunking + embedding + indexing)',
    ['status'],
    buckets=(0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 60.0)
)


# ============================================================================
# Chunk Metrics
# ============================================================================

metrics_chunks_total = Counter(
    'kb_chunks_total',
    'Total chunks created',
    ['chunking_strategy']
)

metrics_chunks_per_document = Histogram(
    'kb_chunks_per_document',
    'Number of chunks per document',
    ['chunking_strategy'],
    buckets=(1, 5, 10, 20, 50, 100, 200, 500)
)

metrics_chunk_size_chars = Histogram(
    'kb_chunk_size_chars',
    'Chunk size distribution in characters',
    ['chunking_strategy'],
    buckets=(50, 100, 256, 512, 1024, 2048, 4096)
)


# ============================================================================
# Search Metrics
# ============================================================================

metrics_searches_total = Counter(
    'kb_searches_total',
    'Total search requests',
    ['user_id', 'collection_id']
)

metrics_search_duration = Histogram(
    'kb_search_duration_seconds',
    'Search operation duration',
    ['collection_id'],
    buckets=(0.01, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0, 5.0)
)

metrics_search_results = Histogram(
    'kb_search_results_count',
    'Number of search results returned',
    ['collection_id'],
    buckets=(0, 1, 5, 10, 20, 50, 100)
)

metrics_search_top_k = Histogram(
    'kb_search_top_k',
    'Distribution of top_k values in search requests',
    buckets=(1, 5, 10, 20, 50, 100)
)


# ============================================================================
# Bulk Upload Metrics
# ============================================================================

metrics_bulk_uploads_total = Counter(
    'kb_bulk_uploads_total',
    'Total bulk upload operations',
    ['user_id']
)

metrics_bulk_upload_documents = Histogram(
    'kb_bulk_upload_documents',
    'Number of documents per bulk upload',
    buckets=(1, 5, 10, 25, 50, 100, 200, 500)
)

metrics_bulk_upload_duration = Histogram(
    'kb_bulk_upload_duration_seconds',
    'Bulk upload operation duration',
    buckets=(1.0, 5.0, 10.0, 30.0, 60.0, 120.0, 300.0)
)

metrics_bulk_upload_success_rate = Gauge(
    'kb_bulk_upload_success_rate',
    'Success rate of documents in bulk uploads (0.0 to 1.0)'
)


# ============================================================================
# Vector Store Integration Metrics
# ============================================================================

metrics_vector_store_calls_total = Counter(
    'kb_vector_store_calls_total',
    'Total calls to Vector Store Service',
    ['operation', 'status']  # operation: insert, search, delete
)

metrics_vector_store_duration = Histogram(
    'kb_vector_store_duration_seconds',
    'Vector Store Service call duration',
    ['operation'],
    buckets=(0.01, 0.05, 0.1, 0.5, 1.0, 2.0, 5.0)
)

metrics_vector_store_vectors_inserted = Counter(
    'kb_vector_store_vectors_inserted_total',
    'Total vectors inserted into vector store'
)

metrics_vector_store_vectors_deleted = Counter(
    'kb_vector_store_vectors_deleted_total',
    'Total vectors deleted from vector store'
)


# ============================================================================
# Embedding Service Integration Metrics
# ============================================================================

metrics_embedding_calls_total = Counter(
    'kb_embedding_calls_total',
    'Total calls to Embedding Service',
    ['operation', 'status']  # operation: encode, encode_batch
)

metrics_embedding_duration = Histogram(
    'kb_embedding_duration_seconds',
    'Embedding Service call duration',
    ['operation'],
    buckets=(0.01, 0.05, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0)
)

metrics_embedding_texts_encoded = Counter(
    'kb_embedding_texts_encoded_total',
    'Total texts encoded into embeddings',
    ['batch']  # batch: single, batch
)


# ============================================================================
# Collection Metrics
# ============================================================================

metrics_collections_total = Gauge(
    'kb_collections_total',
    'Total number of collections'
)

metrics_documents_per_collection = Gauge(
    'kb_documents_per_collection',
    'Number of documents per collection',
    ['collection_id']
)


# ============================================================================
# Error Metrics
# ============================================================================

metrics_errors_total = Counter(
    'kb_errors_total',
    'Total errors encountered',
    ['operation', 'error_type']
)

metrics_document_failures = Counter(
    'kb_document_failures_total',
    'Total document processing failures',
    ['stage', 'error_type']  # stage: chunking, embedding, indexing
)


# ============================================================================
# Redis Metrics
# ============================================================================

metrics_redis_operations = Counter(
    'kb_redis_operations_total',
    'Total Redis operations',
    ['operation', 'status']
)

metrics_redis_duration = Histogram(
    'kb_redis_duration_seconds',
    'Redis operation duration',
    ['operation'],
    buckets=(0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1.0)
)
