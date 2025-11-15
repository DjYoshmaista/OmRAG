"""
Tool implementations for Executor Service.
"""

from .base import Tool, ToolResult, ToolRegistry
from .file_ops import FileReadTool, FileWriteTool, FileListTool
from .code_exec import CodeExecuteTool, AnalyzeTool
from .web_tools import WebFetchTool, WebSearchTool


def create_tool_registry(config) -> ToolRegistry:
    """Create and populate tool registry."""
    registry = ToolRegistry()

    # Register file operation tools
    registry.register(FileReadTool(config))
    registry.register(FileWriteTool(config))
    registry.register(FileListTool(config))

    # Register code execution tools
    registry.register(CodeExecuteTool(config))
    registry.register(AnalyzeTool(config))

    # Register web tools
    registry.register(WebFetchTool(config))
    registry.register(WebSearchTool(config))

    return registry


__all__ = [
    'Tool',
    'ToolResult',
    'ToolRegistry',
    'create_tool_registry',
    'FileReadTool',
    'FileWriteTool',
    'FileListTool',
    'CodeExecuteTool',
    'AnalyzeTool',
    'WebFetchTool',
    'WebSearchTool',
]
