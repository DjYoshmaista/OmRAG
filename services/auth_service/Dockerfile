# Auth Service Dockerfile
# Optimized with shared base image

# Stage 1: Builder
FROM localhost/omrag-base-standard:latest as builder

WORKDIR /build

# Copy service-specific requirements only
COPY services/auth_service/requirements.txt /tmp/service-requirements.txt

# Install ONLY service-unique dependencies (base deps already in omrag-base-standard)
# Use --no-deps to prevent reinstalling base dependencies
RUN pip install --no-cache-dir --no-deps -r /tmp/service-requirements.txt

# Clean up unnecessary files from venv
RUN find /opt/venv -name "*.pyc" -delete && \
    find /opt/venv -name "*.pyo" -delete && \
    find /opt/venv -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true

# Stage 2: Runtime
FROM localhost/omrag-base-standard:latest

WORKDIR /app

# Copy enhanced virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Set environment variables
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH="${PYTHONPATH}:/app"

# Copy application code
COPY services/auth_service/config.py \
     services/auth_service/models.py \
     services/auth_service/password.py \
     services/auth_service/jwt_manager.py \
     services/auth_service/user_store.py \
     services/auth_service/main.py \
     ./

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
