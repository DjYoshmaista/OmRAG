# Docker Deployment Guide

Comprehensive guide for running Omega-RAG with Docker and Docker Compose.

---

## Quick Start

### Development (Infrastructure Only)

Run only Redis and Milvus, run services locally with hot reload:

```bash
# Start infrastructure
docker-compose -f docker-compose.dev.yml up -d

# Run services locally
cd services/working_memory_service && python main.py &
cd services/episodic_memory_service && python main.py &
cd services/semantic_memory_service && python main.py &
cd services/caching_service && python main.py &
cd services/memory_manager_service && python main.py &

# Stop infrastructure when done
docker-compose -f docker-compose.dev.yml down
```

### Full Stack (All Services)

Run everything in Docker:

```bash
# Build and start all services
docker-compose up --build -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

### Production (No Bind Mounts)

Run the full stack without bind mounts (container filesystem is immutable):

```bash
# Build and start all services
docker-compose -f docker-compose.prod.yml up --build -d

# Check status
docker-compose -f docker-compose.prod.yml ps

# View logs
docker-compose -f docker-compose.prod.yml logs -f

# Stop all services
docker-compose -f docker-compose.prod.yml down
```

Note: `docker-compose.prod.yml` uses Docker configs for monitoring files and omits Promtail (it requires host bind mounts).

### Testing (Lightweight Setup)

For integration tests:

```bash
# Start test infrastructure
docker-compose -f docker-compose.test.yml up -d

# Wait for services to be ready
sleep 30

# Run integration tests
pytest tests/integration/ -v

# Cleanup
docker-compose -f docker-compose.test.yml down -v
```

---

## Docker Compose Configurations

### `docker-compose.yml` - Full Stack (Dev-Friendly)

Full stack with bind mounts for live code edits:
- Redis (port 6379)
- Milvus + dependencies (port 19530)
- All Omega-RAG services + monitoring

**Use for**: Full system testing, demo, local development with hot reload

### `docker-compose.dev.yml` - Development Setup

Infrastructure only:
- Redis
- Milvus + dependencies

**Use for**: Local development with hot reload

### `docker-compose.prod.yml` - Production (No Bind Mounts)

Full stack with named volumes and Docker configs (no host bind mounts):
- Redis (port 6379)
- Milvus + dependencies (port 19530)
- All Omega-RAG services + monitoring (Promtail omitted)

**Use for**: Production-like deployments, immutable containers

### `docker-compose.intel.yml` - Intel GPU Override

Optional override that adds `/dev/dri` device mappings for Intel XPU:

```bash
docker compose -f docker-compose.yml -f docker-compose.intel.yml up -d
```

Use the same override with `docker-compose.prod.yml` for production.

### `docker-compose.test.yml` - Testing Setup

Lightweight infrastructure:
- Tmpfs volumes (no persistence)
- Minimal resource usage
- Fast startup

**Use for**: CI/CD, integration tests

---

## Service Ports

| Service | Port | URL |
|---------|------|-----|
| Vector Store | 8001 | http://localhost:8001 |
| Embedding | 8002 | http://localhost:8002 |
| Working Memory | 8003 | http://localhost:8003 |
| Episodic Memory | 8004 | http://localhost:8004 |
| Semantic Memory | 8005 | http://localhost:8005 |
| Caching | 8006 | http://localhost:8006 |
| Memory Manager | 8007 | http://localhost:8007 |
| **Redis** | 6379 | - |
| **Milvus** | 19530 | - |

---

## Common Commands

### Build Services

```bash
# Build all services
docker-compose build

# Build specific service
docker-compose build caching-service

# Build without cache
docker-compose build --no-cache
```

For Intel XPU wheels, set `PIP_EXTRA_INDEX_URL` when building:

```bash
PIP_EXTRA_INDEX_URL=<intel xpu wheel index> docker compose build
```

### Start/Stop Services

```bash
# Start all services
docker-compose up -d

# Start specific services
docker-compose up -d redis milvus caching-service

# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f caching-service

# Last 100 lines
docker-compose logs --tail=100 memory-manager-service
```

### Service Status

```bash
# List running containers
docker-compose ps

