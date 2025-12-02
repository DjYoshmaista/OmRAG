# Auth Service Dockerfile
# Multi-stage build for production deployment

# Stage 1: Builder
FROM python:3.13-slim as builder

WORKDIR /build

# Install build dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY services/auth_service/requirements.txt ./service_requirements.txt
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
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH="${PYTHONPATH}:/app"

# Copy application code
COPY services/auth_service/config.py services/auth_service/models.py services/auth_service/password.py services/auth_service/jwt_manager.py services/auth_service/user_store.py services/auth_service/main.py ./

# Copy shared code
COPY shared /app/shared

# Create non-root user
RUN useradd -m -u 1000 authuser && \
    chown -R authuser:authuser /app

USER authuser

# Expose port
EXPOSE 8013

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8013/health', timeout=5.0)" || exit 1

# Run service
CMD ["python", "-m", "main"]
