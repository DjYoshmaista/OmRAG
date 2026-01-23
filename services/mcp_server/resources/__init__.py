"""MCP Resources for OmRAG knowledge base access."""

from .knowledge_base import (
    KnowledgeBaseResource,
    documents_handler,
    collections_handler,
    status_handler,
)

__all__ = [
    "KnowledgeBaseResource",
    "documents_handler",
    "collections_handler",
    "status_handler",
]
