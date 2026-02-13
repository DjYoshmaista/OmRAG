# Consolidation Service Dockerfile
# Multi-stage build for efficient image size

FROM python:3.13-slim as builder

# Install build dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Create virtual environment
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy requirements and install dependencies
COPY shared/utils/python/requirements.txt /tmp/shared_requirements.txt
COPY services/consolidation_service/requirements.txt /tmp/service_requirements.txt
RUN pip install --no-cache-dir -r /tmp/shared_requirements.txt && \
    pip install --no-cache-dir -r /tmp/service_requirements.txt

# Final stage
FROM python:3.13-slim

# Install runtime dependencies
RUN apt-get update && apt-get install -y \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Copy virtual environment from builder
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Set working directory
WORKDIR /app

# Copy application code
COPY services/consolidation_service/config.py /app/
COPY services/consolidation_service/consolidator.py /app/
COPY services/consolidation_service/tasks.py /app/
COPY services/consolidation_service/main.py /app/

# Create directories for models and logs
RUN mkdir -p /app/logs

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV CONSOLIDATION_HOST=0.0.0.0
ENV CONSOLIDATION_PORT=8008

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8008/health')" || exit 1

# Expose port
EXPOSE 8008

# Default command (HTTP service)
CMD ["python", "main.py"]
