"""
Knowledge Base Service - FastAPI HTTP API.

✓ FUNCTIONAL - Complete HTTP API for document and search operations

Port: 8016
Tier: Intelligence
Dependencies: Redis (DB 8), Vector Store Service (8001), Embedding Service (8002)
"""
import structlog
from contextlib import asynccontextmanager
from datetime import datetime
from typing import List, Optional
import redis.asyncio as aioredis
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import PlainTextResponse
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

from conf import confClass as Config
from kb_manager import KnowledgeBaseManager
from models import (
    BulkUploadRequest,
    BulkUploadResponse,
    CreateDocumentRequest,
    Document,
    DocumentStatus,
    SearchRequest,
    SearchResponse,
    UpdateDocumentRequest,
)
from metrics import (
    metrics_request_count,
    metrics_request_duration,
)

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ],
    logger_factory=structlog.PrintLoggerFactory(),
)
logger = structlog.get_logger()

# Global state
redis_client: aioredis.Redis = None
kb_manager: KnowledgeBaseManager = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle."""
    global redis_client, kb_manager

    logger.info(
        "service_starting",
        service=Config.SERVICE_NAME,
        version=Config.SERVICE_VERSION,
        port=Config.PORT
    )

    # Validate configuration
    try:
        Config.validate()
    except Exception as e:
        logger.error("config_validation_failed", error=str(e))
        raise

    # Initialize Redis
    try:
        redis_client = aioredis.from_url(
            Config.get_redis_url(),
            max_connections=Config.REDIS_MAX_CONNECTIONS,
            socket_timeout=Config.REDIS_SOCKET_TIMEOUT,
            decode_responses=True
        )
        await redis_client.ping()
        logger.info("redis_connected", db=Config.REDIS_DB)
    except Exception as e:
        logger.error("redis_connection_failed", error=str(e))
        raise

    # Initialize Knowledge Base Manager
    kb_manager = KnowledgeBaseManager(redis_client)

    logger.info("service_ready", service=Config.SERVICE_NAME)

    yield

    # Cleanup
    logger.info("service_shutting_down")

    if kb_manager:
        await kb_manager.close()

    if redis_client:
        await redis_client.close()

    logger.info("service_stopped")


# Create FastAPI app
app = FastAPI(
    title="Knowledge Base Service",
    description="Document storage, chunking, and semantic search for O-RAG system",
    version=Config.SERVICE_VERSION,
    lifespan=lifespan
)


# ============================================================================
# Health & Monitoring
# ============================================================================

@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint.

    Returns service health status and dependency status.
    """
    health_status = {
        "status": "healthy",
        "service": Config.SERVICE_NAME,
        "version": Config.SERVICE_VERSION,
        "timestamp": datetime.utcnow().isoformat(),
        "dependencies": {}
    }

    # Check Redis
    try:
        await redis_client.ping()
        health_status["dependencies"]["redis"] = "healthy"
    except Exception as e:
        health_status["dependencies"]["redis"] = f"unhealthy: {str(e)}"
        health_status["status"] = "degraded"

    return health_status


