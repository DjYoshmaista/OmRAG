"""
Tests for Pydantic models.

✓ FUNCTIONAL - Comprehensive model validation tests
"""
import pytest
from datetime import datetime
from pydantic import ValidationError

from services.knowledge_base_service.models import (
    DocumentStatus,
    ChunkingStrategy,
    DocumentMetadata,
    ChunkingConfig,
    DocumentChunk,
    Document,
    CreateDocumentRequest,
    UpdateDocumentRequest,
    BulkUploadRequest,
    SearchRequest,
    SearchResult,
    SearchResponse
)


class TestEnums:
    """Tests for enum types."""

    def test_document_status_values(self):
        """Test document status enum values."""
        assert DocumentStatus.PENDING == "pending"
        assert DocumentStatus.PROCESSING == "processing"
        assert DocumentStatus.INDEXED == "indexed"
        assert DocumentStatus.FAILED == "failed"

    def test_chunking_strategy_values(self):
        """Test chunking strategy enum values."""
        assert ChunkingStrategy.FIXED_SIZE == "fixed_size"
        assert ChunkingStrategy.SEMANTIC == "semantic"
        assert ChunkingStrategy.SLIDING_WINDOW == "sliding_window"
        assert ChunkingStrategy.RECURSIVE == "recursive"


class TestDocumentMetadata:
    """Tests for DocumentMetadata model."""

    def test_minimal_metadata(self):
        """Test creating minimal metadata."""
        metadata = DocumentMetadata()

        assert metadata.source is None
        assert metadata.author is None
        assert metadata.tags == []
        assert metadata.language == "en"
        assert metadata.content_type == "text/plain"
        assert metadata.custom == {}

    def test_full_metadata(self):
        """Test creating full metadata."""
        metadata = DocumentMetadata(
            source="https://example.com/doc.pdf",
            author="John Doe",
            created_date=datetime.utcnow(),
            tags=["important", "reference"],
            language="es",
            content_type="application/pdf",
            custom={"department": "engineering", "project": "alpha"}
        )

        assert metadata.source == "https://example.com/doc.pdf"
        assert metadata.author == "John Doe"
        assert isinstance(metadata.created_date, datetime)
        assert len(metadata.tags) == 2
        assert metadata.language == "es"
        assert metadata.content_type == "application/pdf"
        assert metadata.custom["department"] == "engineering"


class TestChunkingConfig:
    """Tests for ChunkingConfig model."""

    def test_default_config(self):
        """Test default chunking configuration."""
        config = ChunkingConfig()

        assert config.strategy == ChunkingStrategy.FIXED_SIZE
        assert config.chunk_size == 512
        assert config.chunk_overlap == 50
        assert config.min_chunk_size == 100
        assert config.max_chunks_per_doc is None
        assert config.preserve_formatting is False
        assert len(config.separators) == 4

    def test_custom_config(self):
        """Test custom chunking configuration."""
        config = ChunkingConfig(
            strategy=ChunkingStrategy.SEMANTIC,
            chunk_size=1024,
            chunk_overlap=100,
            min_chunk_size=200,
            max_chunks_per_doc=50,
            preserve_formatting=True
        )

        assert config.strategy == ChunkingStrategy.SEMANTIC
        assert config.chunk_size == 1024
        assert config.chunk_overlap == 100
        assert config.min_chunk_size == 200
        assert config.max_chunks_per_doc == 50
        assert config.preserve_formatting is True

    def test_validation_chunk_size_too_small(self):
        """Test chunk size validation (too small)."""
        with pytest.raises(ValidationError):
            ChunkingConfig(chunk_size=10)

    def test_validation_chunk_size_too_large(self):
        """Test chunk size validation (too large)."""
        with pytest.raises(ValidationError):
            ChunkingConfig(chunk_size=5000)

    def test_validation_overlap_negative(self):
        """Test overlap validation (negative)."""
        with pytest.raises(ValidationError):
            ChunkingConfig(chunk_overlap=-10)


