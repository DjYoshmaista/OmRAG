"""
Memory Recall Tool - Retrieve episodic and semantic memories from OmRAG.

This tool enables AI assistants to access OmRAG's three-tiered memory system:
- Episodic Memory: Past task execution experiences
- Semantic Memory: Abstracted patterns and principles
"""

import logging
from typing import Any, Dict, List, Optional

from ..client import OmRAGClient, OmRAGClientError, client

logger = logging.getLogger(__name__)


# Tool definition for MCP
MEMORY_RECALL_TOOL_DEFINITION = {
    "name": "memory_recall",
    "description": """Recall relevant memories from OmRAG's cognitive memory system.

OmRAG maintains two types of long-term memory:

1. **Episodic Memory**: Complete records of past task executions, including:
   - Problem descriptions
   - Solution trajectories (step-by-step actions)
   - Outcomes and success indicators
   
2. **Semantic Memory**: Abstracted patterns and principles derived from episodes:
   - General principles that worked across multiple tasks
   - Best practices and guidelines
   - Domain knowledge patterns

Use this tool to recall relevant past experiences and learned knowledge.""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "What to search for in memory (e.g., 'authentication implementation', 'error handling patterns')",
            },
            "memory_type": {
                "type": "string",
                "enum": ["episodic", "semantic", "both"],
                "description": "Type of memory to search (default: both)",
                "default": "both",
            },
            "top_k": {
                "type": "integer",
                "description": "Number of results per memory type (default: 5, max: 10)",
                "default": 5,
                "minimum": 1,
                "maximum": 10,
            },
            "min_similarity": {
                "type": "number",
                "description": "Minimum similarity threshold (0.0-1.0, default: 0.5)",
                "default": 0.5,
                "minimum": 0.0,
                "maximum": 1.0,
            },
        },
        "required": ["query"],
    },
}


class MemoryRecallTool:
    """
    Memory Recall Tool implementation.

    Retrieves relevant memories from OmRAG's episodic and semantic memory systems.
    """

    def __init__(self, omrag_client: Optional[OmRAGClient] = None):
        self.client = omrag_client or client

    @property
    def name(self) -> str:
        return MEMORY_RECALL_TOOL_DEFINITION["name"]

    @property
    def description(self) -> str:
        return MEMORY_RECALL_TOOL_DEFINITION["description"]

    @property
    def input_schema(self) -> Dict[str, Any]:
        return MEMORY_RECALL_TOOL_DEFINITION["inputSchema"]

    async def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute memory recall.

        Args:
            arguments: Tool arguments containing:
                - query: What to search for
                - memory_type: episodic, semantic, or both
                - top_k: Number of results
                - min_similarity: Similarity threshold

        Returns:
            Formatted memory recall results
        """
        query = arguments.get("query")
        if not query:
            return "Error: 'query' parameter is required"

        memory_type = arguments.get("memory_type", "both")
        top_k = min(arguments.get("top_k", 5), 10)
        min_similarity = arguments.get("min_similarity", 0.5)

        logger.info(
            f"Memory recall: query='{query[:50]}...', type={memory_type}, top_k={top_k}"
        )

        results = {
            "episodic": [],
            "semantic": [],
            "errors": [],
        }

        try:
            # Search episodic memory
            if memory_type in ("episodic", "both"):
                try:
                    episodic_results = await self.client.episodic_search(
                        query=query,
                        top_k=top_k,
                        min_similarity=min_similarity,
                    )
                    results["episodic"] = episodic_results.get("results", [])
                except OmRAGClientError as e:
                    results["errors"].append(f"Episodic memory error: {e}")
                    logger.warning(f"Episodic search failed: {e}")

            # Search semantic memory
            if memory_type in ("semantic", "both"):
                try:
                    semantic_results = await self.client.semantic_search(
                        query=query,
                        top_k=top_k,
                        min_similarity=min_similarity,
                    )
                    results["semantic"] = semantic_results.get("results", [])
                except OmRAGClientError as e:
                    results["errors"].append(f"Semantic memory error: {e}")
                    logger.warning(f"Semantic search failed: {e}")

            return self._format_results(results, query, memory_type)

        except Exception as e:
            logger.exception(f"Unexpected error in memory recall: {e}")
            return f"Error: {e}"

    def _format_results(
        self, results: Dict[str, Any], query: str, memory_type: str
    ) -> str:
        """Format memory recall results as readable text."""
        output_lines = []

        output_lines.append(f'## Memory Recall Results for: "{query}"')
        output_lines.append("")

        # Report any errors
        if results["errors"]:
            output_lines.append("### Warnings")
            for error in results["errors"]:
                output_lines.append(f"- {error}")
            output_lines.append("")

        # Episodic memories
        if memory_type in ("episodic", "both"):
            output_lines.append("### Episodic Memories (Past Experiences)")
            episodic = results.get("episodic", [])

            if not episodic:
                output_lines.append("No relevant episodic memories found.")
            else:
                output_lines.append(f"Found {len(episodic)} relevant episodes:")
                output_lines.append("")

                for i, episode in enumerate(episodic, 1):
                    episode_id = episode.get("episode_id", "unknown")
                    similarity = episode.get("similarity", 0)
                    problem = episode.get("problem", {})
                    outcome = episode.get("outcome", {})

                    output_lines.append(
                        f"#### Episode {i} (Similarity: {similarity:.3f})"
                    )
                    output_lines.append(f"**ID**: `{episode_id}`")

                    if isinstance(problem, dict):
                        desc = problem.get("description", "No description")
                        category = problem.get("category", "unknown")
                        output_lines.append(f"**Problem**: {desc}")
                        output_lines.append(f"**Category**: {category}")
                    else:
                        output_lines.append(f"**Problem**: {problem}")

                    if isinstance(outcome, dict):
                        success = outcome.get("success", False)
                        quality = outcome.get("quality_score", 0)
                        output_lines.append(
                            f"**Outcome**: {'Success' if success else 'Failed'} (Quality: {quality:.2f})"
                        )

                    # Solution summary if available
                    solution = episode.get("solution", {})
                    if isinstance(solution, dict):
                        steps = solution.get("steps", [])
                        if steps:
                            output_lines.append(
                                f"**Steps**: {len(steps)} actions taken"
                            )

                    output_lines.append("")

            output_lines.append("")

        # Semantic memories
        if memory_type in ("semantic", "both"):
            output_lines.append("### Semantic Memories (Learned Principles)")
            semantic = results.get("semantic", [])

            if not semantic:
                output_lines.append("No relevant principles found.")
            else:
                output_lines.append(f"Found {len(semantic)} relevant principles:")
                output_lines.append("")

                for i, principle in enumerate(semantic, 1):
                    principle_id = principle.get("principle_id", "unknown")
                    similarity = principle.get("similarity", 0)
                    content = principle.get("content", "No content")
                    category = principle.get("category", "general")
                    confidence = principle.get("confidence", 0)

                    output_lines.append(
                        f"#### Principle {i} (Similarity: {similarity:.3f})"
                    )
                    output_lines.append(f"**ID**: `{principle_id}`")
                    output_lines.append(f"**Category**: {category}")
                    output_lines.append(f"**Confidence**: {confidence:.2f}")
                    output_lines.append("")
                    output_lines.append("**Content:**")
                    output_lines.append(f"> {content}")
                    output_lines.append("")

        return "\n".join(output_lines)


# Handler function for MCP registration
async def memory_recall_handler(arguments: Dict[str, Any]) -> str:
    """MCP handler for memory_recall tool."""
    tool = MemoryRecallTool()
    return await tool.execute(arguments)