@app.get("/metrics", tags=["Monitoring"])
async def metrics():
    """Prometheus metrics endpoint."""
    return PlainTextResponse(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


# ============================================================================
# Document Management
# ============================================================================

@app.post(
    "/api/v1/documents",
    response_model=Document,
    status_code=status.HTTP_201_CREATED,
    tags=["Documents"]
)
async def create_document(request: CreateDocumentRequest):
    """
    Create a new document.

    The document will be automatically chunked, embedded, and indexed asynchronously.

    **Request Body:**
    ```json
    {
      "user_id": "user123",
      "collection_id": "my_docs",
      "title": "Sample Document",
      "content": "This is the document content...",
      "metadata": {
        "source": "upload",
        "author": "John Doe"
      },
      "chunking_config": {
        "strategy": "fixed_size",
        "chunk_size": 512,
        "chunk_overlap": 50
      }
    }
    ```

    **Response (201):**
    Returns the created document with status "pending" or "processing".
    """
    start_time = datetime.utcnow()

    try:
        document = await kb_manager.create_document(request)

        duration = (datetime.utcnow() - start_time).total_seconds()
        metrics_request_duration.labels(method="POST", endpoint="/api/v1/documents").observe(duration)
        metrics_request_count.labels(method="POST", endpoint="/api/v1/documents", status="201").inc()

        logger.info(
            "http_request",
            method="POST",
            endpoint="/api/v1/documents",
            status=201,
            duration_seconds=duration
        )

        return document

    except ValueError as e:
        metrics_request_count.labels(method="POST", endpoint="/api/v1/documents", status="400").inc()
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        metrics_request_count.labels(method="POST", endpoint="/api/v1/documents", status="500").inc()
        logger.error("create_document_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get(
    "/api/v1/documents",
    response_model=List[Document],
    tags=["Documents"]
)
async def list_documents(
    user_id: str,
    collection_id: Optional[str] = None,
    status_filter: Optional[DocumentStatus] = None
):
    """
    List documents for a user.

    **Query Parameters:**
    - `user_id` (required): User ID
    - `collection_id` (optional): Filter by collection
    - `status_filter` (optional): Filter by status (pending, processing, indexed, failed)

    **Response (200):**
    Returns list of documents sorted by creation time (newest first).
    """
    start_time = datetime.utcnow()

    try:
        documents = await kb_manager.list_documents(
            user_id=user_id,
            collection_id=collection_id,
            status=status_filter
        )

        duration = (datetime.utcnow() - start_time).total_seconds()
        metrics_request_duration.labels(method="GET", endpoint="/api/v1/documents").observe(duration)
        metrics_request_count.labels(method="GET", endpoint="/api/v1/documents", status="200").inc()

        return documents

    except Exception as e:
        metrics_request_count.labels(method="GET", endpoint="/api/v1/documents", status="500").inc()
        logger.error("list_documents_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get(
    "/api/v1/documents/{document_id}",
    response_model=Document,
    tags=["Documents"]
)
async def get_document(document_id: str):
    """
    Get a specific document by ID.

    **Path Parameters:**
    - `document_id`: Document ID

    **Response (200):**
    Returns the document with all metadata, chunks, and processing status.

    **Response (404):**
    Document not found.
    """
    start_time = datetime.utcnow()

    try:
        document = await kb_manager.get_document(document_id)

        if not document:
            metrics_request_count.labels(method="GET", endpoint="/api/v1/documents/{document_id}", status="404").inc()
            raise HTTPException(status_code=404, detail="Document not found")

        duration = (datetime.utcnow() - start_time).total_seconds()
        metrics_request_duration.labels(method="GET", endpoint="/api/v1/documents/{document_id}").observe(duration)
        metrics_request_count.labels(method="GET", endpoint="/api/v1/documents/{document_id}", status="200").inc()

        return document

    except HTTPException:
        raise
    except Exception as e:
        metrics_request_count.labels(method="GET", endpoint="/api/v1/documents/{document_id}", status="500").inc()
        logger.error("get_document_error", document_id=document_id, error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@app.put(
    "/api/v1/documents/{document_id}",
    response_model=Document,
    tags=["Documents"]
)
async def update_document(document_id: str, request: UpdateDocumentRequest):
    """
    Update a document.

    If content is updated, the document will be re-processed automatically.

    **Path Parameters:**
    - `document_id`: Document ID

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

    **Response (404):**
    Document not found.
    """
    start_time = datetime.utcnow()

    try:
        document = await kb_manager.update_document(document_id, request)

        duration = (datetime.utcnow() - start_time).total_seconds()
        metrics_request_duration.labels(method="PUT", endpoint="/api/v1/documents/{document_id}").observe(duration)
        metrics_request_count.labels(method="PUT", endpoint="/api/v1/documents/{document_id}", status="200").inc()

        return document

    except ValueError as e:
        metrics_request_count.labels(method="PUT", endpoint="/api/v1/documents/{document_id}", status="404").inc()
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        metrics_request_count.labels(method="PUT", endpoint="/api/v1/documents/{document_id}", status="500").inc()
        logger.error("update_document_error", document_id=document_id, error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@app.delete(
    "/api/v1/documents/{document_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Documents"]
)
async def delete_document(document_id: str):
    """
    Delete a document and all its chunks.

    **Path Parameters:**
    - `document_id`: Document ID

    **Response (204):**
    Document deleted successfully.

    **Response (404):**
    Document not found.
    """
    start_time = datetime.utcnow()

    try:
        deleted = await kb_manager.delete_document(document_id)

        if not deleted:
            metrics_request_count.labels(method="DELETE", endpoint="/api/v1/documents/{document_id}", status="404").inc()
            raise HTTPException(status_code=404, detail="Document not found")

        duration = (datetime.utcnow() - start_time).total_seconds()
        metrics_request_duration.labels(method="DELETE", endpoint="/api/v1/documents/{document_id}").observe(duration)
        metrics_request_count.labels(method="DELETE", endpoint="/api/v1/documents/{document_id}", status="204").inc()

    except HTTPException:
        raise
    except Exception as e:
        metrics_request_count.labels(method="DELETE", endpoint="/api/v1/documents/{document_id}", status="500").inc()
        logger.error("delete_document_error", document_id=document_id, error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


# ============================================================================
# Bulk Operations
# ============================================================================

@app.post(
    "/api/v1/documents/bulk",
    response_model=BulkUploadResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Bulk Operations"]
)
async def bulk_upload(request: BulkUploadRequest):
    """
    Bulk upload multiple documents.

    **Request Body:**
    ```json
    {
      "user_id": "user123",
      "collection_id": "my_docs",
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
    """
    start_time = datetime.utcnow()

    try:
        response = await kb_manager.bulk_upload(request)

        duration = (datetime.utcnow() - start_time).total_seconds()
        metrics_request_duration.labels(method="POST", endpoint="/api/v1/documents/bulk").observe(duration)
        metrics_request_count.labels(method="POST", endpoint="/api/v1/documents/bulk", status="201").inc()

        return response

    except ValueError as e:
        metrics_request_count.labels(method="POST", endpoint="/api/v1/documents/bulk", status="400").inc()
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        metrics_request_count.labels(method="POST", endpoint="/api/v1/documents/bulk", status="500").inc()
        logger.error("bulk_upload_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


# ============================================================================
# Search
# ============================================================================

@app.post(
    "/api/v1/search",
    response_model=SearchResponse,
    tags=["Search"]
)
async def search(request: SearchRequest):
    """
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
    """
    start_time = datetime.utcnow()

    try:
        response = await kb_manager.search(request)

        duration = (datetime.utcnow() - start_time).total_seconds()
        metrics_request_duration.labels(method="POST", endpoint="/api/v1/search").observe(duration)
        metrics_request_count.labels(method="POST", endpoint="/api/v1/search", status="200").inc()

        return response

    except Exception as e:
        metrics_request_count.labels(method="POST", endpoint="/api/v1/search", status="500").inc()
        logger.error("search_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=Config.HOST,
        port=Config.PORT,
        log_level=Config.LOG_LEVEL.lower()
    )
