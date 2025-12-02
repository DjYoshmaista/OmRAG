### Services

```bash
# Build and test API Gateway
cd services/api_gateway
zig build test

# Run API Gateway
zig build run

# Run Vector Store Service (requires Milvus running)
cd services/vector_store_service
python main.py

# Run Embedding Service
cd services/embedding_service
python main.py
```
### Creating New Services with Monitoring

All new services must include monitoring from the start. Follow this workflow:

1. **Copy the service template**:
   ```bash
   cp shared/templates/service_monitoring_template.py services/my_new_service/main.py
   ```

2. **Replace placeholders**:
   - `{{SERVICE_NAME}}` → Service name (e.g., `"my-new-service"`)
   - `{{SERVICE_NAME_UPPER}}` → Uppercase (e.g., `"MY_NEW_SERVICE"`)
   - `{{SERVICE_CLASS_NAME}}` → Class name (e.g., `"MyNewService"`)
   - `{{SERVICE_PORT}}` → Port number (e.g., `"8013"`)
   - `{{SERVICE_TIER}}` → Tier (e.g., `"orchestration"`)

3. **Create configuration** (`config.py`), `requirements.txt`, and `Dockerfile`

4. **Add to infrastructure**:
   - Add service to `docker-compose.yml`
   - Add scrape config to `monitoring/prometheus/prometheus.yml`
   - Add service to tier config in `services/monitoring_aggregator_service/config.py`

5. **Create documentation**:
   - Service README with monitoring section
   - Update `documentation/COMPREHENSIVE_REFERENCE.md`

6. **Add integration tests**

See `shared/templates/README.md` for complete step-by-step instructions.


## Common Commands
### System Status
```bash
# Check system status
docker-compose ps

# Check system status with detailed output
docker-compose ps -a
```

### System Logs
```bash
# View system logs
docker-compose logs -f

# View system logs for a specific service
docker-compose logs -f vector_store_service
```

### System Health
```bash
# Check system health
docker-compose exec api_gateway curl -s http://localhost:8013/health

# Check system health with detailed output
docker-compose exec api_gateway curl -s http://localhost:8013/health?verbose=true
```

### System Metrics
```bash
# View system metrics
docker-compose exec prometheus curl -s http://localhost:9090/metrics

# View system metrics for a specific service
docker-compose exec prometheus curl -s http://localhost:9090/metrics | grep vector_store_service
```

### System Metrics Visualization
```bash
# View system metrics visualization
docker-compose exec grafana grafana-cli --pluginUrl https://github.com/grafana/grafana-image-renderer/releases/download/v3.4.1/plugin-linux-amd64-v3.4.1.zip plugins install grafana-image-renderer-3.4.1
docker-compose exec grafana grafana-cli --pluginUrl https://github.com/grafana/grafana-image-renderer/releases/download/v3.4.1/plugin-linux-amd64-v3.4.1.zip plugins install grafana-piechart-panel-1.5.2   
docker-compose exec grafana grafana-cli plugins ls
docker-compose exec grafana grafana-cli plugins install grafana-piechart-panel
docker-compose exec grafana grafana-cli plugins install grafana-image-renderer
docker-compose exec grafana grafana-cli plugins install grafana-worldmap-panel
docker-compose exec grafana grafana-cli plugins install grafana-clock-panel
docker-compose exec grafana grafana-cli plugins install grafana-simple-json-datasource
docker-compose exec grafana grafana-cli plugins install natel-plotly-panel
docker-compose exec grafana grafana-cli plugins install michaeldmoore-multistat-panel
docker-compose exec grafana grafana-cli plugins install pr0ps-trackmap-panel
docker-compose exec grafana grafana-cli plugins install marcusolsson-json-datasource
docker-compose exec grafana grafana-cli plugins install yesoreyeram-boomtable-panel
docker-compose exec grafana grafana-cli plugins install ryantxu-ajax-panel
docker-compose exec grafana grafana-cli plugins install pr0ps-trackmap-panel
docker-compose exec grafana grafana-cli plugins install yesoreyeram-boomtable-panel
docker-compose exec grafana grafana-cli plugins install marcusolsson-json-datasource
docker-compose exec grafana grafana-cli plugins install pr0ps-trackmap-panel

# View system metrics visualization for a specific service
docker-compose exec grafana curl -s http://localhost:3000/api/datasources | grep vector_store_service
```

### System Logs Visualization
```bash
# View system logs visualization
docker-compose exec loki grafana-cli --pluginUrl https://github.com/grafana/grafana-image-renderer/releases/download/v3.4.1/plugin-linux-amd64-v3.4.1.zip plugins install grafana-image-renderer-3.4.1
docker-compose exec loki grafana-cli --pluginUrl https://github.com/grafana/grafana-image-renderer/releases/download/v3.4.1/plugin-linux-amd64-v3.4.1.zip plugins install grafana-piechart-panel-1.5.2
docker-compose exec loki grafana-cli plugins ls
docker-compose exec loki grafana-cli plugins install grafana-piechart-panel
docker-compose exec loki grafana-cli plugins install grafana-image
