"""
Data models for Knowledge Base Service.

✓ FUNCTIONAL - Comprehensive Pydantic models for documents and chunks
"""
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum
from pydantic import BaseModel, Field, ConfigDict
import uuid


class DocumentStatus(str, Enum):
    """Document processing status."""
    PENDING = "pending"
    PROCESSING = "processing"
    INDEXED = "indexed"
    FAILED = "failed"


class ChunkingStrategy(str, Enum):
    """Document chunking strategies."""
    FIXED_SIZE = "fixed_size"  # Fixed character/token count
    SEMANTIC = "semantic"  # Semantic boundaries (paragraphs, sections)
    SLIDING_WINDOW = "sliding_window"  # Overlapping windows
    RECURSIVE = "recursive"  # Recursive splitting by separators


class DocumentMetadata(BaseModel):
    """Metadata for a document."""
    model_config = ConfigDict(protected_namespaces=())

    source: Optional[str] = Field(None, description="Document source (url, file path, etc)")
    author: Optional[str] = Field(None, description="Document author")
    created_date: Optional[datetime] = Field(None, description="Document creation date")
    tags: List[str] = Field(default_factory=list, description="Document tags")
    language: str = Field(default="en", description="Document language")
    content_type: str = Field(default="text/plain", description="MIME type")
    custom: Dict[str, Any] = Field(default_factory=dict, description="Custom metadata fields")


class ChunkingConfig(BaseModel):
    """Configuration for document chunking."""
    model_config = ConfigDict(protected_namespaces=())

    strategy: ChunkingStrategy = Field(
        default=ChunkingStrategy.FIXED_SIZE,
        description="Chunking strategy to use"
    )
    chunk_size: int = Field(default=512, ge=50, le=4096, description="Target chunk size in characters")
    chunk_overlap: int = Field(default=50, ge=0, le=512, description="Overlap between chunks")
    min_chunk_size: int = Field(default=100, ge=10, description="Minimum chunk size")
    max_chunks_per_doc: Optional[int] = Field(
        default=None,
        ge=1,
        description="Maximum chunks per document (None = unlimited)"
    )
    preserve_formatting: bool = Field(default=False, description="Preserve whitespace and formatting")
    separators: List[str] = Field(
        default_factory=lambda: ["\n\n", "\n", ". ", " "],
        description="Separators for recursive splitting (in priority order)"
    )


class DocumentChunk(BaseModel):
    """A chunk of a document with embeddings."""
    model_config = ConfigDict(protected_namespaces=())

    chunk_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique chunk ID")
    document_id: str = Field(..., description="Parent document ID")
    content: str = Field(..., min_length=1, description="Chunk text content")
    chunk_index: int = Field(..., ge=0, description="Chunk position in document")
    start_char: int = Field(..., ge=0, description="Start character position in original document")
    end_char: int = Field(..., ge=0, description="End character position in original document")
    embedding: Optional[List[float]] = Field(None, description="Vector embedding (populated after processing)")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Chunk-specific metadata")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Chunk creation timestamp")


class Document(BaseModel):
    """A document in the knowledge base."""
    model_config = ConfigDict(protected_namespaces=())

    document_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique document ID")
    user_id: str = Field(..., description="User who owns this document")
    collection_id: Optional[str] = Field(None, description="Collection/namespace this document belongs to")
    title: str = Field(..., min_length=1, max_length=500, description="Document title")
    content: str = Field(..., min_length=1, description="Full document content")
    status: DocumentStatus = Field(default=DocumentStatus.PENDING, description="Processing status")
    metadata: DocumentMetadata = Field(default_factory=DocumentMetadata, description="Document metadata")
    chunking_config: ChunkingConfig = Field(default_factory=ChunkingConfig, description="Chunking configuration")
    chunk_count: int = Field(default=0, ge=0, description="Number of chunks created")
    total_chars: int = Field(default=0, ge=0, description="Total character count")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Document creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    indexed_at: Optional[datetime] = Field(None, description="When document was indexed")
    error_message: Optional[str] = Field(None, description="Error message if processing failed")


class CreateDocumentRequest(BaseModel):
    """Request to create a new document."""
    model_config = ConfigDict(protected_namespaces=())

    user_id: str = Field(..., description="User ID")
    collection_id: Optional[str] = Field(None, description="Collection ID")
    title: str = Field(..., min_length=1, max_length=500, description="Document title")
    content: str = Field(..., min_length=1, description="Document content")
    metadata: Optional[DocumentMetadata] = None
    chunking_config: Optional[ChunkingConfig] = None


class UpdateDocumentRequest(BaseModel):
    """Request to update an existing document."""
    model_config = ConfigDict(protected_namespaces=())

    title: Optional[str] = Field(None, min_length=1, max_length=500, description="New title")
    content: Optional[str] = Field(None, min_length=1, description="New content")
    metadata: Optional[DocumentMetadata] = None
    chunking_config: Optional[ChunkingConfig] = None


class BulkUploadRequest(BaseModel):
    """Request to upload multiple documents."""
    model_config = ConfigDict(protected_namespaces=())

    user_id: str = Field(..., description="User ID")
    collection_id: Optional[str] = Field(None, description="Collection ID for all documents")
    documents: List[CreateDocumentRequest] = Field(..., min_length=1, description="Documents to upload")
    auto_index: bool = Field(default=True, description="Automatically index after upload")


class BulkUploadResponse(BaseModel):
    """Response from bulk upload operation."""
    model_config = ConfigDict(protected_namespaces=())

    total_submitted: int = Field(..., ge=0, description="Total documents submitted")
    total_created: int = Field(..., ge=0, description="Total documents created successfully")
    total_failed: int = Field(..., ge=0, description="Total documents that failed")
    document_ids: List[str] = Field(default_factory=list, description="IDs of created documents")
    errors: List[Dict[str, Any]] = Field(default_factory=list, description="Error details for failed documents")


class SearchRequest(BaseModel):
    """Request to search documents."""
    model_config = ConfigDict(protected_namespaces=())

    query: str = Field(..., min_length=1, description="Search query")
    user_id: str = Field(..., description="User ID")
    collection_id: Optional[str] = Field(None, description="Limit search to collection")
    top_k: int = Field(default=10, ge=1, le=100, description="Number of results to return")
    min_score: float = Field(default=0.0, ge=0.0, le=1.0, description="Minimum similarity score")
    filters: Dict[str, Any] = Field(default_factory=dict, description="Metadata filters")


class SearchResult(BaseModel):
    """A search result with similarity score."""
    model_config = ConfigDict(protected_namespaces=())

    chunk_id: str = Field(..., description="Chunk ID")
    document_id: str = Field(..., description="Document ID")
    content: str = Field(..., description="Chunk content")
    score: float = Field(..., ge=0.0, le=1.0, description="Similarity score")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Combined document and chunk metadata")
    highlight: Optional[str] = Field(None, description="Highlighted excerpt")


class SearchResponse(BaseModel):
    """Response from search operation."""
    model_config = ConfigDict(protected_namespaces=())

    query: str = Field(..., description="Original query")
    total_results: int = Field(..., ge=0, description="Total matching results")
    results: List[SearchResult] = Field(default_factory=list, description="Search results")
    execution_time_ms: float = Field(..., ge=0.0, description="Search execution time in milliseconds")
