# OmRAG MCP Server

**Model Context Protocol (MCP) server for integrating OmRAG with AI assistants like opencode.**

## Overview

The OmRAG MCP Server exposes OmRAG's RAG (Retrieval-Augmented Generation) capabilities through the Model Context Protocol, enabling AI assistants to:

- **Search** the knowledge base using semantic similarity
- **Ingest** new documents into the knowledge base
- **Recall** memories from episodic and semantic memory systems
- **Generate** execution plans using the Meta-Planner

## Quick Start

### With opencode

Add to your `~/.config/opencode/config.json`:

```json
{
  "mcpServers": {
    "omrag": {
      "command": "docker",
      "args": [
        "run", "--rm", "-i",
        "--network", "orag-network",
        "orag-mcp-server"
      ],
      "env": {
        "OMRAG_AUTH_TOKEN": "${OMRAG_AUTH_TOKEN}"
      }
    }
  }
}
```

Or for local development:

```json
{
  "mcpServers": {
    "omrag": {
      "command": "python",
      "args": ["-m", "mcp_server.main"],
      "cwd": "/path/to/OmRAG/services",
      "env": {
        "OMRAG_KB_SERVICE_URL": "http://localhost:8016",
        "OMRAG_EPISODIC_SERVICE_URL": "http://localhost:8004",
        "OMRAG_SEMANTIC_SERVICE_URL": "http://localhost:8005",
        "OMRAG_PLANNER_SERVICE_URL": "http://localhost:8010",
        "OMRAG_AUTH_TOKEN": "${OMRAG_AUTH_TOKEN}"
      }
    }
  }
}
```

### Docker Build

```bash
# Build the MCP server image
docker build -t orag-mcp-server -f services/mcp_server/Dockerfile .

# Test it (requires OmRAG services running)
echo '{"jsonrpc":"2.0","method":"initialize","id":1}' | \
  docker run --rm -i --network orag-network orag-mcp-server
```

### Local Development

```bash
cd services
pip install -r mcp_server/requirements.txt

# Set environment variables
export OMRAG_KB_SERVICE_URL=http://localhost:8016
export OMRAG_EPISODIC_SERVICE_URL=http://localhost:8004
export OMRAG_SEMANTIC_SERVICE_URL=http://localhost:8005
export OMRAG_PLANNER_SERVICE_URL=http://localhost:8010

# Run the server
python -m mcp_server.main
```

---

## Available Tools

### rag_search

Search the OmRAG knowledge base using semantic similarity.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| query | string | Yes | Search query text |
| collection | string | No | Collection/namespace to search |
| top_k | integer | No | Number of results (default: 5, max: 20) |
| min_score | number | No | Minimum similarity (default: 0.5) |

**Example:**
```json
{
  "name": "rag_search",
  "arguments": {
    "query": "How do I configure authentication?",
    "collection": "documentation",
    "top_k": 5
  }
}
```

### rag_ingest

Add a document to the knowledge base for semantic search.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| title | string | Yes | Document title |
| content | string | Yes | Full document content |
| collection | string | No | Collection/namespace |
| chunking_strategy | string | No | semantic, fixed_size, sliding_window, recursive |
| chunk_size | integer | No | Chunk size in characters (default: 512) |
| metadata | object | No | Additional metadata |

**Example:**
```json
{
  "name": "rag_ingest",
  "arguments": {
    "title": "API Reference",
    "content": "This document describes the API endpoints...",
    "collection": "documentation",
    "chunking_strategy": "semantic"
  }
}
```

### memory_recall

Retrieve relevant memories from OmRAG's cognitive memory system.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| query | string | Yes | What to search for |
| memory_type | string | No | episodic, semantic, or both (default: both) |
| top_k | integer | No | Results per memory type (default: 5) |
| min_similarity | number | No | Minimum similarity (default: 0.5) |

**Example:**
```json
{
  "name": "memory_recall",
  "arguments": {
    "query": "authentication implementation patterns",
    "memory_type": "both",
    "top_k": 5
  }
}
```

### plan_generate

Generate an execution plan using OmRAG's Meta-Planner.

**Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| problem | string | Yes | Problem description |
| context | object | No | Additional context |
| use_memory | boolean | No | Use memory retrieval (default: true) |

**Example:**
```json
{
  "name": "plan_generate",
  "arguments": {
    "problem": "Implement user authentication with OAuth2",
    "context": {
      "language": "Python",
      "framework": "FastAPI"
    },
    "use_memory": true
  }
}
```

---

## Available Resources

### omrag://knowledge-base/documents

List all documents in the knowledge base.

### omrag://knowledge-base/collections

List document collections/namespaces.

### omrag://knowledge-base/status

Get knowledge base service health status.

