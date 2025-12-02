"""
Monitoring Aggregator - Core Logic

Aggregates metrics and logs from Prometheus and Loki, organizing them
hierarchically by service tier.
"""

import httpx
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict
import structlog
from shared.utils.python import AsyncCircuitBreaker, CircuitOpenError, ERROR_TOTAL

from config import config

logger = structlog.get_logger(__name__)


class MonitoringAggregator:
    """
    Hierarchical monitoring data aggregator.

    Fetches data from Prometheus and Loki, organizes by service tier,
    and provides structured query API.
    """

    def __init__(self):
        self.config = config
        self.cache: Dict[str, Any] = {}
        self.cache_timestamps: Dict[str, datetime] = {}
        self.breaker = AsyncCircuitBreaker(
            failure_threshold=3,
            recovery_timeout=30.0,
            success_threshold=1,
            expected_exceptions=(httpx.HTTPError, httpx.RequestError),
            on_state_change=self._on_breaker_state_change,
            on_failure=self._on_breaker_failure,
        )

    async def get_hierarchical_overview(self) -> Dict[str, Any]:
        """
        Get complete hierarchical monitoring overview.

        Returns data organized by tier: storage, ml, memory, infrastructure,
        orchestration, intelligence.
        """
        cache_key = "hierarchical_overview"

        # Check cache
        if self._is_cached(cache_key):
            logger.info("returning_cached_overview")
            return self.cache[cache_key]

        logger.info("fetching_hierarchical_overview")

        overview = {
            "timestamp": datetime.utcnow().isoformat(),
            "tiers": {},
        }

        # Fetch data for each tier
        for tier_name, services in self._get_all_tiers().items():
            tier_data = await self._get_tier_data(tier_name, services)
            overview["tiers"][tier_name] = tier_data

        # Cache result
        self._cache_result(cache_key, overview)

        return overview

    async def get_tier_metrics(self, tier: str) -> Dict[str, Any]:
        """Get metrics for a specific tier."""
        cache_key = f"tier_{tier}"

        if self._is_cached(cache_key):
            return self.cache[cache_key]

        services = self._get_tier_services(tier)
        tier_data = await self._get_tier_data(tier, services)

        self._cache_result(cache_key, tier_data)
        return tier_data

    async def get_service_metrics(self, service_name: str) -> Dict[str, Any]:
        """Get detailed metrics for a specific service."""
        cache_key = f"service_{service_name}"

        if self._is_cached(cache_key):
            return self.cache[cache_key]

        service_data = await self._fetch_service_metrics(service_name)

        self._cache_result(cache_key, service_data)
        return service_data

    async def query_metrics(
        self,
        query: str,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Execute custom PromQL query.

        Args:
            query: PromQL query string
            start_time: Start time for range query
            end_time: End time for range query

        Returns:
            Query results from Prometheus
        """
        logger.info("executing_promql_query", query=query)

        async with httpx.AsyncClient() as client:
            if start_time and end_time:
                params = {
                    "query": query,
                    "start": start_time.isoformat(),
                    "end": end_time.isoformat(),
                    "step": "15s"
                }
                url = f"{self.config.prometheus.url}/api/v1/query_range"
            else:
                params = {"query": query}
                url = f"{self.config.prometheus.url}/api/v1/query"

            async def do_request():
                return await client.get(
                    url,
                    params=params,
                    timeout=self.config.prometheus.timeout
                )

            last_error = None
            for attempt in range(1, self.retry_attempts + 1):
                try:
                    response = await self.breaker.call(do_request)
                    if response.status_code == 200:
                        return response.json()
                    logger.error("promql_query_failed", status=response.status_code)
                    return {"status": "error", "error": response.text}
                except CircuitOpenError:
                    logger.warning("promql_circuit_open", query=query)
                    ERROR_TOTAL.labels(error_type="prometheus_circuit_open").inc()
                    return {"status": "error", "data": []}
                except Exception as e:
                    last_error = e
                    if attempt == self.retry_attempts:
                        logger.error("promql_query_error", error=str(e))
                        return {"status": "error", "error": str(e)}
                    backoff = self.retry_backoff_seconds * (2 ** (attempt - 1))
                    logger.warning("promql_retry", attempt=attempt, backoff=backoff, error=str(e))
                    await asyncio.sleep(backoff)

    async def query_logs(
        self,
        query: str,
        limit: int = 100,
        start_time: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Execute LogQL query against Loki.

        Args:
            query: LogQL query string
            limit: Maximum number of log lines to return
            start_time: Start time for query

        Returns:
            Log query results from Loki
        """
        logger.info("executing_logql_query", query=query, limit=limit)

        async with httpx.AsyncClient() as client:
            params = {
                "query": query,
                "limit": limit
            }

            if start_time:
                params["start"] = int(start_time.timestamp() * 1e9)

            async def do_request():
                return await client.get(
                    f"{self.config.loki.url}/loki/api/v1/query",
                    params=params,
                    timeout=self.config.loki.timeout
                )

            try:
                response = await self.breaker.call(do_request)
            except CircuitOpenError:
                logger.warning("logql_circuit_open", query=query)
                ERROR_TOTAL.labels(error_type="loki_circuit_open").inc()
                # Fallback: serve empty result
                return {"status": "error", "data": []}

    def _on_breaker_state_change(self, old: str, new: str):
        logger.info("monitoring_breaker_state_change", old_state=old, new_state=new)

    def _on_breaker_failure(self, exc: Exception):
        ERROR_TOTAL.labels(error_type="monitoring_breaker_failure").inc()

        if response.status_code == 200:
            return response.json()
        else:
            logger.error("logql_query_failed", status=response.status_code)
            return {"status": "error", "error": response.text}

    async def get_actionable_events(
        self,
        time_window_minutes: int = 60
    ) -> List[Dict[str, Any]]:
        """
        Get all actionable events from the specified time window.

        Args:
            time_window_minutes: Time window to search

        Returns:
            List of actionable events
        """
        start_time = datetime.utcnow() - timedelta(minutes=time_window_minutes)

        log_query = '{actionable="true"}'
        result = await self.query_logs(log_query, limit=1000, start_time=start_time)

        events = []
        if result.get("status") == "success":
            for stream in result.get("data", {}).get("result", []):
                for entry in stream.get("values", []):
                    timestamp_ns, log_line = entry
                    events.append({
                        "timestamp": datetime.fromtimestamp(int(timestamp_ns) / 1e9).isoformat(),
                        "labels": stream.get("stream", {}),
                        "message": log_line
                    })

        return sorted(events, key=lambda x: x["timestamp"], reverse=True)

    async def get_system_health(self) -> Dict[str, Any]:
        """
        Get overall system health status.

        Returns:
            System health with per-service and per-tier status
        """
        cache_key = "system_health"

        if self._is_cached(cache_key):
            return self.cache[cache_key]

        # Query service_up metric
        query = "service_up"
        result = await self.query_metrics(query)

        health_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "overall_status": "healthy",
            "services": {},
            "tiers": {}
        }

        if result.get("status") == "success":
            for metric in result.get("data", {}).get("result", []):
                service = metric["metric"].get("service")
                value = float(metric["value"][1])

                is_healthy = value == 1.0

                health_data["services"][service] = {
                    "status": "healthy" if is_healthy else "unhealthy",
                    "value": value
                }

                if not is_healthy:
                    health_data["overall_status"] = "degraded"

        # Aggregate by tier
        for tier_name, services in self._get_all_tiers().items():
            tier_services = [s for s in services if s in health_data["services"]]
            if tier_services:
                tier_health = all(
                    health_data["services"][s]["status"] == "healthy"
                    for s in tier_services
                )
                health_data["tiers"][tier_name] = {
                    "status": "healthy" if tier_health else "degraded",
                    "services": {
                        s: health_data["services"][s]
                        for s in tier_services
                    }
                }

        self._cache_result(cache_key, health_data)
        return health_data

    # Private helper methods

    def _get_all_tiers(self) -> Dict[str, List[str]]:
        """Get all service tiers."""
        return {
            "storage": self.config.service_tiers.storage,
            "ml": self.config.service_tiers.ml,
            "memory": self.config.service_tiers.memory,
            "infrastructure": self.config.service_tiers.infrastructure,
            "orchestration": self.config.service_tiers.orchestration,
            "intelligence": self.config.service_tiers.intelligence,
        }

    def _get_tier_services(self, tier: str) -> List[str]:
        """Get services for a specific tier."""
        return getattr(self.config.service_tiers, tier, [])

    async def _get_tier_data(self, tier_name: str, services: List[str]) -> Dict[str, Any]:
        """Fetch aggregated data for a tier."""
        tier_data = {
            "name": tier_name,
            "services": {},
            "aggregated_metrics": {}
        }

        # Fetch data for each service in parallel
        tasks = [self._fetch_service_metrics(service) for service in services]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        for service, result in zip(services, results):
            if isinstance(result, Exception):
                logger.error("failed_to_fetch_service_metrics", service=service, error=str(result))
                tier_data["services"][service] = {"error": str(result)}
            else:
                tier_data["services"][service] = result

        # Calculate tier-level aggregations
        tier_data["aggregated_metrics"] = self._aggregate_tier_metrics(results)

        return tier_data

    async def _fetch_service_metrics(self, service_name: str) -> Dict[str, Any]:
        """Fetch metrics for a single service."""
        metrics = {
            "service": service_name,
            "health": None,
            "request_rate": None,
            "error_rate": None,
            "latency_p95": None,
        }

        async with httpx.AsyncClient() as client:
            # Health
            health_query = f'service_up{{service="{service_name}"}}'
            health_result = await self.query_metrics(health_query)
            if health_result.get("status") == "success":
                data = health_result.get("data", {}).get("result", [])
                if data:
                    metrics["health"] = float(data[0]["value"][1])

            # Request rate
            rate_query = f'sum(rate(http_requests_total{{service="{service_name}"}}[5m]))'
            rate_result = await self.query_metrics(rate_query)
            if rate_result.get("status") == "success":
                data = rate_result.get("data", {}).get("result", [])
                if data:
                    metrics["request_rate"] = float(data[0]["value"][1])

            # Error rate
            error_query = f'sum(rate(errors_total{{service="{service_name}"}}[5m]))'
            error_result = await self.query_metrics(error_query)
            if error_result.get("status") == "success":
                data = error_result.get("data", {}).get("result", [])
                if data:
                    metrics["error_rate"] = float(data[0]["value"][1])

            # P95 latency
            latency_query = f'histogram_quantile(0.95, rate(http_request_duration_seconds_bucket{{service="{service_name}"}}[5m]))'
            latency_result = await self.query_metrics(latency_query)
            if latency_result.get("status") == "success":
                data = latency_result.get("data", {}).get("result", [])
                if data:
                    metrics["latency_p95"] = float(data[0]["value"][1])

        return metrics

    def _aggregate_tier_metrics(self, service_metrics: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Aggregate metrics across all services in a tier."""
        valid_metrics = [m for m in service_metrics if not isinstance(m, Exception)]

        if not valid_metrics:
            return {}

        total_request_rate = sum(
            m.get("request_rate", 0) for m in valid_metrics
            if m.get("request_rate") is not None
        )

        total_error_rate = sum(
            m.get("error_rate", 0) for m in valid_metrics
            if m.get("error_rate") is not None
        )

        avg_latency = sum(
            m.get("latency_p95", 0) for m in valid_metrics
            if m.get("latency_p95") is not None
        ) / len(valid_metrics) if valid_metrics else 0

        healthy_count = sum(
            1 for m in valid_metrics
            if m.get("health") == 1.0
        )

        return {
            "total_request_rate": total_request_rate,
            "total_error_rate": total_error_rate,
            "average_latency_p95": avg_latency,
            "healthy_services": healthy_count,
            "total_services": len(valid_metrics)
        }

    def _is_cached(self, key: str) -> bool:
        """Check if cached data is still valid."""
        if not self.config.aggregation.cache_enabled:
            return False

        if key not in self.cache:
            return False

        if key not in self.cache_timestamps:
            return False

        age = datetime.utcnow() - self.cache_timestamps[key]
        return age.total_seconds() < self.config.aggregation.cache_ttl_seconds

    def _cache_result(self, key: str, data: Any):
        """Cache a result."""
        if self.config.aggregation.cache_enabled:
            self.cache[key] = data
            self.cache_timestamps[key] = datetime.utcnow()
