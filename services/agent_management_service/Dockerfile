# Agent Management Service Dockerfile
# Multi-stage build for Python 3.12

# Builder stage
FROM python:3.12-slim as builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY services/agent_management_service/requirements.txt .

# Create virtual environment and install dependencies
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Runtime stage
FROM python:3.12-slim

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Set PATH to use virtual environment
ENV PATH="/opt/venv/bin:$PATH"
ENV PYTHONPATH="/app:$PYTHONPATH"
ENV PYTHONUNBUFFERED=1

# Copy application code (individual files to /app root)
COPY services/agent_management_service/agent_manager.py services/agent_management_service/conf.py services/agent_management_service/main.py services/agent_management_service/metrics.py services/agent_management_service/mock_clients.py services/agent_management_service/models.py ./

# Copy shared utilities
COPY shared/utils/python /app/shared/utils/python

# Create non-root user
RUN useradd -m -u 1000 agentuser && \
    chown -R agentuser:agentuser /app

USER agentuser

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8017/health', timeout=5)" || exit 1

# Expose port
EXPOSE 8017

# Run the service
CMD ["python", "-m", "main"]