---

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MCP_SERVER_NAME` | Server name | `omrag` |
| `MCP_SERVER_VERSION` | Server version | `1.0.0` |
| `MCP_LOG_LEVEL` | Logging level | `INFO` |
| `OMRAG_AUTH_TOKEN` | Auth token for OmRAG services | - |
| `OMRAG_KB_SERVICE_URL` | Knowledge Base URL | `http://localhost:8016` |
| `OMRAG_EPISODIC_SERVICE_URL` | Episodic Memory URL | `http://localhost:8004` |
| `OMRAG_SEMANTIC_SERVICE_URL` | Semantic Memory URL | `http://localhost:8005` |
| `OMRAG_PLANNER_SERVICE_URL` | Meta-Planner URL | `http://localhost:8010` |
| `OMRAG_EMBEDDING_SERVICE_URL` | Embedding URL | `http://localhost:8002` |
| `MCP_REQUEST_TIMEOUT` | HTTP request timeout (seconds) | `30.0` |
| `MCP_DEFAULT_TOP_K` | Default search results | `5` |
| `MCP_DEFAULT_MIN_SCORE` | Default min similarity | `0.5` |

---

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                      opencode / Claude                        │
│                    (MCP Client)                               │
└──────────────────────────────────┬───────────────────────────┘
                                   │ JSON-RPC 2.0 / stdio
                                   ▼
┌──────────────────────────────────────────────────────────────┐
│                    OmRAG MCP Server                           │
│  ┌────────────────────────────────────────────────────────┐  │
│  │              MCPProtocolHandler                         │  │
│  │  • initialize, tools/list, tools/call                  │  │
│  │  • resources/list, resources/read                      │  │
│  │  • prompts/list, prompts/get                           │  │
│  └────────────────────────────────────────────────────────┘  │
│                              │                                │
│  ┌───────────────────────────┼───────────────────────────┐   │
│  │                    Tools                               │   │
│  │  • rag_search      • memory_recall                     │   │
│  │  • rag_ingest      • plan_generate                     │   │
│  └───────────────────────────┬───────────────────────────┘   │
│                              │                                │
│  ┌───────────────────────────┼───────────────────────────┐   │
│  │               OmRAGClient (HTTP)                       │   │
│  └───────────────────────────┬───────────────────────────┘   │
└──────────────────────────────┼───────────────────────────────┘
                               │ HTTP/REST
                               ▼
┌──────────────────────────────────────────────────────────────┐
│                     OmRAG Services                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │ Knowledge    │  │ Episodic     │  │ Semantic     │       │
│  │ Base (8016)  │  │ Memory(8004) │  │ Memory(8005) │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐       │
│  │ Meta-Planner │  │ Embedding    │  │ Vector Store │       │
│  │ (8010)       │  │ (8002)       │  │ (8001)       │       │
│  └──────────────┘  └──────────────┘  └──────────────┘       │
└──────────────────────────────────────────────────────────────┘
```

---

## Testing

### Unit Tests

```bash
cd services
pytest mcp_server/tests/ -v
```

### Integration Test with MCP

```bash
# Start OmRAG services
docker-compose up -d

# Test MCP handshake
echo '{"jsonrpc":"2.0","method":"initialize","id":1,"params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0.0"}}}' | \
  python -m mcp_server.main

# Test tools/list
echo '{"jsonrpc":"2.0","method":"tools/list","id":2}' | \
  python -m mcp_server.main

# Test a tool call
echo '{"jsonrpc":"2.0","method":"tools/call","id":3,"params":{"name":"rag_search","arguments":{"query":"authentication"}}}' | \
  python -m mcp_server.main
```

---

## Troubleshooting

### Connection Errors

If you see connection errors:

1. Ensure OmRAG services are running: `docker-compose ps`
2. Check service URLs match your environment
3. Verify network connectivity: `curl http://localhost:8016/health`

### Authentication Errors

If you see 401 errors:

1. Set `OMRAG_AUTH_TOKEN` with a valid token
2. Get a token from the Auth Service: `POST /api/v1/auth/login`

### Timeout Errors

If requests are timing out:

1. Increase `MCP_REQUEST_TIMEOUT`
2. Check if OmRAG services are overloaded
3. Check Prometheus metrics for service health

---

## Development

### Project Structure

```
services/mcp_server/
├── __init__.py          # Package init
├── main.py              # Entry point
├── config.py            # Configuration
├── protocol.py          # MCP protocol handler
├── client.py            # OmRAG HTTP client
├── tools/
│   ├── __init__.py
│   ├── rag_search.py    # Search tool
│   ├── rag_ingest.py    # Ingest tool
│   ├── memory_recall.py # Memory tool
│   └── plan_generate.py # Planning tool
├── resources/
│   ├── __init__.py
│   └── knowledge_base.py
├── tests/
│   └── ...
├── Dockerfile
├── requirements.txt
└── README.md
```

### Adding New Tools

1. Create a new file in `tools/` with the tool class
2. Define `TOOL_DEFINITION` with MCP schema
3. Implement `execute()` method
4. Export from `tools/__init__.py`
5. Register in `main.py`

---

## Version History

- **1.0.0** (2026-01): Initial release
  - rag_search, rag_ingest, memory_recall, plan_generate tools
  - Knowledge base resources
  - Docker and local deployment support

---

## License

Part of the Omega-RAG (O-RAG) project.
