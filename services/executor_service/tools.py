"""
Tool Registry and Factory

Creates and configures the tool registry with all available tools.
"""

from .tools.base import ToolRegistry
from .tools.file_ops import FileReadTool, FileWriteTool, FileListTool
from .tools.code_exec import CodeExecuteTool, AnalyzeTool
from .tools.web_tools import WebFetchTool, WebSearchTool
from .config import ServiceConfig


def create_tool_registry(config: ServiceConfig) -> ToolRegistry:
    """Create and configure the tool registry."""
    registry = ToolRegistry()
    
    # Register file operation tools
    if config.tool.enable_file_operations:
        registry.register(FileReadTool(config))
        registry.register(FileWriteTool(config))
        registry.register(FileListTool(config))
    
    # Register code execution tools
    if config.tool.enable_code_execution:
        registry.register(CodeExecuteTool(config))
        registry.register(AnalyzeTool(config))
    
    # Register web tools
    if config.tool.enable_web_fetch:
        registry.register(WebFetchTool(config))
    
    if config.tool.enable_web_search:
        registry.register(WebSearchTool(config))
    
    return registry