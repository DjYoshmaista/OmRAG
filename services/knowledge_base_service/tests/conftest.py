"""
Shared test fixtures for Knowledge Base Service.

✓ FUNCTIONAL - Complete test infrastructure
"""
import pytest
import pytest_asyncio
from typing import AsyncGenerator
import redis.asyncio as aioredis
from fastapi.testclient import TestClient

# Import service components
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))

from services.knowledge_base_service.conf import confClass as Config
from services.knowledge_base_service.kb_manager import KnowledgeBaseManager
from services.knowledge_base_service.models import (
    Document,
    DocumentMetadata,
    ChunkingConfig,
    ChunkingStrategy,
    CreateDocumentRequest,
    UpdateDocumentRequest,
    BulkUploadRequest,
    SearchRequest
)


@pytest.fixture(scope="session")
def event_loop():
    """Create an event loop for async tests."""
    import asyncio
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def redis_client() -> AsyncGenerator[aioredis.Redis, None]:
    """Create a Redis client for testing."""
    client = aioredis.from_url(
        Config.get_redis_url(),
        max_connections=10,
        decode_responses=True
    )

    # Clean up any existing test data
    await client.flushdb()

    yield client

    # Cleanup after tests
    await client.flushdb()
    await client.close()


@pytest_asyncio.fixture
async def kb_manager(redis_client: aioredis.Redis) -> AsyncGenerator[KnowledgeBaseManager, None]:
    """Create a KnowledgeBaseManager instance for testing."""
    manager = KnowledgeBaseManager(redis_client)

    yield manager

    await manager.close()


@pytest.fixture
def sample_metadata() -> DocumentMetadata:
    """Create sample document metadata."""
    return DocumentMetadata(
        source="test_upload",
        author="Test Author",
        tags=["test", "sample"],
        language="en",
        content_type="text/plain"
    )


@pytest.fixture
def sample_chunking_config() -> ChunkingConfig:
    """Create sample chunking configuration."""
    return ChunkingConfig(
        strategy=ChunkingStrategy.FIXED_SIZE,
        chunk_size=256,
        chunk_overlap=25,
        min_chunk_size=50
    )


@pytest.fixture
def sample_create_request(sample_metadata: DocumentMetadata, sample_chunking_config: ChunkingConfig) -> CreateDocumentRequest:
    """Create a sample document creation request."""
    return CreateDocumentRequest(
        user_id="test_user_123",
        collection_id="test_collection",
        title="Sample Document",
        content="This is a sample document for testing. " * 50,  # Make it long enough to chunk
        metadata=sample_metadata,
        chunking_config=sample_chunking_config
    )


@pytest.fixture
def minimal_create_request() -> CreateDocumentRequest:
    """Create a minimal document creation request."""
    return CreateDocumentRequest(
        user_id="test_user_456",
        title="Minimal Document",
        content="Short content for minimal document."
    )


@pytest.fixture
def large_document_request() -> CreateDocumentRequest:
    """Create a large document request."""
    content = "Lorem ipsum dolor sit amet, consectetur adipiscing elit. " * 200
    return CreateDocumentRequest(
        user_id="test_user_123",
        collection_id="large_docs",
        title="Large Document",
        content=content
    )


@pytest.fixture
def semantic_chunking_request(sample_metadata: DocumentMetadata) -> CreateDocumentRequest:
    """Create a document request with semantic chunking."""
    content = """# Introduction

This is the introduction paragraph. It contains some introductory text about the topic.

## Background

This section provides background information. It's separated into its own paragraph.

## Methods

The methods section describes the approach taken. This is another distinct paragraph.

## Results

The results show interesting findings. This paragraph summarizes the key results.

## Conclusion

In conclusion, this document demonstrates semantic chunking. Final thoughts are here."""

    return CreateDocumentRequest(
        user_id="test_user_123",
        title="Semantic Document",
        content=content,
        chunking_config=ChunkingConfig(
            strategy=ChunkingStrategy.SEMANTIC,
            chunk_size=200,
            chunk_overlap=20
        )
    )


@pytest.fixture
def update_request() -> UpdateDocumentRequest:
    """Create a document update request."""
    return UpdateDocumentRequest(
        title="Updated Title",
        content="Updated content for the document."
    )


@pytest.fixture
def bulk_upload_request(sample_metadata: DocumentMetadata) -> BulkUploadRequest:
    """Create a bulk upload request."""
    documents = [
        CreateDocumentRequest(
            user_id="bulk_user",
            collection_id="bulk_collection",
            title=f"Bulk Document {i}",
            content=f"Content for bulk document {i}. " * 20,
            metadata=sample_metadata
        )
        for i in range(5)
    ]

    return BulkUploadRequest(
        user_id="bulk_user",
        collection_id="bulk_collection",
        documents=documents,
        auto_index=True
    )


@pytest.fixture
def search_request() -> SearchRequest:
    """Create a search request."""
    return SearchRequest(
        query="sample document content",
        user_id="test_user_123",
        collection_id="test_collection",
        top_k=10,
        min_score=0.0
    )


@pytest_asyncio.fixture
async def app_client(kb_manager: KnowledgeBaseManager):
    """Create a test client for the FastAPI app."""
    from services.knowledge_base_service.main import app
    from services.knowledge_base_service import main as main_module

    # Override the global manager
    main_module.kb_manager = kb_manager
    main_module.redis_client = kb_manager.redis

    with TestClient(app) as client:
        yield client
