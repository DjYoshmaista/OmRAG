# Meta-Planner Service Dockerfile
# Multi-stage build for production deployment

# Stage 1: Builder
FROM python:3.13-slim as builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    rustup \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY services/meta_planner_service/requirements.txt ./service_requirements.txt
COPY shared/utils/python/requirements.txt ./shared_requirements.txt

# Create virtual environment and install dependencies
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
    RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r shared_requirements.txt && \
    pip install --no-cache-dir -r service_requirements.txt

# Stage 2: Runtime
FROM python:3.13-slim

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
COPY services/meta_planner_service/config.py services/meta_planner_service/planner.py services/meta_planner_service/main.py ./

# Copy shared schemas (Protocol Buffers)
COPY --from=builder /build /build
RUN mkdir -p /app/shared/schemas/python
# Note: In production, mount shared schemas as volume or copy from shared location

# Create non-root user
RUN useradd -m -u 1000 metaplanner && \
    chown -R metaplanner:metaplanner /app

USER metaplanner

# Expose port
EXPOSE 8010

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8010/health', timeout=5.0)" || exit 1

# Run service
CMD ["python", "-m", "main"]