# Health checks
docker-compose ps

# Resource usage
docker stats
```

### Execute Commands in Containers

```bash
# Open shell in container
docker-compose exec caching-service sh

# Run command
docker-compose exec caching-service python -c "print('Hello')"

# Check service health
docker-compose exec caching-service curl http://localhost:8006/health
```

---

## Environment Variables

### Global Settings

Create `.env` file in project root:

```bash
# Redis
REDIS_HOST=redis
REDIS_PORT=6379

# Milvus
MILVUS_HOST=milvus
MILVUS_PORT=19530

# Log Level
LOG_LEVEL=INFO
```

### Service-Specific

Override in docker-compose.yml:

```yaml
environment:
  - CACHING_L1__MAX_SIZE=20000
  - CACHING_L2__DEFAULT_TTL=7200
```

### Embedding Profile

Embedding defaults are centralized in:

```text
profiles/embedding.env
```

Edit that file to change the embedding model/device for `docker-compose.yml` and `docker-compose.prod.yml`.

### Accelerator Settings

Global accelerator overrides (apply to all ML services):

```text
OMRAG_ACCELERATOR=xpu
OMRAG_INTEL_GPU=1
SYCL_DEVICE_FILTER=gpu
ONEAPI_DEVICE_SELECTOR=level_zero:gpu
```

Set these in `.env` (created by `scripts/install.sh` when Intel GPU support is enabled).
`OMRAG_INTEL_GPU=1` also enables Intel-specific wheels during Docker builds via build args.

---

## Volumes

### Persistent Volumes

```bash
# List volumes
docker volume ls

# Inspect volume
docker volume inspect orag_redis_data

# Remove all volumes
docker-compose down -v
```

### Volume Mapping

Development mode with live code updates:

```yaml
volumes:
  - ./services/caching_service:/app  # Live reload
```

Production mode avoids bind mounts entirely; it uses named volumes and Docker configs.

---

## Health Checks

### Check Service Health

```bash
# Via Docker
docker-compose ps

# Via HTTP
curl http://localhost:8006/health
curl http://localhost:8007/health

# All services
for port in 8001 8002 8003 8004 8005 8006 8007; do
  echo "Port $port:"
  curl -s http://localhost:$port/health | jq .
done
```

### Health Check Configuration

In Dockerfile:

```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8006/health || exit 1
```

---

## Networking

### Service Discovery

Services communicate via service names:

```python
# In container, use service name
REDIS_HOST = "redis"  # not "localhost"
MILVUS_HOST = "milvus"  # not "localhost"
```

### Custom Network

```bash
# Create network
docker network create orag-network

# Connect container
docker network connect orag-network my-container
```

---

## Troubleshooting

### Services Not Starting

```bash
# Check logs
docker-compose logs caching-service

# Check resource usage
docker stats

# Restart service
docker-compose restart caching-service
```

### Port Conflicts

```
Error: Bind for 0.0.0.0:8006 failed: port is already allocated
```

**Solution**: Change port in docker-compose.yml:

```yaml
ports:
  - "8106:8006"  # External:Internal
```

### Connection Issues

```
redis.exceptions.ConnectionError: Error connecting to redis:6379
```

**Solution**: Ensure Redis is running and healthy:

```bash
docker-compose ps redis
docker-compose logs redis
```

### Out of Memory

```
Error: Cannot allocate memory
```

**Solution**: Increase Docker memory limit:
- Docker Desktop → Settings → Resources → Memory → 8GB

### Volume Permission Issues

```
PermissionError: [Errno 13] Permission denied
```

**Solution**: Fix volume permissions:

```bash
docker-compose exec caching-service chown -R app:app /data
```

---

## Performance Optimization

### Resource Limits

```yaml
services:
  caching-service:
    deploy:
      resources:
        limits:
          cpus: '2.0'
          memory: 4G
        reservations:
          cpus: '1.0'
          memory: 2G
```

### Build Optimization

```dockerfile
# Multi-stage build
FROM python:3.11-slim AS builder
# ... build dependencies

