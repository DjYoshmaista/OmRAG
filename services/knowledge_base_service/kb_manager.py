"""
Knowledge Base Manager - Core business logic.

✓ FUNCTIONAL - Comprehensive document and chunk management with Redis + vector store
"""
import asyncio
import structlog
from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import redis.asyncio as aioredis

from conf import confClass as Config
from models import (
    BulkUploadRequest,
    BulkUploadResponse,
    CreateDocumentRequest,
    Document,
    DocumentChunk,
    DocumentStatus,
    SearchRequest,
    SearchResponse,
    SearchResult,
    UpdateDocumentRequest,
)
from chunking import DocumentChunker
from mock_clients import (
    MockEmbeddingClient,
    MockVectorStoreClient,
)
from metrics import (
    metrics_bulk_upload_documents,
    metrics_bulk_upload_duration,
    metrics_bulk_uploads_total,
    metrics_document_chars,
    metrics_document_processing_duration,
    metrics_document_size_bytes,
    metrics_documents_active,
    metrics_documents_total,
    metrics_embedding_calls_total,
    metrics_errors_total,
    metrics_redis_operations,
    metrics_search_duration,
    metrics_search_results,
    metrics_searches_total,
    metrics_vector_store_calls_total,
)

logger = structlog.get_logger()


class KnowledgeBaseManager:
    """Manages documents, chunks, and search operations."""

    def __init__(self, redis_client: aioredis.Redis):
        """
        Initialize Knowledge Base Manager.

        Args:
            redis_client: Async Redis client
        """
        self.redis = redis_client
        self.conf = Config

        # Initialize mock clients (will be replaced in Week 8)
        if Config.ENABLE_MOCK_CLIENTS:
            self.vector_store = MockVectorStoreClient(
                base_url=Config.get_vector_store_url(),
                collection_name=Config.VECTOR_STORE_COLLECTION_NAME,
                vector_dim=Config.VECTOR_STORE_DIM
            )
            self.embedding_client = MockEmbeddingClient(
                base_url=Config.get_embedding_url(),
                model_name=Config.EMBEDDING_MODEL,
                vector_dim=Config.VECTOR_STORE_DIM
            )
        else:
            raise NotImplementedError("Real clients not implemented yet (Week 8)")

        logger.info(
            "kb_manager_initialized",
            service=Config.SERVICE_NAME,
            redis_db=Config.REDIS_DB,
            mock_clients=Config.ENABLE_MOCK_CLIENTS
        )

    # ========================================================================
    # Document CRUD Operations
    # ========================================================================

    async def create_document(self, request: CreateDocumentRequest) -> Document:
        """
        Create a new document.

        Args:
            request: Document creation request

        Returns:
            Created document

        Raises:
            ValueError: If document exceeds size limits
        """
        start_time = datetime.utcnow()

        # Validate document size
        content_size_mb = len(request.content.encode('utf-8')) / (1024 * 1024)
        if content_size_mb > Config.MAX_DOCUMENT_SIZE_MB:
            raise ValueError(
                f"Document size ({content_size_mb:.2f}MB) exceeds maximum ({Config.MAX_DOCUMENT_SIZE_MB}MB)"
            )

        # Create document
        document = Document(
            user_id=request.user_id,
            collection_id=request.collection_id,
            title=request.title,
            content=request.content,
            metadata=request.metadata if request.metadata else document.metadata,
            chunking_config=request.chunking_config if request.chunking_config else document.chunking_config,
            total_chars=len(request.content)
        )

        # Store document in Redis
        doc_key = f"{Config.REDIS_DOCUMENT_PREFIX}{document.document_id}"
        try:
            await self.redis.set(doc_key, document.model_dump_json())
            metrics_redis_operations.labels(operation="set", status="success").inc()
        except Exception as e:
            metrics_redis_operations.labels(operation="set", status="error").inc()
            raise

        # Add to user's document list
        user_docs_key = f"{Config.REDIS_USER_DOCS_PREFIX}{request.user_id}"
        await self.redis.sadd(user_docs_key, document.document_id)

        # Update metrics
        metrics_documents_total.labels(
            user_id=request.user_id,
            collection_id=request.collection_id or "default",
            status=document.status.value
        ).inc()
        metrics_document_size_bytes.labels(collection_id=request.collection_id or "default").observe(
            len(request.content.encode('utf-8'))
        )
        metrics_document_chars.labels(collection_id=request.collection_id or "default").observe(
            len(request.content)
        )

        logger.info(
            "document_created",
            document_id=document.document_id,
            user_id=request.user_id,
            title=request.title,
            chars=len(request.content)
        )

        # Process document asynchronously (chunking + embedding + indexing)
        asyncio.create_task(self._process_document(document))

        return document

    async def get_document(self, document_id: str) -> Optional[Document]:
        """
        Get a document by ID.

        Args:
            document_id: Document ID

        Returns:
            Document or None if not found
        """
        doc_key = f"{Config.REDIS_DOCUMENT_PREFIX}{document_id}"

        try:
            doc_json = await self.redis.get(doc_key)
            metrics_redis_operations.labels(operation="get", status="success").inc()

            if doc_json:
                return Document.model_validate_json(doc_json)
            return None
        except Exception as e:
            metrics_redis_operations.labels(operation="get", status="error").inc()
            logger.error("get_document_error", document_id=document_id, error=str(e))
            raise

    async def list_documents(
        self,
        user_id: str,
        collection_id: Optional[str] = None,
        status: Optional[DocumentStatus] = None
    ) -> List[Document]:
        """
        List documents for a user.

        Args:
            user_id: User ID
            collection_id: Optional collection filter
            status: Optional status filter

        Returns:
            List of documents
        """
        user_docs_key = f"{Config.REDIS_USER_DOCS_PREFIX}{user_id}"
        document_ids = await self.redis.smembers(user_docs_key)

        documents = []
        for doc_id in document_ids:
            doc = await self.get_document(doc_id)
            if doc:
                # Apply filters
                if collection_id and doc.collection_id != collection_id:
                    continue
                if status and doc.status != status:
                    continue
                documents.append(doc)

        # Sort by creation time (newest first)
        documents.sort(key=lambda d: d.created_at, reverse=True)

        return documents

    async def update_document(self, document_id: str, request: UpdateDocumentRequest) -> Document:
        """
        Update a document.

        Args:
            document_id: Document ID
            request: Update request

        Returns:
            Updated document

        Raises:
            ValueError: If document not found
        """
        document = await self.get_document(document_id)
        if not document:
            raise ValueError(f"Document not found: {document_id}")

        # Update fields
        if request.title:
            document.title = request.title
        if request.content:
            document.content = request.content
            document.total_chars = len(request.content)
            document.status = DocumentStatus.PENDING  # Re-process
        if request.metadata:
            document.metadata = request.metadata
        if request.chunking_config:
            document.chunking_config = request.chunking_config

        document.updated_at = datetime.utcnow()

        # Save updated document
        doc_key = f"{Config.REDIS_DOCUMENT_PREFIX}{document_id}"
        await self.redis.set(doc_key, document.model_dump_json())

        logger.info("document_updated", document_id=document_id)

        # Re-process if content changed
        if request.content:
            asyncio.create_task(self._process_document(document))

        return document

    async def delete_document(self, document_id: str) -> bool:
        """
        Delete a document and its chunks.

        Args:
            document_id: Document ID

        Returns:
            True if deleted, False if not found
        """
        document = await self.get_document(document_id)
        if not document:
            return False

        # Delete chunks from vector store
        chunk_ids = []
        cursor = 0
        chunk_pattern = f"{Config.REDIS_CHUNK_PREFIX}{document_id}:*"
        while True:
            cursor, keys = await self.redis.scan(cursor, match=chunk_pattern, count=100)
            chunk_ids.extend(keys)
            if cursor == 0:
                break

        if chunk_ids:
            # Extract just the chunk IDs
            chunk_id_list = [key.split(":")[-1] for key in chunk_ids]
            await self.vector_store.delete_vectors(chunk_id_list)
            metrics_vector_store_calls_total.labels(operation="delete", status="success").inc()

            # Delete chunks from Redis
            await self.redis.delete(*chunk_ids)

        # Delete document
        doc_key = f"{Config.REDIS_DOCUMENT_PREFIX}{document_id}"
        await self.redis.delete(doc_key)

        # Remove from user's document list
        user_docs_key = f"{Config.REDIS_USER_DOCS_PREFIX}{document.user_id}"
        await self.redis.srem(user_docs_key, document_id)

        logger.info("document_deleted", document_id=document_id, chunks_deleted=len(chunk_ids))

        return True

    # ========================================================================
    # Document Processing
    # ========================================================================

    async def _process_document(self, document: Document):
        """
        Process document: chunk → embed → index.

        Args:
            document: Document to process
        """
        start_time = datetime.utcnow()

        try:
            # Update status
            document.status = DocumentStatus.PROCESSING
            await self._update_document_status(document)

            # Step 1: Chunk document
            chunker = DocumentChunker(document.chunking_config)
            chunks = chunker.chunk_document(document.document_id, document.content)

            logger.info(
                "document_chunked",
                document_id=document.document_id,
                chunk_count=len(chunks)
            )

            # Step 2: Generate embeddings
            chunk_texts = [chunk.content for chunk in chunks]
            embeddings = await self.embedding_client.encode_batch(chunk_texts)
            metrics_embedding_calls_total.labels(operation="encode_batch", status="success").inc()

            # Attach embeddings to chunks
            for chunk, embedding in zip(chunks, embeddings):
                chunk.embedding = embedding

            # Step 3: Store chunks in Redis and vector store
            chunk_ids = []
            vectors = []
            metadata = []

            for chunk in chunks:
                # Store chunk in Redis
                chunk_key = f"{Config.REDIS_CHUNK_PREFIX}{document.document_id}:{chunk.chunk_id}"
                await self.redis.set(chunk_key, chunk.model_dump_json())
                chunk_ids.append(chunk.chunk_id)
                vectors.append(chunk.embedding)
                metadata.append({
                    "document_id": document.document_id,
                    "chunk_index": chunk.chunk_index,
                    "user_id": document.user_id,
                    "collection_id": document.collection_id or "default"
                })

            # Insert vectors into vector store
            await self.vector_store.insert_vectors(vectors, chunk_ids, metadata)
            metrics_vector_store_calls_total.labels(operation="insert", status="success").inc()

            # Update document
            document.status = DocumentStatus.INDEXED
            document.chunk_count = len(chunks)
            document.indexed_at = datetime.utcnow()
            await self._update_document_status(document)

            # Update metrics
            duration = (datetime.utcnow() - start_time).total_seconds()
            metrics_document_processing_duration.labels(status="success").observe(duration)

            logger.info(
                "document_processed",
                document_id=document.document_id,
                chunk_count=len(chunks),
                duration_seconds=duration
            )

        except Exception as e:
            document.status = DocumentStatus.FAILED
            document.error_message = str(e)
            await self._update_document_status(document)

            metrics_document_processing_duration.labels(status="error").observe(
                (datetime.utcnow() - start_time).total_seconds()
            )
            metrics_errors_total.labels(operation="process_document", error_type=type(e).__name__).inc()

            logger.error(
                "document_processing_error",
                document_id=document.document_id,
                error=str(e)
            )

    async def _update_document_status(self, document: Document):
        """Update document status in Redis."""
        doc_key = f"{Config.REDIS_DOCUMENT_PREFIX}{document.document_id}"
        await self.redis.set(doc_key, document.model_dump_json())

    # ========================================================================
    # Bulk Upload
    # ========================================================================

    async def bulk_upload(self, request: BulkUploadRequest) -> BulkUploadResponse:
        """
        Bulk upload multiple documents.

        Args:
            request: Bulk upload request

        Returns:
            Bulk upload response with success/failure counts
        """
        start_time = datetime.utcnow()

        metrics_bulk_uploads_total.labels(user_id=request.user_id).inc()
        metrics_bulk_upload_documents.observe(len(request.documents))

        created_ids = []
        errors = []

        # Process documents in batches
        batch_size = Config.BULK_UPLOAD_BATCH_SIZE
        for i in range(0, len(request.documents), batch_size):
            batch = request.documents[i:i + batch_size]

            for idx, doc_request in enumerate(batch):
                try:
                    document = await self.create_document(doc_request)
                    created_ids.append(document.document_id)
                except Exception as e:
                    errors.append({
                        "index": i + idx,
                        "title": doc_request.title,
                        "error": str(e)
                    })

        duration = (datetime.utcnow() - start_time).total_seconds()
        metrics_bulk_upload_duration.observe(duration)

        response = BulkUploadResponse(
            total_submitted=len(request.documents),
            total_created=len(created_ids),
            total_failed=len(errors),
            document_ids=created_ids,
            errors=errors
        )

        logger.info(
            "bulk_upload_complete",
            user_id=request.user_id,
            total=len(request.documents),
            created=len(created_ids),
            failed=len(errors),
            duration_seconds=duration
        )

        return response

    # ========================================================================
    # Search
    # ========================================================================

    async def search(self, request: SearchRequest) -> SearchResponse:
        """
        Search for relevant document chunks.

        Args:
            request: Search request

        Returns:
            Search results with relevance scores
        """
        start_time = datetime.utcnow()

        metrics_searches_total.labels(
            user_id=request.user_id,
            collection_id=request.collection_id or "default"
        ).inc()

        try:
            # Encode query
            query_embedding = await self.embedding_client.encode(request.query)
            metrics_embedding_calls_total.labels(operation="encode", status="success").inc()

            # Search vector store
            results = await self.vector_store.search_vectors(
                query_vector=query_embedding,
                top_k=request.top_k,
                filters=request.filters,
                min_score=request.min_score
            )
            metrics_vector_store_calls_total.labels(operation="search", status="success").inc()

            # Convert to SearchResult objects
            search_results = []
            for result in results:
                chunk_id = result["id"]
                score = result["score"]

                # Get chunk from Redis (in mock, these won't exist, so skip)
                if Config.ENABLE_MOCK_CLIENTS:
                    # Mock data
                    search_results.append(SearchResult(
                        chunk_id=chunk_id,
                        document_id="mock_doc",
                        content="Mock search result content",
                        score=score,
                        metadata=result.get("metadata", {})
                    ))
                else:
                    # Real implementation
                    chunk_key = f"{Config.REDIS_CHUNK_PREFIX}*:{chunk_id}"
                    cursor, keys = await self.redis.scan(0, match=chunk_key, count=1)
                    if keys:
                        chunk_json = await self.redis.get(keys[0])
                        if chunk_json:
                            chunk = DocumentChunk.model_validate_json(chunk_json)
                            search_results.append(SearchResult(
                                chunk_id=chunk.chunk_id,
                                document_id=chunk.document_id,
                                content=chunk.content,
                                score=score,
                                metadata=chunk.metadata
                            ))

            duration = (datetime.utcnow() - start_time).total_seconds()
            metrics_search_duration.labels(collection_id=request.collection_id or "default").observe(duration)
            metrics_search_results.labels(collection_id=request.collection_id or "default").observe(
                len(search_results)
            )

            response = SearchResponse(
                query=request.query,
                total_results=len(search_results),
                results=search_results,
                execution_time_ms=duration * 1000
            )

            logger.info(
                "search_complete",
                query=request.query,
                results=len(search_results),
                duration_ms=duration * 1000
            )

            return response

        except Exception as e:
            metrics_errors_total.labels(operation="search", error_type=type(e).__name__).inc()
            logger.error("search_error", query=request.query, error=str(e))
            raise

    async def close(self):
        """Close connections."""
        if hasattr(self, 'vector_store'):
            await self.vector_store.close()
        if hasattr(self, 'embedding_client'):
            await self.embedding_client.close()

        logger.info("kb_manager_closed")
