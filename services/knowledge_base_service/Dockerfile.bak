# Knowledge Base Service Dockerfile
# Python 3.12 multi-stage build

# ============================================================================
# Stage 1: Builder
# ============================================================================
FROM python:3.12-slim as builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY services/knowledge_base_service/requirements.txt service_requirements.txt

# Create virtual environment and install dependencies
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r service_requirements.txt

# ============================================================================
# Stage 2: Runtime
# ============================================================================
FROM python:3.12-slim

WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Set Python path
ENV PYTHONPATH=/app
ENV PATH="/opt/venv/bin:$PATH"

# Copy service code (individual files to /app root)
COPY services/knowledge_base_service/chunking.py services/knowledge_base_service/conf.py services/knowledge_base_service/kb_manager.py services/knowledge_base_service/main.py services/knowledge_base_service/metrics.py services/knowledge_base_service/mock_clients.py services/knowledge_base_service/models.py ./

# Copy shared utilities
COPY shared/utils/python /app/shared/utils/python

# Create non-root user
RUN useradd -m -u 1000 kbuser && \
    chown -R kbuser:kbuser /app

USER kbuser

# Expose port
EXPOSE 8016

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8016/health', timeout=5.0)" || exit 1

# Run service
CMD ["python", "-m", "main"]
