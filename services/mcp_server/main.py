#!/usr/bin/env python3
"""
OmRAG MCP Server - Main Entry Point

This is the main entry point for the OmRAG MCP server, which exposes
OmRAG's RAG capabilities to MCP clients like opencode/Claude.

Usage:
    # Run as stdio MCP server (for opencode integration)
    python -m mcp_server.main

    # Or directly
    ./main.py

Environment Variables:
    - OMRAG_AUTH_TOKEN: Authentication token for OmRAG services
    - OMRAG_KB_SERVICE_URL: Knowledge Base Service URL
    - OMRAG_EPISODIC_SERVICE_URL: Episodic Memory Service URL
    - OMRAG_SEMANTIC_SERVICE_URL: Semantic Memory Service URL
    - OMRAG_PLANNER_SERVICE_URL: Meta-Planner Service URL
    - MCP_LOG_LEVEL: Logging level (DEBUG, INFO, WARNING, ERROR)
"""

import asyncio
import logging
import sys
from typing import Optional

from .config import config
from .protocol import MCPProtocolHandler
from .tools import (
    RAG_SEARCH_TOOL_DEFINITION,
    RAG_INGEST_TOOL_DEFINITION,
    MEMORY_RECALL_TOOL_DEFINITION,
    PLAN_GENERATE_TOOL_DEFINITION,
    rag_search_handler,
    rag_ingest_handler,
    memory_recall_handler,
    plan_generate_handler,
)
from .resources import (
    KnowledgeBaseResource,
    documents_handler,
    collections_handler,
    status_handler,
)
from .client import client


def setup_logging(level: str = "INFO") -> None:
    """Configure logging for the MCP server."""
    log_level = getattr(logging, level.upper(), logging.INFO)

    # Configure root logger
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        stream=sys.stderr,  # MCP uses stdout for protocol, stderr for logs
    )

    # Reduce noise from HTTP libraries
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)


def create_mcp_server() -> MCPProtocolHandler:
    """
    Create and configure the MCP server with all tools and resources.

    Returns:
        Configured MCPProtocolHandler instance
    """
    handler = MCPProtocolHandler()

    # Register RAG tools
    handler.register_tool(
        name=RAG_SEARCH_TOOL_DEFINITION["name"],
        description=RAG_SEARCH_TOOL_DEFINITION["description"],
        input_schema=RAG_SEARCH_TOOL_DEFINITION["inputSchema"],
        handler=rag_search_handler,
    )

    handler.register_tool(
        name=RAG_INGEST_TOOL_DEFINITION["name"],
        description=RAG_INGEST_TOOL_DEFINITION["description"],
        input_schema=RAG_INGEST_TOOL_DEFINITION["inputSchema"],
        handler=rag_ingest_handler,
    )

    handler.register_tool(
        name=MEMORY_RECALL_TOOL_DEFINITION["name"],
        description=MEMORY_RECALL_TOOL_DEFINITION["description"],
        input_schema=MEMORY_RECALL_TOOL_DEFINITION["inputSchema"],
        handler=memory_recall_handler,
    )

    handler.register_tool(
        name=PLAN_GENERATE_TOOL_DEFINITION["name"],
        description=PLAN_GENERATE_TOOL_DEFINITION["description"],
        input_schema=PLAN_GENERATE_TOOL_DEFINITION["inputSchema"],
        handler=plan_generate_handler,
    )

    # Register knowledge base resources
    kb_resource = KnowledgeBaseResource()
    for resource_def in kb_resource.get_resource_definitions():
        handler.register_resource(
            uri=resource_def["uri"],
            name=resource_def["name"],
            description=resource_def.get("description"),
            mime_type=resource_def.get("mimeType"),
            handler=kb_resource.read_resource,
        )

    # Register prompts (optional, for structured interactions)
    handler.register_prompt(
        name="rag_query",
        description="Query the knowledge base with context retrieval",
        arguments=[
            {
                "name": "query",
                "description": "The question to answer",
                "required": True,
            },
            {
                "name": "collection",
                "description": "Optional collection to search",
                "required": False,
            },
        ],
    )

    handler.register_prompt(
        name="memory_context",
        description="Get relevant context from episodic and semantic memory",
        arguments=[
            {
                "name": "task",
                "description": "The task to find context for",
                "required": True,
            },
        ],
    )

    return handler


async def run_server():
    """Run the MCP server on stdio."""
    logger = logging.getLogger(__name__)
    logger.info(f"Starting OmRAG MCP Server v{config.version}")
    logger.info(f"Server name: {config.name}")
    logger.info(f"Knowledge Base URL: {config.services.knowledge_base}")

    # Create and run the server
    handler = create_mcp_server()

    try:
        await handler.run_stdio()
    except KeyboardInterrupt:
        logger.info("Server interrupted")
    except Exception as e:
        logger.exception(f"Server error: {e}")
        raise
    finally:
        # Cleanup
        await client.close()
        logger.info("Server shutdown complete")


def main():
    """Main entry point."""
    setup_logging(config.log_level)

    try:
        asyncio.run(run_server())
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
