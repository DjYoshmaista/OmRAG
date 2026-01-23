"""
OmRAG MCP Server - Model Context Protocol server for opencode integration.

This package provides an MCP server that exposes OmRAG's RAG capabilities
as tools for AI assistants like opencode/Claude.

Available Tools:
- rag_search: Semantic search across knowledge base
- rag_ingest: Add documents to knowledge base
- memory_recall: Retrieve episodic/semantic memories
- plan_generate: Create execution plans

Resources:
- knowledge_base: Access to document collections

Author: OmRAG Development Team
Version: 1.0.0
"""

__version__ = "1.0.0"
__author__ = "OmRAG Development Team"
