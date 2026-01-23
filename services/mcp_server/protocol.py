"""
MCP Protocol Handler for OmRAG.

Implements the Model Context Protocol (MCP) specification using JSON-RPC 2.0
over stdio transport for integration with opencode and other MCP clients.

MCP Specification: https://spec.modelcontextprotocol.io/

Supported Methods:
- initialize: Handshake and capability negotiation
- tools/list: List available tools
- tools/call: Execute a tool
- resources/list: List available resources
- resources/read: Read a resource
- notifications/initialized: Client ready notification
"""

import asyncio
import json
import logging
import sys
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Union

from .config import config

logger = logging.getLogger(__name__)


# ============================================================================
# MCP Protocol Types
# ============================================================================


@dataclass
class MCPTool:
    """MCP Tool definition."""

    name: str
    description: str
    inputSchema: Dict[str, Any]


@dataclass
class MCPResource:
    """MCP Resource definition."""

    uri: str
    name: str
    description: Optional[str] = None
    mimeType: Optional[str] = None


@dataclass
class MCPPrompt:
    """MCP Prompt definition."""

    name: str
    description: Optional[str] = None
    arguments: Optional[List[Dict[str, Any]]] = None


@dataclass
class MCPCapabilities:
    """Server capabilities."""

    tools: Dict = field(default_factory=dict)
    resources: Dict = field(default_factory=dict)
    prompts: Dict = field(default_factory=dict)


@dataclass
class MCPServerInfo:
    """Server information."""

    name: str
    version: str


# ============================================================================
# JSON-RPC 2.0 Types
# ============================================================================


@dataclass
class JSONRPCRequest:
    """JSON-RPC 2.0 request."""

    method: str
    params: Optional[Dict[str, Any]] = None
    id: Optional[Union[str, int]] = None
    jsonrpc: str = "2.0"

    @classmethod
    def from_dict(cls, data: Dict) -> "JSONRPCRequest":
        return cls(
            method=data.get("method", ""),
            params=data.get("params"),
            id=data.get("id"),
            jsonrpc=data.get("jsonrpc", "2.0"),
        )


@dataclass
class JSONRPCResponse:
    """JSON-RPC 2.0 response."""

    id: Optional[Union[str, int]]
    result: Optional[Any] = None
    error: Optional[Dict[str, Any]] = None
    jsonrpc: str = "2.0"

    def to_dict(self) -> Dict:
        d = {"jsonrpc": self.jsonrpc, "id": self.id}
        if self.error:
            d["error"] = self.error
        else:
            d["result"] = self.result
        return d


class MCPError:
    """MCP error codes."""

    PARSE_ERROR = -32700
    INVALID_REQUEST = -32600
    METHOD_NOT_FOUND = -32601
    INVALID_PARAMS = -32602
    INTERNAL_ERROR = -32603


# ============================================================================
# MCP Protocol Handler
# ============================================================================


