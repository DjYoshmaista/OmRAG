# OmRAG MCP Server Dockerfile
#
# This Dockerfile builds the MCP server for integration with opencode
# and other MCP-compatible AI assistants.
#
# Build:
#   docker build -t orag-mcp-server -f services/mcp_server/Dockerfile .
#
# Run (stdio mode for MCP):
#   docker run --rm -i --network orag-network orag-mcp-server
#
# Run with custom config:
#   docker run --rm -i --network orag-network \
#     -e OMRAG_AUTH_TOKEN="your-token" \
#     -e OMRAG_KB_SERVICE_URL="http://knowledge-base-service:8016" \
#     orag-mcp-server

FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY services/mcp_server/requirements.txt ./requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the MCP server package
COPY services/mcp_server/ ./mcp_server/

# Set Python path
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Default environment variables
ENV MCP_SERVER_NAME=omrag
ENV MCP_SERVER_VERSION=1.0.0
ENV MCP_LOG_LEVEL=INFO

# Service URLs (use docker network hostnames when running in docker-compose)
ENV OMRAG_KB_SERVICE_URL=http://knowledge-base-service:8016
ENV OMRAG_EPISODIC_SERVICE_URL=http://episodic-memory-service:8004
ENV OMRAG_SEMANTIC_SERVICE_URL=http://semantic-memory-service:8005
ENV OMRAG_PLANNER_SERVICE_URL=http://meta-planner-service:8010
ENV OMRAG_EMBEDDING_SERVICE_URL=http://embedding-service:8002
ENV OMRAG_AUTH_SERVICE_URL=http://auth-service:8013

# Health check (MCP servers don't have HTTP endpoints, so we just check the process)
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD pgrep -f "python.*mcp_server" || exit 1

# Run the MCP server
ENTRYPOINT ["python", "-m", "mcp_server.main"]
