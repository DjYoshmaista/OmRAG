"""
RAG Ingest Tool - Add documents to the OmRAG knowledge base.

This tool enables AI assistants to index new documents into the knowledge base
for later retrieval via semantic search.
"""

import logging
from typing import Any, Dict, Optional

from ..client import OmRAGClient, OmRAGClientError, client

logger = logging.getLogger(__name__)


# Tool definition for MCP
RAG_INGEST_TOOL_DEFINITION = {
    "name": "rag_ingest",
    "description": """Add a document to the OmRAG knowledge base for semantic search.

Use this tool to index new content that should be searchable via rag_search.
The document will be automatically chunked, embedded, and indexed.

Supports multiple chunking strategies:
- semantic: Split by paragraphs (recommended for prose)
- fixed_size: Split by character count
- sliding_window: Overlapping chunks for context continuity
- recursive: Hierarchical splitting by separators""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "title": {
                "type": "string",
                "description": "Document title for identification",
            },
            "content": {
                "type": "string",
                "description": "The full text content to index",
            },
            "collection": {
                "type": "string",
                "description": "Optional: collection/namespace to organize documents",
            },
            "chunking_strategy": {
                "type": "string",
                "enum": ["semantic", "fixed_size", "sliding_window", "recursive"],
                "description": "How to split the document into chunks (default: semantic)",
                "default": "semantic",
            },
            "chunk_size": {
                "type": "integer",
                "description": "Target chunk size in characters (default: 512)",
                "default": 512,
                "minimum": 100,
                "maximum": 4096,
            },
            "metadata": {
                "type": "object",
                "description": "Optional metadata to attach to the document",
                "additionalProperties": True,
            },
        },
        "required": ["title", "content"],
    },
}


class RagIngestTool:
    """
    RAG Ingest Tool implementation.

    Adds documents to the OmRAG knowledge base with automatic
    chunking, embedding, and indexing.
    """

    def __init__(self, omrag_client: Optional[OmRAGClient] = None):
        self.client = omrag_client or client

    @property
    def name(self) -> str:
        return RAG_INGEST_TOOL_DEFINITION["name"]

    @property
    def description(self) -> str:
        return RAG_INGEST_TOOL_DEFINITION["description"]

    @property
    def input_schema(self) -> Dict[str, Any]:
        return RAG_INGEST_TOOL_DEFINITION["inputSchema"]

    async def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute document ingestion.

        Args:
            arguments: Tool arguments containing:
                - title: Document title
                - content: Document content
                - collection: Optional collection name
                - chunking_strategy: How to chunk the document
                - chunk_size: Target chunk size
                - metadata: Optional metadata

        Returns:
            Confirmation message with document details
        """
        title = arguments.get("title")
        content = arguments.get("content")

        if not title:
            return "Error: 'title' parameter is required"
        if not content:
            return "Error: 'content' parameter is required"

        collection = arguments.get("collection")
        chunking_strategy = arguments.get("chunking_strategy", "semantic")
        chunk_size = arguments.get("chunk_size", 512)
        metadata = arguments.get("metadata", {})

        # Validate chunk size
        chunk_size = max(100, min(4096, chunk_size))

        logger.info(
            f"RAG ingest: title='{title}', collection={collection}, "
            f"strategy={chunking_strategy}, content_length={len(content)}"
        )

        try:
            result = await self.client.kb_create_document(
                title=title,
                content=content,
                collection_id=collection,
                chunking_strategy=chunking_strategy,
                chunk_size=chunk_size,
                metadata=metadata,
            )

            return self._format_result(result)

        except OmRAGClientError as e:
            logger.error(f"RAG ingest failed: {e}")
            return f"Ingestion failed: {e}"
        except Exception as e:
            logger.exception(f"Unexpected error in RAG ingest: {e}")
            return f"Error: {e}"

    def _format_result(self, result: Dict[str, Any]) -> str:
        """Format ingestion result as readable text."""
        output_lines = []

        doc_id = result.get("document_id", "unknown")
        title = result.get("title", "Untitled")
        status = result.get("status", "unknown")
        chunk_count = result.get("chunk_count", 0)
        total_chars = result.get("total_chars", 0)
        collection = result.get("collection_id", "default")

        output_lines.append("## Document Ingested Successfully")
        output_lines.append("")
        output_lines.append(f"**Document ID**: `{doc_id}`")
        output_lines.append(f"**Title**: {title}")
        output_lines.append(f"**Status**: {status}")
        output_lines.append(f"**Collection**: {collection or 'default'}")
        output_lines.append(f"**Total Characters**: {total_chars:,}")
        output_lines.append(f"**Chunk Count**: {chunk_count}")
        output_lines.append("")

        if status == "pending" or status == "processing":
            output_lines.append(
                "The document is being processed. It will be available for search shortly."
            )
        elif status == "indexed":
            output_lines.append(
                "The document is now indexed and searchable via `rag_search`."
            )
        elif status == "failed":
            error = result.get("error_message", "Unknown error")
            output_lines.append(f"**Error**: {error}")

        return "\n".join(output_lines)


# Handler function for MCP registration
async def rag_ingest_handler(arguments: Dict[str, Any]) -> str:
    """MCP handler for rag_ingest tool."""
    tool = RagIngestTool()
    return await tool.execute(arguments)