class TestDocumentChunk:
    """Tests for DocumentChunk model."""

    def test_create_chunk(self):
        """Test creating a document chunk."""
        chunk = DocumentChunk(
            document_id="doc_123",
            content="This is a chunk of text.",
            chunk_index=0,
            start_char=0,
            end_char=24
        )

        assert chunk.chunk_id is not None
        assert len(chunk.chunk_id) > 0
        assert chunk.document_id == "doc_123"
        assert chunk.content == "This is a chunk of text."
        assert chunk.chunk_index == 0
        assert chunk.start_char == 0
        assert chunk.end_char == 24
        assert chunk.embedding is None
        assert isinstance(chunk.created_at, datetime)

    def test_chunk_with_embedding(self):
        """Test chunk with embedding vector."""
        embedding = [0.1] * 768
        chunk = DocumentChunk(
            document_id="doc_456",
            content="Chunk with embedding",
            chunk_index=1,
            start_char=25,
            end_char=45,
            embedding=embedding
        )

        assert chunk.embedding is not None
        assert len(chunk.embedding) == 768
        assert chunk.embedding[0] == 0.1

    def test_auto_generated_chunk_id(self):
        """Test that chunk_id is auto-generated and unique."""
        chunk1 = DocumentChunk(
            document_id="doc_1",
            content="Chunk 1",
            chunk_index=0,
            start_char=0,
            end_char=7
        )
        chunk2 = DocumentChunk(
            document_id="doc_1",
            content="Chunk 2",
            chunk_index=1,
            start_char=8,
            end_char=15
        )

        assert chunk1.chunk_id != chunk2.chunk_id


class TestDocument:
    """Tests for Document model."""

    def test_minimal_document(self):
        """Test creating a minimal document."""
        doc = Document(
            user_id="user123",
            title="Test Doc",
            content="Test content"
        )

        assert doc.document_id is not None
        assert doc.user_id == "user123"
        assert doc.collection_id is None
        assert doc.title == "Test Doc"
        assert doc.content == "Test content"
        assert doc.status == DocumentStatus.PENDING
        assert doc.chunk_count == 0
        assert doc.total_chars == 0
        assert isinstance(doc.created_at, datetime)
        assert isinstance(doc.updated_at, datetime)

    def test_full_document(self):
        """Test creating a full document."""
        metadata = DocumentMetadata(author="Jane Doe")
        chunking_config = ChunkingConfig(chunk_size=256)

        doc = Document(
            user_id="user456",
            collection_id="my_docs",
            title="Full Document",
            content="Complete content",
            metadata=metadata,
            chunking_config=chunking_config,
            status=DocumentStatus.INDEXED,
            chunk_count=5,
            total_chars=1000
        )

        assert doc.collection_id == "my_docs"
        assert doc.metadata.author == "Jane Doe"
        assert doc.chunking_config.chunk_size == 256
        assert doc.status == DocumentStatus.INDEXED
        assert doc.chunk_count == 5
        assert doc.total_chars == 1000

    def test_auto_generated_document_id(self):
        """Test that document_id is auto-generated and unique."""
        doc1 = Document(user_id="user1", title="Doc 1", content="Content 1")
        doc2 = Document(user_id="user2", title="Doc 2", content="Content 2")

        assert doc1.document_id != doc2.document_id

    def test_title_validation(self):
        """Test title validation."""
        # Title too short
        with pytest.raises(ValidationError):
            Document(user_id="user1", title="", content="Content")

        # Title too long
        with pytest.raises(ValidationError):
            Document(user_id="user1", title="x" * 501, content="Content")


class TestCreateDocumentRequest:
    """Tests for CreateDocumentRequest model."""

    def test_minimal_request(self):
        """Test minimal document creation request."""
        request = CreateDocumentRequest(
            user_id="user123",
            title="Test",
            content="Content"
        )

        assert request.user_id == "user123"
        assert request.collection_id is None
        assert request.title == "Test"
        assert request.content == "Content"
        assert request.metadata is None
        assert request.chunking_config is None

    def test_full_request(self):
        """Test full document creation request."""
        metadata = DocumentMetadata(author="Author")
        config = ChunkingConfig(chunk_size=1024)

        request = CreateDocumentRequest(
            user_id="user456",
            collection_id="collection",
            title="Full Request",
            content="Full content",
            metadata=metadata,
            chunking_config=config
        )

        assert request.collection_id == "collection"
        assert request.metadata.author == "Author"
        assert request.chunking_config.chunk_size == 1024


