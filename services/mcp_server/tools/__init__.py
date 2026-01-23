"""MCP Tools for OmRAG RAG operations."""

from .rag_search import (
    RagSearchTool,
    RAG_SEARCH_TOOL_DEFINITION,
    rag_search_handler,
)
from .rag_ingest import (
    RagIngestTool,
    RAG_INGEST_TOOL_DEFINITION,
    rag_ingest_handler,
)
from .memory_recall import (
    MemoryRecallTool,
    MEMORY_RECALL_TOOL_DEFINITION,
    memory_recall_handler,
)
from .plan_generate import (
    PlanGenerateTool,
    PLAN_GENERATE_TOOL_DEFINITION,
    plan_generate_handler,
)

__all__ = [
    # Tool classes
    "RagSearchTool",
    "RagIngestTool",
    "MemoryRecallTool",
    "PlanGenerateTool",
    # Tool definitions
    "RAG_SEARCH_TOOL_DEFINITION",
    "RAG_INGEST_TOOL_DEFINITION",
    "MEMORY_RECALL_TOOL_DEFINITION",
    "PLAN_GENERATE_TOOL_DEFINITION",
    # Handler functions
    "rag_search_handler",
    "rag_ingest_handler",
    "memory_recall_handler",
    "plan_generate_handler",
]
