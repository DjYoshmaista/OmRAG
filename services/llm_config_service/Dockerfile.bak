# LLM Config Service Dockerfile
# Port: 8014
# ✓ FUNCTIONAL

FROM python:3.12-slim as builder

WORKDIR /app

# Install system dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY services/llm_config_service/requirements.txt ./service_requirements.txt
COPY shared/utils/python/requirements.txt ./shared_requirements.txt

# Create virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
    RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r shared_requirements.txt && \
    pip install --no-cache-dir -r service_requirements.txt

# Runtime
FROM python:3.12-slim

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Set environment variables
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONPATH="/app:${PYTHONPATH}" \
    \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

# Copy application code
COPY services/llm_config_service/mock_clients.py services/llm_config_service/metrics.py services/llm_config_service/llm_manager.py services/llm_config_service/conf.py services/llm_config_service/main.py services/llm_config_service/models.py ./ 

# Create non-root user
RUN useradd -m -u 1000 llmconfiguser && \
    chown -R llmconfiguser:llmconfiguser /app

USER llmconfiguser

# Expose port
EXPOSE 8014

# Copy shared utilities
COPY shared/utils/python /app/shared/utils/python

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8014/health', timeout=5.0)" || exit 1

# Run the service
CMD ["python", "-m", "main"]