FROM python:3.11-slim
COPY --from=builder /app /app
```

### Layer Caching

```dockerfile
# Copy requirements first (changes less frequently)
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy code (changes more frequently)
COPY . .
```

---

## CI/CD Integration

### GitHub Actions

```yaml
name: Docker Build

on: [push, pull_request]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Build images
        run: docker-compose build

      - name: Start services
        run: docker-compose up -d

      - name: Wait for health
        run: sleep 30

      - name: Run tests
        run: |
          docker-compose exec -T caching-service pytest tests/

      - name: Cleanup
        run: docker-compose down -v
```

### GitLab CI

```yaml
test:
  image: docker:latest
  services:
    - docker:dind
  script:
    - docker-compose -f docker-compose.test.yml up -d
    - docker-compose -f docker-compose.test.yml exec -T caching-service pytest
    - docker-compose -f docker-compose.test.yml down -v
```

---

## Production Deployment

### Build for Production

```bash
# Build with production compose
docker-compose -f docker-compose.prod.yml build

# Tag images
docker tag orag-caching:latest registry.example.com/orag-caching:v1.0.0

# Push to registry
docker push registry.example.com/orag-caching:v1.0.0
```

### Production Configuration

```yaml
version: '3.8'
services:
  caching-service:
    image: registry.example.com/orag-caching:v1.0.0
    restart: always
    deploy:
      replicas: 3
      update_config:
        parallelism: 1
        delay: 10s
      resources:
        limits:
          memory: 4G
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"
```

---

## Security

### Best Practices

1. **Don't run as root**:
```dockerfile
RUN useradd -m app
USER app
```

2. **Scan images**:
```bash
docker scan orag-caching:latest
```

3. **Use secrets**:
```yaml
secrets:
  redis_password:
    external: true
```

4. **Limit capabilities**:
```yaml
cap_drop:
  - ALL
cap_add:
  - NET_BIND_SERVICE
```

---

## Maintenance

### Cleanup

```bash
# Remove stopped containers
docker-compose rm

# Remove unused images
docker image prune

# Remove all unused resources
docker system prune -a

# Remove volumes
docker volume prune
```

### Backup

```bash
# Backup Redis
docker-compose exec redis redis-cli BGSAVE
docker cp orag-redis:/data/dump.rdb ./backup/redis-$(date +%Y%m%d).rdb

# Backup Milvus
docker-compose exec milvus ./milvus backup create
```

### Updates

```bash
# Pull latest images
docker-compose pull

# Rebuild services
docker-compose build --pull

# Restart with new images
docker-compose up -d
```

---

## Monitoring

### Logs to External System

```yaml
logging:
  driver: "syslog"
  options:
    syslog-address: "tcp://192.168.0.42:514"
```

### Metrics Export

```bash
# Prometheus metrics
curl http://localhost:8006/metrics

# Export to file
docker stats --no-stream > stats-$(date +%Y%m%d).txt
```

---

## Development Workflow

### Recommended Workflow

1. **Start infrastructure**:
   ```bash
   docker-compose -f docker-compose.dev.yml up -d
   ```

2. **Run services locally**:
   ```bash
   cd services/caching_service
   python main.py
   ```

3. **Make changes** (auto-reload with watchdog)

4. **Run tests**:
   ```bash
   pytest tests/ -v
   ```

5. **Stop infrastructure**:
   ```bash
   docker-compose -f docker-compose.dev.yml down
   ```

### Hot Reload Setup

Install watchdog:
```bash
pip install watchdog[watchmedo]
```

Run with auto-reload:
```bash
watchmedo auto-restart --patterns="*.py" --recursive -- python main.py
```

---

## References

- **Docker Compose**: https://docs.docker.com/compose/
- **Docker Best Practices**: https://docs.docker.com/develop/dev-best-practices/
- **Multi-stage Builds**: https://docs.docker.com/build/building/multi-stage/
- **Health Checks**: https://docs.docker.com/engine/reference/builder/#healthcheck

---

**Last Updated**: 2026-02-03
**Maintained By**: OmRAG Development Team
