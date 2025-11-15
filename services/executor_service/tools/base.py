"""
Base Tool Interface

Defines the interface for all execution tools.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any
from dataclasses import dataclass
import structlog

logger = structlog.get_logger()


@dataclass
class ToolResult:
    """Result from tool execution."""

    success: bool
    output: Any
    error: str = ""
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class Tool(ABC):
    """Base class for all tools."""

    def __init__(self, config):
        self.config = config
        self.logger = logger.bind(tool=self.name)

    @property
    @abstractmethod
    def name(self) -> str:
        """Tool name."""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Tool description."""
        pass

    @property
    def enabled(self) -> bool:
        """Whether tool is enabled."""
        return True

    @abstractmethod
    async def execute(self, parameters: Dict[str, Any]) -> ToolResult:
        """
        Execute the tool with given parameters.

        Args:
            parameters: Tool-specific parameters

        Returns:
            ToolResult with success status and output
        """
        pass

    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """
        Validate tool parameters.

        Args:
            parameters: Parameters to validate

        Returns:
            True if valid, False otherwise
        """
        return True


class ToolRegistry:
    """Registry for all available tools."""

    def __init__(self):
        self.tools: Dict[str, Tool] = {}

    def register(self, tool: Tool):
        """Register a tool."""
        self.tools[tool.name] = tool
        logger.info(
            "tool_registered",
            tool_name=tool.name,
            enabled=tool.enabled
        )

    def get(self, name: str) -> Tool:
        """Get a tool by name."""
        if name not in self.tools:
            raise ValueError(f"Unknown tool: {name}")
        return self.tools[name]

    def list_tools(self) -> Dict[str, str]:
        """List all available tools."""
        return {
            name: tool.description
            for name, tool in self.tools.items()
            if tool.enabled
        }
