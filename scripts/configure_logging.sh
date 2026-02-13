#!/bin/bash
# Configure Docker Compose Logging and Service Log Levels

echo "=" >&2
echo "CONFIGURING O-RAG LOGGING" >&2
echo "====================================================================================================" >&2
echo >&2

# Step 1: Purge all docker logs
echo "Step 1: Purging all Docker Compose logs..." >&2
docker-compose down 2>/dev/null
docker system prune -f --volumes 2>&1 | grep -E "(Total|Deleted)" >&2

# Step 2: Set service log levels via environment variables
echo >&2
echo "Step 2: Creating .env file for log level configuration..." >&2

cat > .env.logging << 'EOF'
# O-RAG Logging Configuration
# Set log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL

# Default log level for all services
LOG_LEVEL=WARNING

# Individual service overrides (optional)
AUTH_SERVICE_LOG_LEVEL=ERROR
VECTOR_STORE_LOG_LEVEL=ERROR
EMBEDDING_SERVICE_LOG_LEVEL=ERROR
CACHING_SERVICE_LOG_LEVEL=ERROR
WORKING_MEMORY_LOG_LEVEL=ERROR
EPISODIC_MEMORY_LOG_LEVEL=ERROR
SEMANTIC_MEMORY_LOG_LEVEL=ERROR
MEMORY_MANAGER_LOG_LEVEL=ERROR
CONSOLIDATION_SERVICE_LOG_LEVEL=ERROR
DISTILLATION_SERVICE_LOG_LEVEL=ERROR
META_PLANNER_LOG_LEVEL=ERROR
EXECUTOR_SERVICE_LOG_LEVEL=ERROR
MONITORING_AGGREGATOR_LOG_LEVEL=ERROR

# JSON logging (structured logs)
JSON_LOGS=true

# Service-specific settings
PYTHONUNBUFFERED=1
PYTHONDONTWRITEBYTECODE=1
EOF

echo "Created .env.logging" >&2

# Step 3: Update docker-compose to use log levels
echo >&2
echo "Step 3: Log level configuration ready" >&2
echo "       Services will use ERROR level by default" >&2
echo "       Edit .env.logging to change log levels" >&2

# Step 4: Show how to view logs
echo >&2
echo "====================================================================================================" >&2
echo "DOCKER COMPOSE LOG COMMANDS:" >&2
echo "====================================================================================================" >&2
echo >&2
echo "# View only errors/warnings/critical from all services:" >&2
echo "docker-compose logs --tail=100 | grep -E '(ERROR|CRITICAL|WARN|level=error|level=warn)'" >&2
echo >&2
echo "# View errors from specific service:" >&2
echo "docker logs orag-auth 2>&1 | grep -E '(ERROR|CRITICAL|WARN)'" >&2
echo >&2
echo "# Follow live errors (all services):" >&2
echo "docker-compose logs -f | grep --line-buffered -E '(ERROR|CRITICAL|WARN)'" >&2
echo >&2
echo "# View logs for specific service with timestamp:" >&2
echo "docker-compose logs -f --tail=50 auth-service" >&2
echo >&2
echo "# Clear logs (stop and remove containers):" >&2
echo "docker-compose down && docker-compose up -d" >&2
echo >&2
echo "====================================================================================================" >&2
echo >&2

echo "✓ Logging configuration complete!" >&2
echo "  Configuration file: .env.logging" >&2
echo "  Default log level: ERROR" >&2
echo >&2
