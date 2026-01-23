"""
RAG Search Tool - Semantic search across the OmRAG knowledge base.

This tool enables AI assistants to search for relevant documents and information
using semantic similarity search powered by vector embeddings.
"""

import json
import logging
from typing import Any, Dict, List, Optional

from ..client import OmRAGClient, OmRAGClientError, client

logger = logging.getLogger(__name__)


# Tool definition for MCP
RAG_SEARCH_TOOL_DEFINITION = {
    "name": "rag_search",
    "description": """Search the OmRAG knowledge base for relevant documents using semantic similarity.

Use this tool to find information from indexed documents. The search uses vector embeddings
to find semantically similar content, not just keyword matches.

Returns matching document chunks with relevance scores.""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The search query - describe what information you're looking for",
            },
            "collection": {
                "type": "string",
                "description": "Optional: specific collection/namespace to search within",
            },
            "top_k": {
                "type": "integer",
                "description": "Number of results to return (default: 5, max: 20)",
                "default": 5,
                "minimum": 1,
                "maximum": 20,
            },
            "min_score": {
                "type": "number",
                "description": "Minimum similarity score threshold (0.0-1.0, default: 0.5)",
                "default": 0.5,
                "minimum": 0.0,
                "maximum": 1.0,
            },
        },
        "required": ["query"],
    },
}


class RagSearchTool:
    """
    RAG Search Tool implementation.

    Performs semantic search across the OmRAG knowledge base to find
    relevant document chunks.
    """

    def __init__(self, omrag_client: Optional[OmRAGClient] = None):
        self.client = omrag_client or client

    @property
    def name(self) -> str:
        return RAG_SEARCH_TOOL_DEFINITION["name"]

    @property
    def description(self) -> str:
        return RAG_SEARCH_TOOL_DEFINITION["description"]

    @property
    def input_schema(self) -> Dict[str, Any]:
        return RAG_SEARCH_TOOL_DEFINITION["inputSchema"]

    async def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute the RAG search.

        Args:
            arguments: Tool arguments containing:
                - query: Search query text
                - collection: Optional collection to search
                - top_k: Number of results
                - min_score: Minimum similarity threshold

        Returns:
            Formatted search results as string
        """
        query = arguments.get("query")
        if not query:
            return "Error: 'query' parameter is required"

        collection = arguments.get("collection")
        top_k = min(arguments.get("top_k", 5), 20)
        min_score = arguments.get("min_score", 0.5)

        logger.info(
            f"RAG search: query='{query[:50]}...', collection={collection}, top_k={top_k}"
        )

        try:
            results = await self.client.kb_search(
                query=query,
                collection_id=collection,
                top_k=top_k,
                min_score=min_score,
            )

            return self._format_results(results, query)

        except OmRAGClientError as e:
            logger.error(f"RAG search failed: {e}")
            return f"Search failed: {e}"
        except Exception as e:
            logger.exception(f"Unexpected error in RAG search: {e}")
            return f"Error: {e}"

    def _format_results(self, results: Dict[str, Any], query: str) -> str:
        """Format search results as readable text."""
        output_lines = []

        total_results = results.get("total_results", 0)
        search_results = results.get("results", [])
        execution_time = results.get("execution_time_ms", 0)

        output_lines.append(f'## Search Results for: "{query}"')
        output_lines.append(
            f"Found {total_results} relevant results (searched in {execution_time:.1f}ms)"
        )
        output_lines.append("")

        if not search_results:
            output_lines.append("No matching documents found. Try:")
            output_lines.append("- Rephrasing your query")
            output_lines.append("- Lowering the min_score threshold")
            output_lines.append("- Searching in a different collection")
            return "\n".join(output_lines)

        for i, result in enumerate(search_results, 1):
            score = result.get("score", 0)
            content = result.get("content", "")
            doc_id = result.get("document_id", "unknown")
            chunk_id = result.get("chunk_id", "unknown")
            metadata = result.get("metadata", {})

            output_lines.append(f"### Result {i} (Score: {score:.3f})")
            output_lines.append(f"**Document ID**: {doc_id}")
            output_lines.append(f"**Chunk ID**: {chunk_id}")

            if metadata:
                meta_str = ", ".join(
                    f"{k}: {v}" for k, v in metadata.items() if k not in ["embedding"]
                )
                if meta_str:
                    output_lines.append(f"**Metadata**: {meta_str}")

            output_lines.append("")
            output_lines.append("**Content:**")
            output_lines.append(f"```")
            output_lines.append(content[:1000] + ("..." if len(content) > 1000 else ""))
            output_lines.append("```")
            output_lines.append("")

        return "\n".join(output_lines)


# Handler function for MCP registration
async def rag_search_handler(arguments: Dict[str, Any]) -> str:
    """MCP handler for rag_search tool."""
    tool = RagSearchTool()
    return await tool.execute(arguments)