class TestUpdateDocumentRequest:
    """Tests for UpdateDocumentRequest model."""

    def test_update_title_only(self):
        """Test updating title only."""
        request = UpdateDocumentRequest(title="New Title")

        assert request.title == "New Title"
        assert request.content is None
        assert request.metadata is None

    def test_update_all_fields(self):
        """Test updating all fields."""
        metadata = DocumentMetadata(author="New Author")
        config = ChunkingConfig(chunk_size=2048)

        request = UpdateDocumentRequest(
            title="Updated",
            content="Updated content",
            metadata=metadata,
            chunking_config=config
        )

        assert request.title == "Updated"
        assert request.content == "Updated content"
        assert request.metadata.author == "New Author"
        assert request.chunking_config.chunk_size == 2048


class TestBulkUploadRequest:
    """Tests for BulkUploadRequest model."""

    def test_bulk_upload(self):
        """Test bulk upload request."""
        docs = [
            CreateDocumentRequest(user_id="user1", title=f"Doc {i}", content=f"Content {i}")
            for i in range(3)
        ]

        request = BulkUploadRequest(
            user_id="user1",
            collection_id="bulk",
            documents=docs,
            auto_index=True
        )

        assert request.user_id == "user1"
        assert request.collection_id == "bulk"
        assert len(request.documents) == 3
        assert request.auto_index is True

    def test_validation_empty_documents(self):
        """Test validation with empty documents list."""
        with pytest.raises(ValidationError):
            BulkUploadRequest(
                user_id="user1",
                documents=[]
            )


class TestSearchRequest:
    """Tests for SearchRequest model."""

    def test_minimal_search(self):
        """Test minimal search request."""
        request = SearchRequest(
            query="test query",
            user_id="user123"
        )

        assert request.query == "test query"
        assert request.user_id == "user123"
        assert request.collection_id is None
        assert request.top_k == 10
        assert request.min_score == 0.0
        assert request.filters == {}

    def test_full_search(self):
        """Test full search request."""
        request = SearchRequest(
            query="full search",
            user_id="user456",
            collection_id="docs",
            top_k=20,
            min_score=0.5,
            filters={"author": "John"}
        )

        assert request.collection_id == "docs"
        assert request.top_k == 20
        assert request.min_score == 0.5
        assert request.filters["author"] == "John"

    def test_validation_top_k_range(self):
        """Test top_k validation."""
        # Too small
        with pytest.raises(ValidationError):
            SearchRequest(query="test", user_id="user1", top_k=0)

        # Too large
        with pytest.raises(ValidationError):
            SearchRequest(query="test", user_id="user1", top_k=101)


class TestSearchResult:
    """Tests for SearchResult model."""

    def test_search_result(self):
        """Test search result creation."""
        result = SearchResult(
            chunk_id="chunk_123",
            document_id="doc_456",
            content="Result content",
            score=0.85,
            metadata={"author": "Author"}
        )

        assert result.chunk_id == "chunk_123"
        assert result.document_id == "doc_456"
        assert result.content == "Result content"
        assert result.score == 0.85
        assert result.metadata["author"] == "Author"
        assert result.highlight is None


class TestSearchResponse:
    """Tests for SearchResponse model."""

    def test_search_response(self):
        """Test search response creation."""
        results = [
            SearchResult(
                chunk_id=f"chunk_{i}",
                document_id="doc_1",
                content=f"Result {i}",
                score=0.9 - (i * 0.1)
            )
            for i in range(3)
        ]

        response = SearchResponse(
            query="test query",
            total_results=3,
            results=results,
            execution_time_ms=125.5
        )

        assert response.query == "test query"
        assert response.total_results == 3
        assert len(response.results) == 3
        assert response.execution_time_ms == 125.5
