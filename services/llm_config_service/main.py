"""
LLM Config Service - Centralized LLM provider configuration and model selection.

✓ FUNCTIONAL - Complete FastAPI HTTP server with 7 endpoints

Port: 8014
Tier: Infrastructure
"""
import structlog
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import JSONResponse
import redis.asyncio as aioredis
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response
import os

from services.llm_config_service.conf import confClass as Config
from services.llm_config_service.models import (
    HealthResponse,
    LLMConfig,
    LLMModel,
    LLMProvider,
    LLMTestRequest,
    LLMTestResponse,
)
from services.llm_config_service.llm_manager import LLMManager
from services.llm_config_service.metrics import (
    metrics_active_configs,
    metrics_config_changes,
    metrics_model_count,
    metrics_provider_count,
    metrics_request_count,
    metrics_test_latency,
)

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger(__name__)

# Global state
redis_client: aioredis.Redis = None
llm_manager: LLMManager = None

# Fail fast if encryption key is missing when required and strict mode is enabled
if os.getenv("LLM_CONFIG_FAIL_ON_DEFAULT_KEY", "false").lower() == "true":
    if not Config.ENCRYPTION_KEY:
        raise RuntimeError("LLM_CONFIG_SERVICE_ENCRYPTION_KEY must be set for non-dev environments")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle."""
    global redis_client, llm_manager

    logger.info(
        "service_starting",
        service=Config.SERVICE_NAME,
        version=Config.SERVICE_VERSION,
        port=Config.PORT
    )

    # Initialize Redis
    redis_client = aioredis.from_url(
        Config.get_redis_url(),
        max_connections=Config.REDIS_MAX_CONNECTIONS,
        decode_responses=True
    )

    # Initialize LLM Manager
    llm_manager = LLMManager(redis_client)
    await llm_manager.initialize_providers()

    logger.info("service_ready", port=Config.PORT)

    yield

    # Cleanup
    logger.info("service_shutting_down")
    if llm_manager:
        await llm_manager.close()
    if redis_client:
        await redis_client.close()
    logger.info("service_stopped")


# Create FastAPI app
app = FastAPI(
    title="LLM Config Service",
    description="Centralized LLM provider configuration and model selection",
    version=Config.SERVICE_VERSION,
    lifespan=lifespan
)


def get_llm_manager() -> LLMManager:
    """Dependency to get LLM manager."""
    if llm_manager is None:
        raise HTTPException(status_code=503, detail="Service not ready")
    return llm_manager


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint."""
    try:
        # Check Redis connection
        redis_status = "healthy"
        try:
            await redis_client.ping()
        except Exception as e:
            redis_status = f"unhealthy: {str(e)}"

        overall_status = "healthy" if redis_status == "healthy" else "degraded"

        return HealthResponse(
            status=overall_status,
            service=Config.SERVICE_NAME,
            version=Config.SERVICE_VERSION,
            dependencies={"redis": redis_status}
        )

    except Exception as e:
        logger.error("health_check_failed", error=str(e))
        return HealthResponse(
            status="unhealthy",
            service=Config.SERVICE_NAME,
            version=Config.SERVICE_VERSION,
            dependencies={"redis": "unknown"}
        )


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    if not Config.ENABLE_METRICS:
        raise HTTPException(status_code=404, detail="Metrics disabled")

    # Update gauges
    try:
        providers = await llm_manager.get_providers()
        metrics_provider_count.set(len(providers))

        # Count all models
        all_models = []
        for provider in providers:
            models = await llm_manager.get_provider_models(provider.provider_id)
            all_models.extend(models)
        metrics_model_count.set(len(all_models))

    except Exception as e:
        logger.warning("metrics_update_failed", error=str(e))

    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/api/v1/llm/providers", response_model=List[LLMProvider])
async def list_providers(manager: LLMManager = Depends(get_llm_manager)) -> List[LLMProvider]:
    """
    List all available LLM providers.

    Returns:
        List of LLM providers (OpenAI, Anthropic, local, etc.)
    """
    try:
        logger.info("listing_providers")
        providers = await manager.get_providers()

        metrics_request_count.labels(
            method="GET",
            endpoint="/api/v1/llm/providers",
            status="success"
        ).inc()

        return providers

    except Exception as e:
        logger.error("list_providers_failed", error=str(e))
        metrics_request_count.labels(
            method="GET",
            endpoint="/api/v1/llm/providers",
            status="error"
        ).inc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/llm/providers/{provider_id}/models", response_model=List[LLMModel])
