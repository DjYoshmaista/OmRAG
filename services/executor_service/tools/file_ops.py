"""
File Operations Tool

Handles file reading and writing operations.
"""

import os
from pathlib import Path
from typing import Dict, Any
from .base import Tool, ToolResult


class FileReadTool(Tool):
    """Read file contents."""

    @property
    def name(self) -> str:
        return "file_read"

    @property
    def description(self) -> str:
        return "Read contents of a file"

    @property
    def enabled(self) -> bool:
        return self.config.tool.enable_file_operations

    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """Validate parameters."""
        if "path" not in parameters:
            return False

        path = Path(parameters["path"]).resolve()

        # Check if path is in allowed read paths
        for allowed_path in self.config.tool.allowed_read_paths:
            if str(path).startswith(allowed_path):
                return True

        return False

    async def execute(self, parameters: Dict[str, Any]) -> ToolResult:
        """Execute file read."""
        if not self.validate_parameters(parameters):
            return ToolResult(
                success=False,
                output=None,
                error="Invalid path or path not in allowed read paths"
            )

        path = Path(parameters["path"])

        try:
            # Check file size
            file_size_mb = path.stat().st_size / (1024 * 1024)
            if file_size_mb > self.config.tool.max_file_size_mb:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"File too large: {file_size_mb:.2f}MB (max: {self.config.tool.max_file_size_mb}MB)"
                )

            # Read file
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()

            self.logger.info(
                "file_read_success",
                path=str(path),
                size_bytes=len(content)
            )

            return ToolResult(
                success=True,
                output=content,
                metadata={
                    "path": str(path),
                    "size_bytes": len(content)
                }
            )

        except FileNotFoundError:
            return ToolResult(
                success=False,
                output=None,
                error=f"File not found: {path}"
            )
        except PermissionError:
            return ToolResult(
                success=False,
                output=None,
                error=f"Permission denied: {path}"
            )
        except Exception as e:
            self.logger.error("file_read_error", path=str(path), error=str(e))
            return ToolResult(
                success=False,
                output=None,
                error=f"Error reading file: {str(e)}"
            )


class FileWriteTool(Tool):
    """Write content to a file."""

    @property
    def name(self) -> str:
        return "file_write"

    @property
    def description(self) -> str:
        return "Write content to a file"

    @property
    def enabled(self) -> bool:
        return self.config.tool.enable_file_operations

    def validate_parameters(self, parameters: Dict[str, Any]) -> bool:
        """Validate parameters."""
        if "path" not in parameters or "content" not in parameters:
            return False

        path = Path(parameters["path"]).resolve()

        # Check if path is in allowed write paths
        for allowed_path in self.config.tool.allowed_write_paths:
            if str(path).startswith(allowed_path):
                return True

        return False

    async def execute(self, parameters: Dict[str, Any]) -> ToolResult:
        """Execute file write."""
        if not self.validate_parameters(parameters):
            return ToolResult(
                success=False,
                output=None,
                error="Invalid path or path not in allowed write paths"
            )

        path = Path(parameters["path"])
        content = parameters["content"]
        mode = parameters.get("mode", "w")  # 'w' or 'a'

        try:
            # Create parent directories if needed
            path.parent.mkdir(parents=True, exist_ok=True)

            # Check content size
            content_size_mb = len(content.encode('utf-8')) / (1024 * 1024)
            if content_size_mb > self.config.tool.max_file_size_mb:
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Content too large: {content_size_mb:.2f}MB (max: {self.config.tool.max_file_size_mb}MB)"
                )

            # Write file
            with open(path, mode, encoding='utf-8') as f:
                f.write(content)

            self.logger.info(
                "file_write_success",
                path=str(path),
                size_bytes=len(content),
                mode=mode
            )

            return ToolResult(
                success=True,
                output=str(path),
                metadata={
                    "path": str(path),
                    "size_bytes": len(content),
                    "mode": mode
                }
            )

        except PermissionError:
            return ToolResult(
                success=False,
                output=None,
                error=f"Permission denied: {path}"
            )
        except Exception as e:
            self.logger.error("file_write_error", path=str(path), error=str(e))
            return ToolResult(
                success=False,
                output=None,
                error=f"Error writing file: {str(e)}"
            )


class FileListTool(Tool):
    """List files in a directory."""

    @property
    def name(self) -> str:
        return "file_list"

    @property
    def description(self) -> str:
        return "List files in a directory"

    @property
    def enabled(self) -> bool:
        return self.config.tool.enable_file_operations

    async def execute(self, parameters: Dict[str, Any]) -> ToolResult:
        """Execute directory listing."""
        path = Path(parameters.get("path", "/tmp"))

        try:
            if not path.is_dir():
                return ToolResult(
                    success=False,
                    output=None,
                    error=f"Not a directory: {path}"
                )

            files = []
            for item in path.iterdir():
                files.append({
                    "name": item.name,
                    "type": "directory" if item.is_dir() else "file",
                    "size": item.stat().st_size if item.is_file() else 0
                })

            self.logger.info(
                "file_list_success",
                path=str(path),
                count=len(files)
            )

            return ToolResult(
                success=True,
                output=files,
                metadata={
                    "path": str(path),
                    "count": len(files)
                }
            )

        except PermissionError:
            return ToolResult(
                success=False,
                output=None,
                error=f"Permission denied: {path}"
            )
        except Exception as e:
            self.logger.error("file_list_error", path=str(path), error=str(e))
            return ToolResult(
                success=False,
                output=None,
                error=f"Error listing directory: {str(e)}"
            )