class MCPProtocolHandler:
    """
    MCP Protocol Handler.

    Handles JSON-RPC 2.0 messages over stdio for MCP communication.
    """

    def __init__(self):
        self.tools: Dict[str, MCPTool] = {}
        self.tool_handlers: Dict[str, Callable] = {}
        self.resources: Dict[str, MCPResource] = {}
        self.resource_handlers: Dict[str, Callable] = {}
        self.prompts: Dict[str, MCPPrompt] = {}
        self.initialized = False
        self._running = False

    def register_tool(
        self,
        name: str,
        description: str,
        input_schema: Dict[str, Any],
        handler: Callable,
    ):
        """Register a tool with its handler."""
        self.tools[name] = MCPTool(
            name=name,
            description=description,
            inputSchema=input_schema,
        )
        self.tool_handlers[name] = handler
        logger.debug(f"Registered tool: {name}")

    def register_resource(
        self,
        uri: str,
        name: str,
        description: Optional[str] = None,
        mime_type: Optional[str] = None,
        handler: Optional[Callable] = None,
    ):
        """Register a resource with its handler."""
        self.resources[uri] = MCPResource(
            uri=uri,
            name=name,
            description=description,
            mimeType=mime_type,
        )
        if handler:
            self.resource_handlers[uri] = handler
        logger.debug(f"Registered resource: {uri}")

    def register_prompt(
        self,
        name: str,
        description: Optional[str] = None,
        arguments: Optional[List[Dict[str, Any]]] = None,
    ):
        """Register a prompt template."""
        self.prompts[name] = MCPPrompt(
            name=name,
            description=description,
            arguments=arguments,
        )
        logger.debug(f"Registered prompt: {name}")

    async def handle_request(self, request: JSONRPCRequest) -> JSONRPCResponse:
        """Handle an incoming JSON-RPC request."""
        logger.debug(f"Handling request: {request.method}")

        try:
            if request.method == "initialize":
                return await self._handle_initialize(request)
            elif request.method == "notifications/initialized":
                return await self._handle_initialized(request)
            elif request.method == "tools/list":
                return await self._handle_tools_list(request)
            elif request.method == "tools/call":
                return await self._handle_tools_call(request)
            elif request.method == "resources/list":
                return await self._handle_resources_list(request)
            elif request.method == "resources/read":
                return await self._handle_resources_read(request)
            elif request.method == "prompts/list":
                return await self._handle_prompts_list(request)
            elif request.method == "prompts/get":
                return await self._handle_prompts_get(request)
            elif request.method == "ping":
                return JSONRPCResponse(id=request.id, result={})
            else:
                return JSONRPCResponse(
                    id=request.id,
                    error={
                        "code": MCPError.METHOD_NOT_FOUND,
                        "message": f"Method not found: {request.method}",
                    },
                )
        except Exception as e:
            logger.exception(f"Error handling request: {e}")
            return JSONRPCResponse(
                id=request.id,
                error={
                    "code": MCPError.INTERNAL_ERROR,
                    "message": str(e),
                },
            )

    async def _handle_initialize(self, request: JSONRPCRequest) -> JSONRPCResponse:
        """Handle initialize request - MCP handshake."""
        self.initialized = True

        result = {
            "protocolVersion": "2024-11-05",
            "capabilities": {
                "tools": {"listChanged": True},
                "resources": {"subscribe": False, "listChanged": True},
                "prompts": {"listChanged": True},
            },
            "serverInfo": {
                "name": config.name,
                "version": config.version,
            },
        }

        logger.info(f"MCP server initialized: {config.name} v{config.version}")
        return JSONRPCResponse(id=request.id, result=result)

    async def _handle_initialized(self, request: JSONRPCRequest) -> JSONRPCResponse:
        """Handle initialized notification from client."""
        logger.info("Client initialization complete")
        return JSONRPCResponse(id=request.id, result={})

    async def _handle_tools_list(self, request: JSONRPCRequest) -> JSONRPCResponse:
        """Handle tools/list request."""
        tools_list = [
            {
                "name": tool.name,
                "description": tool.description,
                "inputSchema": tool.inputSchema,
            }
            for tool in self.tools.values()
        ]

        return JSONRPCResponse(id=request.id, result={"tools": tools_list})

    async def _handle_tools_call(self, request: JSONRPCRequest) -> JSONRPCResponse:
        """Handle tools/call request."""
        params = request.params or {}
        tool_name = params.get("name")
        arguments = params.get("arguments", {})

        if not tool_name:
            return JSONRPCResponse(
                id=request.id,
                error={
                    "code": MCPError.INVALID_PARAMS,
                    "message": "Missing 'name' parameter",
                },
            )

        if tool_name not in self.tool_handlers:
            return JSONRPCResponse(
                id=request.id,
                error={
                    "code": MCPError.METHOD_NOT_FOUND,
                    "message": f"Tool not found: {tool_name}",
                },
            )

        try:
            handler = self.tool_handlers[tool_name]
            result = await handler(arguments)

            # MCP tools return content array
            if isinstance(result, str):
                content = [{"type": "text", "text": result}]
            elif isinstance(result, dict):
                content = [{"type": "text", "text": json.dumps(result, indent=2)}]
            elif isinstance(result, list):
                content = result
            else:
                content = [{"type": "text", "text": str(result)}]

            return JSONRPCResponse(
                id=request.id,
                result={"content": content, "isError": False},
            )
        except Exception as e:
            logger.exception(f"Tool execution error: {e}")
            return JSONRPCResponse(
                id=request.id,
                result={
                    "content": [{"type": "text", "text": f"Error: {str(e)}"}],
                    "isError": True,
                },
            )

    async def _handle_resources_list(self, request: JSONRPCRequest) -> JSONRPCResponse:
        """Handle resources/list request."""
        resources_list = [
            {
                "uri": resource.uri,
                "name": resource.name,
                "description": resource.description,
                "mimeType": resource.mimeType,
            }
            for resource in self.resources.values()
        ]

        return JSONRPCResponse(id=request.id, result={"resources": resources_list})

    async def _handle_resources_read(self, request: JSONRPCRequest) -> JSONRPCResponse:
        """Handle resources/read request."""
        params = request.params or {}
        uri = params.get("uri")

        if not uri:
            return JSONRPCResponse(
                id=request.id,
                error={
                    "code": MCPError.INVALID_PARAMS,
                    "message": "Missing 'uri' parameter",
                },
            )

        if uri not in self.resource_handlers:
            return JSONRPCResponse(
                id=request.id,
                error={
                    "code": MCPError.METHOD_NOT_FOUND,
                    "message": f"Resource not found: {uri}",
                },
            )

        try:
            handler = self.resource_handlers[uri]
            content = await handler(uri)

            return JSONRPCResponse(
                id=request.id,
                result={
                    "contents": [
                        {
                            "uri": uri,
                            "mimeType": self.resources[uri].mimeType or "text/plain",
                            "text": content
                            if isinstance(content, str)
                            else json.dumps(content),
                        }
                    ]
                },
            )
        except Exception as e:
            logger.exception(f"Resource read error: {e}")
            return JSONRPCResponse(
                id=request.id,
                error={
                    "code": MCPError.INTERNAL_ERROR,
                    "message": str(e),
                },
            )

    async def _handle_prompts_list(self, request: JSONRPCRequest) -> JSONRPCResponse:
        """Handle prompts/list request."""
        prompts_list = [
            {
                "name": prompt.name,
                "description": prompt.description,
                "arguments": prompt.arguments,
            }
            for prompt in self.prompts.values()
        ]

        return JSONRPCResponse(id=request.id, result={"prompts": prompts_list})

    async def _handle_prompts_get(self, request: JSONRPCRequest) -> JSONRPCResponse:
        """Handle prompts/get request."""
        params = request.params or {}
        prompt_name = params.get("name")

        if not prompt_name or prompt_name not in self.prompts:
            return JSONRPCResponse(
                id=request.id,
                error={
                    "code": MCPError.METHOD_NOT_FOUND,
                    "message": f"Prompt not found: {prompt_name}",
                },
            )

        prompt = self.prompts[prompt_name]
        return JSONRPCResponse(
            id=request.id,
            result={
                "description": prompt.description,
                "messages": [],  # Prompts can define messages
            },
        )

    async def run_stdio(self):
        """Run the MCP server using stdio transport."""
        self._running = True
        logger.info("Starting MCP server on stdio")

        # Read from stdin, write to stdout
        reader = asyncio.StreamReader()
        protocol = asyncio.StreamReaderProtocol(reader)
        await asyncio.get_event_loop().connect_read_pipe(lambda: protocol, sys.stdin)

        (
            writer_transport,
            writer_protocol,
        ) = await asyncio.get_event_loop().connect_write_pipe(
            asyncio.streams.FlowControlMixin, sys.stdout
        )
        writer = asyncio.StreamWriter(
            writer_transport, writer_protocol, None, asyncio.get_event_loop()
        )

        try:
            while self._running:
                line = await reader.readline()
                if not line:
                    break

                try:
                    data = json.loads(line.decode("utf-8"))
                    request = JSONRPCRequest.from_dict(data)
                    response = await self.handle_request(request)

                    if request.id is not None:  # Don't respond to notifications
                        response_json = json.dumps(response.to_dict()) + "\n"
                        writer.write(response_json.encode("utf-8"))
                        await writer.drain()

                except json.JSONDecodeError as e:
                    logger.error(f"Invalid JSON: {e}")
                    error_response = JSONRPCResponse(
                        id=None,
                        error={
                            "code": MCPError.PARSE_ERROR,
                            "message": f"Parse error: {e}",
                        },
                    )
                    writer.write(
                        (json.dumps(error_response.to_dict()) + "\n").encode("utf-8")
                    )
                    await writer.drain()

        except asyncio.CancelledError:
            logger.info("MCP server cancelled")
        except Exception as e:
            logger.exception(f"MCP server error: {e}")
        finally:
            self._running = False
            logger.info("MCP server stopped")

    def stop(self):
        """Stop the MCP server."""
        self._running = False