async def list_provider_models(
    provider_id: str,
    manager: LLMManager = Depends(get_llm_manager)
) -> List[LLMModel]:
    """
    List all models for a specific provider.

    Args:
        provider_id: Provider identifier (e.g., 'openai', 'anthropic')

    Returns:
        List of models available for the provider
    """
    try:
        logger.info("listing_provider_models", provider_id=provider_id)
        models = await manager.get_provider_models(provider_id)

        if not models:
            logger.warning("no_models_found", provider_id=provider_id)
            raise HTTPException(
                status_code=404,
                detail=f"No models found for provider: {provider_id}"
            )

        metrics_request_count.labels(
            method="GET",
            endpoint="/api/v1/llm/providers/{provider_id}/models",
            status="success"
        ).inc()

        return models

    except HTTPException:
        raise
    except Exception as e:
        logger.error("list_models_failed", provider_id=provider_id, error=str(e))
        metrics_request_count.labels(
            method="GET",
            endpoint="/api/v1/llm/providers/{provider_id}/models",
            status="error"
        ).inc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/llm/config", response_model=LLMConfig)
async def get_config(
    user_id: str,
    manager: LLMManager = Depends(get_llm_manager)
) -> LLMConfig:
    """
    Get user's LLM configuration.

    Args:
        user_id: User identifier

    Returns:
        User's LLM configuration (or 404 if not found)
    """
    try:
        logger.info("getting_config", user_id=user_id)
        config = await manager.get_user_conf(user_id)

        if not config:
            raise HTTPException(
                status_code=404,
                detail=f"No configuration found for user: {user_id}"
            )

        metrics_request_count.labels(
            method="GET",
            endpoint="/api/v1/llm/config",
            status="success"
        ).inc()

        return config

    except HTTPException:
        raise
    except Exception as e:
        logger.error("get_config_failed", user_id=user_id, error=str(e))
        metrics_request_count.labels(
            method="GET",
            endpoint="/api/v1/llm/config",
            status="error"
        ).inc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/llm/config", response_model=LLMConfig)
async def save_config(
    config: LLMConfig,
    manager: LLMManager = Depends(get_llm_manager)
) -> LLMConfig:
    """
    Save or update user's LLM configuration.

    Args:
        config: LLM configuration to save

    Returns:
        Saved configuration with generated IDs and timestamps
    """
    try:
        logger.info(
            "saving_config",
            user_id=config.user_id,
            provider=config.provider_id,
            model=config.model_id
        )

        # Validate provider exists
        providers = await manager.get_providers()
        provider_ids = {p.provider_id for p in providers}
        if config.provider_id not in provider_ids:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid provider: {config.provider_id}"
            )

        # Validate model exists
        models = await manager.get_provider_models(config.provider_id)
        model_ids = {m.model_id for m in models}
        if config.model_id not in model_ids:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid model: {config.model_id} for provider {config.provider_id}"
            )

        saved_config = await manager.save_user_conf(config)

        metrics_request_count.labels(
            method="POST",
            endpoint="/api/v1/llm/config",
            status="success"
        ).inc()

        metrics_config_changes.labels(
            user_id=config.user_id,
            provider=config.provider_id,
            model=config.model_id
        ).inc()

        return saved_config

    except HTTPException:
        raise
    except Exception as e:
        logger.error("save_config_failed", user_id=config.user_id, error=str(e))
        metrics_request_count.labels(
            method="POST",
            endpoint="/api/v1/llm/config",
            status="error"
        ).inc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/v1/llm/test", response_model=LLMTestResponse)
async def test_config(
    request: LLMTestRequest,
    manager: LLMManager = Depends(get_llm_manager)
) -> LLMTestResponse:
    """
    Test an LLM configuration with a sample prompt.

    ⚠ MOCK in Week 1-7: Returns simulated response
    Real implementation in Week 8: Makes actual LLM API call

    Args:
        request: Test request with config and prompt

    Returns:
        Test response with LLM output and metrics
    """
    if not Config.ENABLE_TEST_ENDPOINT:
        raise HTTPException(status_code=404, detail="Test endpoint disabled")

    try:
        logger.info(
            "testing_config",
            user_id=request.config.user_id,
            provider=request.config.provider_id,
            model=request.config.model_id
        )

        with metrics_test_latency.time():
            response = await manager.test_conf(request)

        metrics_request_count.labels(
            method="POST",
            endpoint="/api/v1/llm/test",
            status="success" if response.success else "error"
        ).inc()

        return response

    except Exception as e:
        logger.error("test_config_failed", error=str(e))
        metrics_request_count.labels(
            method="POST",
            endpoint="/api/v1/llm/test",
            status="error"
        ).inc()
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=Config.HOST,
        port=Config.PORT,
        log_level=Config.LOG_LEVEL.lower(),
        reload=False
    )
