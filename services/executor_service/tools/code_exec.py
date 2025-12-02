"""
Code Execution Tool

Executes code in a sandboxed environment (Python only for safety).
"""

import sys
import io
import traceback
from typing import Dict, Any
from contextlib import redirect_stdout, redirect_stderr
import asyncio
from .base import Tool, ToolResult


class CodeExecuteTool(Tool):
    """Execute Python code in a sandboxed environment."""

    @property
    def name(self) -> str:
        return "code_execute"

    @property
    def description(self) -> str:
        return "Execute Python code (sandboxed)"

    @property
    def enabled(self) -> bool:
        return self.config.tool.enable_code_execution

    async def execute(self, parameters: Dict[str, Any]) -> ToolResult:
        """Execute Python code."""
        code = parameters.get("code", "")
        language = parameters.get("language", "python")

        if language != "python":
            return ToolResult(
                success=False,
                output=None,
                error=f"Unsupported language: {language}. Only Python is supported."
            )

        if not code:
            return ToolResult(
                success=False,
                output=None,
                error="No code provided"
            )

        try:
            # Execute with timeout
            result = await asyncio.wait_for(
                self._execute_python(code),
                timeout=self.config.tool.code_timeout
            )

            return result

        except asyncio.TimeoutError:
            return ToolResult(
                success=False,
                output=None,
                error=f"Code execution timed out after {self.config.tool.code_timeout}s"
            )
        except Exception as e:
            self.logger.error("code_execution_error", error=str(e))
            return ToolResult(
                success=False,
                output=None,
                error=f"Execution error: {str(e)}"
            )

    async def _execute_python(self, code: str) -> ToolResult:
        """Execute Python code with output capture."""

        # Capture stdout and stderr
        stdout_buffer = io.StringIO()
        stderr_buffer = io.StringIO()

        # Restricted globals (no dangerous imports)
        restricted_globals = {
            '__builtins__': {
                'print': print,
                'len': len,
                'range': range,
                'str': str,
                'int': int,
                'float': float,
                'bool': bool,
                'list': list,
                'dict': dict,
                'set': set,
                'tuple': tuple,
                'enumerate': enumerate,
                'zip': zip,
                'map': map,
                'filter': filter,
                'sum': sum,
                'min': min,
                'max': max,
                'abs': abs,
                'round': round,
                'sorted': sorted,
                # Explicitly exclude dangerous functions
                'open': None,  # No file access
                'exec': None,  # No exec
                'eval': None,  # No eval
                'compile': None,  # No compile
                '__import__': None,  # No imports
                'input': None,  # No user input
                'help': None,  # No help
                'exit': None,  # No exit
                'quit': None,  # No quit
            }
        }

        try:
            with redirect_stdout(stdout_buffer), redirect_stderr(stderr_buffer):
                # Execute code
                exec(code, restricted_globals)

            stdout = stdout_buffer.getvalue()
            stderr = stderr_buffer.getvalue()

            self.logger.info(
                "code_execution_success",
                stdout_length=len(stdout),
                stderr_length=len(stderr)
            )

            return ToolResult(
                success=True,
                output={
                    "stdout": stdout,
                    "stderr": stderr,
                    "return_value": None
                },
                metadata={
                    "language": "python",
                    "stdout_length": len(stdout),
                    "stderr_length": len(stderr)
                }
            )

        except (SyntaxError, IndentationError) as e:
            # Handle syntax errors separately for better error messages
            error_msg = f"{type(e).__name__}: {str(e)}"
            if hasattr(e, 'lineno'):
                error_msg += f" at line {e.lineno}"
            if hasattr(e, 'offset'):
                error_msg += f", column {e.offset}"

            self.logger.warning(
                "code_syntax_error",
                error=str(e),
                error_type=type(e).__name__,
                line=getattr(e, 'lineno', None),
                offset=getattr(e, 'offset', None)
            )

            return ToolResult(
                success=False,
                output={
                    "stdout": stdout_buffer.getvalue(),
                    "stderr": stderr_buffer.getvalue(),
                    "error": error_msg,
                    "error_type": "SyntaxError"
                },
                error=error_msg
            )

        except Exception as e:
            # Capture exception details
            error_traceback = traceback.format_exc()

            self.logger.warning(
                "code_execution_exception",
                error=str(e),
                traceback=error_traceback
            )

            return ToolResult(
                success=False,
                output={
                    "stdout": stdout_buffer.getvalue(),
                    "stderr": stderr_buffer.getvalue(),
                    "error": str(e),
                    "traceback": error_traceback
                },
                error=f"Execution failed: {str(e)}"
            )


class AnalyzeTool(Tool):
    """Analyze and provide insights on data or text."""

    @property
    def name(self) -> str:
        return "analyze"

    @property
    def description(self) -> str:
        return "Analyze and provide insights on data or text"

    async def execute(self, parameters: Dict[str, Any]) -> ToolResult:
        """Execute analysis."""
        data = parameters.get("data", "")
        analysis_type = parameters.get("type", "general")

        if not data:
            return ToolResult(
                success=False,
                output=None,
                error="No data provided for analysis"
            )

        try:
            # Simple analysis based on type
            if analysis_type == "text":
                result = self._analyze_text(data)
            elif analysis_type == "numbers":
                result = self._analyze_numbers(data)
            else:
                result = self._analyze_general(data)

            return ToolResult(
                success=True,
                output=result,
                metadata={"analysis_type": analysis_type}
            )

        except Exception as e:
            return ToolResult(
                success=False,
                output=None,
                error=f"Analysis failed: {str(e)}"
            )

    def _analyze_text(self, text: str) -> Dict[str, Any]:
        """Analyze text data."""
        words = text.split()
        return {
            "character_count": len(text),
            "word_count": len(words),
            "line_count": text.count('\n') + 1,
            "average_word_length": sum(len(w) for w in words) / len(words) if words else 0,
            "unique_words": len(set(words))
        }

    def _analyze_numbers(self, data: str) -> Dict[str, Any]:
        """Analyze numeric data."""
        try:
            numbers = [float(x.strip()) for x in data.split(',')]
            return {
                "count": len(numbers),
                "sum": sum(numbers),
                "average": sum(numbers) / len(numbers) if numbers else 0,
                "min": min(numbers) if numbers else None,
                "max": max(numbers) if numbers else None
            }
        except ValueError:
            return {"error": "Could not parse numbers"}

    def _analyze_general(self, data: str) -> Dict[str, Any]:
        """General analysis."""
        return {
            "data_type": type(data).__name__,
            "length": len(str(data)),
            "preview": str(data)[:100]
        }
