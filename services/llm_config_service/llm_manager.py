"""
Business logic for LLM confuration management.

✓ FUNCTIONAL - Complete implementation with Redis storage
"""
import json
import structlog
from typing import List, Optional, Dict, Any
from datetime import datetime
import redis.asyncio as aioredis
from cryptography.fernet import Fernet

from services.llm_config_service.conf import confClass as Config
from services.llm_config_service.models import (
    LLMConfig,
    LLMModel,
    LLMProvider,
    LLMTestRequest,
    LLMTestResponse,
)
from services.llm_config_service.mock_clients import MockMetaPlannerClient

logger = structlog.get_logger(__name__)
redisClient = aioredis.Redis(host=Config.REDIS_HOST, port=Config.REDIS_PORT, db=Config.REDIS_DB, password=Config.REDIS_PASSWORD, max_connections=Config.REDIS_MAX_CONNECTIONS)

class LLMManager:
    """Manages LLM providers, models, and user confurations."""

    def __init__(self, redis_client=redisClient):
        self.redis = redis_client
        self.conf = Config

        # Initialize encryption for API keys
        self.cipher = None
        if self.conf.ENCRYPT_API_KEYS and Config.ENCRYPTION_KEY:
            self.cipher = Fernet(str(self.conf.ENCRYPTION_KEY).encode())

        # Initialize mock clients (will be replaced in Week 8)
        if self.conf.ENABLE_MOCK_CLIENTS:
            self.meta_planner_client = MockMetaPlannerClient(self.conf.get_meta_planner_url())
        else:
            # Real client will be implemented in Week 8
            self.meta_planner_client = None

        logger.info(
            "llm_manager_initialized",
            redis_host=self.conf.REDIS_HOST,
            encryption_enabled=self.conf.ENCRYPT_API_KEYS,
            mock_clients=self.conf.ENABLE_MOCK_CLIENTS
        )

    async def initialize_providers(self) -> None:
        """Initialize built-in provider and model registry."""
        logger.info("initializing_provider_registry")

        # Define built-in providers
        providers = [
            LLMProvider(
                provider_id="openai",
                name="OpenAI",
                description="OpenAI GPT models",
                requires_api_key=True,
                supported_features=["streaming", "function_calling", "vision"],
                status="active"
            ),
            LLMProvider(
                provider_id="anthropic",
                name="Anthropic",
                description="Anthropic Claude models",
                requires_api_key=True,
                supported_features=["streaming", "function_calling", "vision"],
                status="active"
            ),
            LLMProvider(
                provider_id="local",
                name="Local/Self-Hosted",
                description="Self-hosted models (Ollama, vLLM, etc.)",
                requires_api_key=False,
                supported_features=["streaming"],
                status="active"
            )
        ]

        # Define built-in models
        models = [
            # OpenAI models
            LLMModel(
                model_id="gpt-4",
                provider_id="openai",
                name="GPT-4",
                description="Most capable GPT-4 model",
                context_window=8192,
                max_output_tokens=4096,
                supports_streaming=True,
                supports_function_calling=True,
                cost_per_1k_input_tokens=0.03,
                cost_per_1k_output_tokens=0.06,
                status="active"
            ),
            LLMModel(
                model_id="gpt-4-turbo",
                provider_id="openai",
                name="GPT-4 Turbo",
                description="Faster GPT-4 with larger context",
                context_window=128000,
                max_output_tokens=4096,
                supports_streaming=True,
                supports_function_calling=True,
                cost_per_1k_input_tokens=0.01,
                cost_per_1k_output_tokens=0.03,
                status="active"
            ),
            LLMModel(
                model_id="gpt-3.5-turbo",
                provider_id="openai",
                name="GPT-3.5 Turbo",
                description="Fast and cost-effective",
                context_window=16384,
                max_output_tokens=4096,
                supports_streaming=True,
                supports_function_calling=True,
                cost_per_1k_input_tokens=0.0005,
                cost_per_1k_output_tokens=0.0015,
                status="active"
            ),
            # Anthropic models
            LLMModel(
                model_id="claude-3-opus",
                provider_id="anthropic",
                name="Claude 3 Opus",
                description="Most capable Claude model",
                context_window=200000,
                max_output_tokens=4096,
                supports_streaming=True,
                supports_function_calling=True,
                cost_per_1k_input_tokens=0.015,
                cost_per_1k_output_tokens=0.075,
                status="active"
            ),
            LLMModel(
                model_id="claude-3-sonnet",
                provider_id="anthropic",
                name="Claude 3 Sonnet",
                description="Balanced performance and speed",
                context_window=200000,
                max_output_tokens=4096,
                supports_streaming=True,
                supports_function_calling=True,
                cost_per_1k_input_tokens=0.003,
                cost_per_1k_output_tokens=0.015,
                status="active"
            ),
            LLMModel(
                model_id="claude-3-haiku",
                provider_id="anthropic",
                name="Claude 3 Haiku",
                description="Fastest Claude model",
                context_window=200000,
                max_output_tokens=4096,
                supports_streaming=True,
                supports_function_calling=True,
                cost_per_1k_input_tokens=0.00025,
                cost_per_1k_output_tokens=0.00125,
                status="active"
            ),
            # Local models (examples)
            LLMModel(
                model_id="llama-2-7b",
                provider_id="local",
                name="Llama 2 7B",
                description="Meta's open-source model",
                context_window=4096,
                max_output_tokens=2048,
                supports_streaming=True,
                supports_function_calling=False,
                cost_per_1k_input_tokens=0,
                cost_per_1k_output_tokens=0,
                status="active"
            ),
            LLMModel(
                model_id="mistral-7b",
                provider_id="local",
                name="Mistral 7B",
                description="High-performance open model",
                context_window=8192,
                max_output_tokens=4096,
                supports_streaming=True,
                supports_function_calling=False,
                cost_per_1k_input_tokens=0,
                cost_per_1k_output_tokens=0,
                status="active"
            )
        ]

        # Store providers in Redis
        for provider in providers:
            key = f"{self.conf.REDIS_PROVIDER_PREFIX}{provider.provider_id}"
            await self.redis.set(key, provider.model_dump_json())
            logger.debug("provider_stored", provider_id=provider.provider_id)

        # Store models in Redis
        for model in models:
            key = f"{self.conf.REDIS_MODEL_PREFIX}{model.model_id}"
            await self.redis.set(key, model.model_dump_json())
            logger.debug("model_stored", model_id=model.model_id)

        logger.info(
            "provider_registry_initialized",
            providers_count=len(providers),
            models_count=len(models)
        )

    async def get_providers(self) -> List[LLMProvider]:
        """Get all available LLM providers."""
        logger.debug("fetching_providers")

        keys = await self.redis.keys(f"{self.conf.REDIS_PROVIDER_PREFIX}*")
        providers = []

        for key in keys:
            data = await self.redis.get(key)
            if data:
                provider = LLMProvider.model_validate_json(data)
                providers.append(provider)

        logger.info("providers_fetched", count=len(providers))
        return sorted(providers, key=lambda p: p.name)

    async def get_provider_models(self, provider_id: str) -> List[LLMModel]:
        """Get all models for a specific provider."""
        logger.debug("fetching_provider_models", provider_id=provider_id)

        keys = await self.redis.keys(f"{self.conf.REDIS_MODEL_PREFIX}*")
        models = []

        for key in keys:
            data = await self.redis.get(key)
            if data:
                model = LLMModel.model_validate_json(data)
                if model.provider_id == provider_id:
                    models.append(model)

        logger.info("provider_models_fetched", provider_id=provider_id, count=len(models))
        return sorted(models, key=lambda m: m.name)

    async def get_user_conf(self, user_id: str) -> Optional[LLMConfig]:
        """Get user's LLM confuration."""
        logger.debug("fetching_user_conf", user_id=user_id)

        key = f"{self.conf.REDIS_CONFIG_PREFIX}{user_id}"
        data = await self.redis.get(key)

        if not data:
            logger.info("user_conf_not_found", user_id=user_id)
            return None

        conf = LLMConfig.model_validate_json(data)

        # Decrypt API key if encryption is enabled
        if self.cipher and conf.api_key:
            try:
                conf.api_key = self.cipher.decrypt(conf.api_key.encode()).decode()
            except Exception as e:
                logger.error("api_key_decryption_failed", user_id=user_id, error=str(e))

        logger.info("user_conf_fetched", user_id=user_id, provider=conf.provider_id)
        return conf

    async def save_user_conf(self, config: LLMConfig) -> LLMConfig:
        """Save or update user's LLM confuration."""
        logger.info(
            "saving_user_conf",
            user_id=config.user_id,
            provider=config.provider_id,
            model=config.model_id
        )

        # Generate conf ID if not present
        if not config.config_id:
            config.config_id = f"config_{config.user_id}_{datetime.utcnow().timestamp()}"

        # Set timestamps
        if not config.created_at:
            config.created_at = datetime.utcnow()
        config.updated_at = datetime.utcnow()

        # Encrypt API key if encryption is enabled
        conf_to_store = config.model_copy()
        if self.cipher and conf_to_store.api_key:
            try:
                encrypted_key = self.cipher.encrypt(conf_to_store.api_key.encode()).decode()
                conf_to_store.api_key = encrypted_key
            except Exception as e:
                logger.error("api_key_encryption_failed", user_id=config.user_id, error=str(e))
                raise

        # Store in Redis
        key = f"{self.conf.REDIS_CONFIG_PREFIX}{config.user_id}"
        await self.redis.set(key, conf_to_store.model_dump_json())

        # Notify Meta-Planner of conf change (mock in Week 1-7, real in Week 8+)
        if self.meta_planner_client:
            try:
                await self.meta_planner_client.notify_config_change(
                    config.user_id,
                    {"provider": config.provider_id, "model": config.model_id}
                )
            except Exception as e:
                logger.warning(
                    "meta_planner_notification_failed",
                    user_id=config.user_id,
                    error=str(e)
                )

        logger.info(
            "user_conf_saved",
            user_id=config.user_id,
            conf_id=config.config_id
        )
        return config

    async def test_conf(self, request: LLMTestRequest) -> LLMTestResponse:
        """
        Test an LLM confuration with a sample prompt.

        ⚠ MOCK in Week 1-7: Returns simulated response
        Real implementation in Week 8: Makes actual LLM API call
        """
        logger.info(
            "testing_conf",
            user_id=request.config.user_id,
            provider=request.config.provider_id,
            model=request.config.model_id,
            prompt_length=len(request.prompt)
        )

        start_time = datetime.utcnow()

        try:
            # MOCK: Simulate LLM response
            # Real implementation will call actual LLM API
            logger.warning("test_conf_using_mock", message="⚠ MOCK: Simulating LLM response")

            response_text = f"MOCK RESPONSE: This is a simulated response from {request.config.model_id}. In Week 8, this will call the actual LLM API."
            tokens_used = len(request.prompt.split()) + len(response_text.split())

            # Calculate cost if available
            cost_usd = None
            model_key = f"{self.conf.REDIS_MODEL_PREFIX}{request.config.model_id}"
            model_data = await self.redis.get(model_key)
            if model_data:
                model = LLMModel.model_validate_json(model_data)
                if model.cost_per_1k_input_tokens and model.cost_per_1k_output_tokens:
                    input_tokens = len(request.prompt.split())
                    output_tokens = len(response_text.split())
                    cost_usd = (
                        (input_tokens / 1000) * model.cost_per_1k_input_tokens +
                        (output_tokens / 1000) * model.cost_per_1k_output_tokens
                    )

            latency_ms = (datetime.utcnow() - start_time).total_seconds() * 1000

            logger.info(
                "conf_test_succeeded",
                user_id=request.config.user_id,
                latency_ms=latency_ms,
                tokens_used=tokens_used
            )

            return LLMTestResponse(
                success=True,
                response_text=response_text,
                latency_ms=latency_ms,
                tokens_used=tokens_used,
                cost_usd=cost_usd,
                error=None
            )

        except Exception as e:
            latency_ms = (datetime.utcnow() - start_time).total_seconds() * 1000
            safe_response_text = response_text if response_text else f"Response FAILED!  Error: {str(e)}"
            safe_tokens_used = tokens_used if tokens_used and isinstance(tokens_used, int) else 0
            safe_cost_usd = cost_usd if cost_usd and isinstance(cost_usd, float) else 0
            logger.error(
                "conf_test_failed",
                user_id=request.config.user_id,
                error=str(e),
                latency_ms=latency_ms,
                tokens_used = safe_tokens_used,
                cost_usd = safe_cost_usd,
                response_text = safe_response_text
            )

            return LLMTestResponse(
                success=False,
                error=str(e),
                latency_ms=latency_ms,
                tokens_used=safe_tokens_used,
                cost_usd=safe_cost_usd,
                response_text=safe_response_text
            )

    async def close(self) -> None:
        """Clean up resources."""
        if self.meta_planner_client:
            await self.meta_planner_client.close()
        logger.info("llm_manager_closed")
