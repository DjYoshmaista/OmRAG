"""
Plan Generate Tool - Create execution plans using OmRAG's Meta-Planner.

This tool enables AI assistants to leverage OmRAG's LLM-powered planning
system to generate step-by-step execution plans for complex tasks.
"""

import logging
from typing import Any, Dict, Optional

from ..client import OmRAGClient, OmRAGClientError, client

logger = logging.getLogger(__name__)


# Tool definition for MCP
PLAN_GENERATE_TOOL_DEFINITION = {
    "name": "plan_generate",
    "description": """Generate an execution plan for a task using OmRAG's Meta-Planner.

The Meta-Planner uses LLM-powered reasoning combined with memory retrieval
to create detailed, actionable plans. It can:

- Break complex problems into sequential steps
- Retrieve relevant past experiences to inform the plan
- Apply learned principles from semantic memory
- Suggest appropriate tools and approaches

Use this for complex tasks that benefit from structured planning.""",
    "inputSchema": {
        "type": "object",
        "properties": {
            "problem": {
                "type": "string",
                "description": "Clear description of the problem or task to plan for",
            },
            "context": {
                "type": "object",
                "description": "Optional additional context (e.g., constraints, requirements, domain)",
                "additionalProperties": True,
            },
            "use_memory": {
                "type": "boolean",
                "description": "Whether to use memory retrieval for context (default: true)",
                "default": True,
            },
        },
        "required": ["problem"],
    },
}


class PlanGenerateTool:
    """
    Plan Generate Tool implementation.

    Uses OmRAG's Meta-Planner service to generate execution plans.
    """

    def __init__(self, omrag_client: Optional[OmRAGClient] = None):
        self.client = omrag_client or client

    @property
    def name(self) -> str:
        return PLAN_GENERATE_TOOL_DEFINITION["name"]

    @property
    def description(self) -> str:
        return PLAN_GENERATE_TOOL_DEFINITION["description"]

    @property
    def input_schema(self) -> Dict[str, Any]:
        return PLAN_GENERATE_TOOL_DEFINITION["inputSchema"]

    async def execute(self, arguments: Dict[str, Any]) -> str:
        """
        Execute plan generation.

        Args:
            arguments: Tool arguments containing:
                - problem: Problem description
                - context: Optional additional context
                - use_memory: Whether to use memory retrieval

        Returns:
            Formatted execution plan
        """
        problem = arguments.get("problem")
        if not problem:
            return "Error: 'problem' parameter is required"

        context = arguments.get("context", {})
        use_memory = arguments.get("use_memory", True)

        logger.info(
            f"Plan generate: problem='{problem[:50]}...', use_memory={use_memory}"
        )

        try:
            result = await self.client.generate_plan(
                problem_description=problem,
                context=context,
                use_memory=use_memory,
            )

            return self._format_plan(result, problem)

        except OmRAGClientError as e:
            logger.error(f"Plan generation failed: {e}")
            return f"Plan generation failed: {e}"
        except Exception as e:
            logger.exception(f"Unexpected error in plan generation: {e}")
            return f"Error: {e}"

    def _format_plan(self, result: Dict[str, Any], problem: str) -> str:
        """Format generated plan as readable text."""
        output_lines = []

        plan_id = result.get("plan_id", "unknown")
        status = result.get("status", "unknown")

        output_lines.append(f"## Execution Plan")
        output_lines.append("")
        output_lines.append(f"**Plan ID**: `{plan_id}`")
        output_lines.append(f"**Status**: {status}")
        output_lines.append("")
        output_lines.append(f"**Problem**: {problem}")
        output_lines.append("")

        # Plan overview
        plan = result.get("plan", {})
        if isinstance(plan, dict):
            goal = plan.get("goal", problem)
            approach = plan.get("approach", "")

            if approach:
                output_lines.append("### Approach")
                output_lines.append(approach)
                output_lines.append("")

        # Plan steps
        steps = result.get("steps", []) or plan.get("steps", [])
        if steps:
            output_lines.append("### Steps")
            output_lines.append("")

            for i, step in enumerate(steps, 1):
                if isinstance(step, dict):
                    action = step.get(
                        "action", step.get("description", "Unknown action")
                    )
                    tool = step.get("tool", "")
                    details = step.get("details", "")

                    output_lines.append(f"**Step {i}**: {action}")
                    if tool:
                        output_lines.append(f"   - Tool: `{tool}`")
                    if details:
                        output_lines.append(f"   - Details: {details}")
                else:
                    output_lines.append(f"**Step {i}**: {step}")

                output_lines.append("")
        else:
            output_lines.append("### Steps")
            output_lines.append("No detailed steps generated.")
            output_lines.append("")

        # Memory context used
        memory_context = result.get("memory_context", {})
        if memory_context:
            episodes_used = memory_context.get("episodes", [])
            principles_used = memory_context.get("principles", [])

            if episodes_used or principles_used:
                output_lines.append("### Memory Context Used")

                if episodes_used:
                    output_lines.append(
                        f"- **Episodic memories**: {len(episodes_used)} relevant experiences retrieved"
                    )
                if principles_used:
                    output_lines.append(
                        f"- **Semantic memories**: {len(principles_used)} principles applied"
                    )

                output_lines.append("")

        # Estimated effort/complexity
        metadata = result.get("metadata", {})
        if metadata:
            complexity = metadata.get("complexity", "")
            estimated_time = metadata.get("estimated_time", "")

            if complexity or estimated_time:
                output_lines.append("### Metadata")
                if complexity:
                    output_lines.append(f"- **Complexity**: {complexity}")
                if estimated_time:
                    output_lines.append(f"- **Estimated Time**: {estimated_time}")
                output_lines.append("")

        return "\n".join(output_lines)


# Handler function for MCP registration
async def plan_generate_handler(arguments: Dict[str, Any]) -> str:
    """MCP handler for plan_generate tool."""
    tool = PlanGenerateTool()
    return await tool.execute(arguments)
