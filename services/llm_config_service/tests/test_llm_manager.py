"""
Tests for LLMManager business logic.

✓ FUNCTIONAL - Comprehensive business logic tests
"""
import pytest
from datetime import datetime

from services.llm_config_service.llm_manager import LLMManager
from services.llm_config_service.models import (
    LLMConfig,
    LLMConfigParameters,
    LLMTestRequest
)


class TestLLMManager:
    """Tests for LLMManager class."""

    @pytest.mark.asyncio
    async def test_initialize_providers(self, llm_manager: LLMManager):
        """Test provider registry initialization."""
        # Providers should be initialized by fixture
        providers = await llm_manager.get_providers()

        assert len(providers) >= 3  # At least OpenAI, Anthropic, Local
        provider_ids = {p.provider_id for p in providers}
        assert "openai" in provider_ids
        assert "anthropic" in provider_ids
        assert "local" in provider_ids

    @pytest.mark.asyncio
    async def test_get_providers(self, llm_manager: LLMManager):
        """Test fetching all providers."""
        providers = await llm_manager.get_providers()

        assert len(providers) > 0
        assert all(hasattr(p, "provider_id") for p in providers)
        assert all(hasattr(p, "name") for p in providers)

        # Check OpenAI provider
        openai = next((p for p in providers if p.provider_id == "openai"), None)
        assert openai is not None
        assert openai.name == "OpenAI"
        assert openai.requires_api_key is True

    @pytest.mark.asyncio
    async def test_get_provider_models(self, llm_manager: LLMManager):
        """Test fetching models for a specific provider."""
        # OpenAI models
        openai_models = await llm_manager.get_provider_models("openai")
        assert len(openai_models) >= 3  # At least gpt-4, gpt-4-turbo, gpt-3.5-turbo
        model_ids = {m.model_id for m in openai_models}
        assert "gpt-4" in model_ids
        assert "gpt-4-turbo" in model_ids
        assert "gpt-3.5-turbo" in model_ids

        # Anthropic models
        anthropic_models = await llm_manager.get_provider_models("anthropic")
        assert len(anthropic_models) >= 3  # Claude models
        model_ids = {m.model_id for m in anthropic_models}
        assert "claude-3-opus" in model_ids
        assert "claude-3-sonnet" in model_ids

        # Local models
        local_models = await llm_manager.get_provider_models("local")
        assert len(local_models) >= 2  # Llama, Mistral
        model_ids = {m.model_id for m in local_models}
        assert "llama-2-7b" in model_ids
        assert "mistral-7b" in model_ids

    @pytest.mark.asyncio
    async def test_get_provider_models_nonexistent(self, llm_manager: LLMManager):
        """Test fetching models for non-existent provider."""
        models = await llm_manager.get_provider_models("nonexistent")
        assert len(models) == 0

    @pytest.mark.asyncio
    async def test_save_and_get_user_config(self, llm_manager: LLMManager, sample_config: LLMConfig):
        """Test saving and retrieving user configuration."""
        # Save config
        saved_config = await llm_manager.save_user_config(sample_config)

        assert saved_config.config_id is not None
        assert saved_config.created_at is not None
        assert saved_config.updated_at is not None
        assert saved_config.user_id == sample_config.user_id

        # Retrieve config
        retrieved_config = await llm_manager.get_user_config(sample_config.user_id)

        assert retrieved_config is not None
        assert retrieved_config.user_id == sample_config.user_id
        assert retrieved_config.provider_id == sample_config.provider_id
        assert retrieved_config.model_id == sample_config.model_id
        assert retrieved_config.parameters.temperature == sample_config.parameters.temperature

    @pytest.mark.asyncio
    async def test_get_user_config_not_found(self, llm_manager: LLMManager):
        """Test retrieving non-existent user configuration."""
        config = await llm_manager.get_user_config("nonexistent_user")
        assert config is None

    @pytest.mark.asyncio
    async def test_update_user_config(self, llm_manager: LLMManager, sample_config: LLMConfig):
        """Test updating existing user configuration."""
        # Save initial config
        saved_config = await llm_manager.save_user_config(sample_config)
        original_created_at = saved_config.created_at

        # Update config
        sample_config.model_id = "gpt-4-turbo"
        sample_config.parameters.temperature = 0.5

        updated_config = await llm_manager.save_user_config(sample_config)

        assert updated_config.model_id == "gpt-4-turbo"
        assert updated_config.parameters.temperature == 0.5
        assert updated_config.created_at == original_created_at
        assert updated_config.updated_at > original_created_at

    @pytest.mark.asyncio
    async def test_multiple_user_configs(
        self,
        llm_manager: LLMManager,
        sample_config: LLMConfig,
        anthropic_config: LLMConfig
    ):
        """Test managing multiple user configurations."""
        # Save two different user configs
        await llm_manager.save_user_config(sample_config)
        await llm_manager.save_user_config(anthropic_config)

        # Retrieve each config
        config1 = await llm_manager.get_user_config(sample_config.user_id)
        config2 = await llm_manager.get_user_config(anthropic_config.user_id)

        assert config1.user_id == sample_config.user_id
        assert config1.provider_id == "openai"

        assert config2.user_id == anthropic_config.user_id
        assert config2.provider_id == "anthropic"

    @pytest.mark.asyncio
    async def test_config_with_custom_parameters(self, llm_manager: LLMManager):
        """Test configuration with custom parameters."""
        config = LLMConfig(
            user_id="test_custom_params",
            provider_id="openai",
            model_id="gpt-4",
            parameters=LLMConfigParameters(
                temperature=0.3,
                top_p=0.85,
                max_tokens=3000,
                frequency_penalty=0.5,
                presence_penalty=0.2,
                stop_sequences=["END", "STOP"]
            )
        )

        saved_config = await llm_manager.save_user_config(config)
        retrieved_config = await llm_manager.get_user_config(config.user_id)

        assert retrieved_config.parameters.temperature == 0.3
        assert retrieved_config.parameters.top_p == 0.85
        assert retrieved_config.parameters.max_tokens == 3000
        assert retrieved_config.parameters.frequency_penalty == 0.5
        assert retrieved_config.parameters.presence_penalty == 0.2
        assert retrieved_config.parameters.stop_sequences == ["END", "STOP"]

    @pytest.mark.asyncio
    async def test_config_with_metadata(self, llm_manager: LLMManager):
        """Test configuration with metadata."""
        config = LLMConfig(
            user_id="test_metadata",
            provider_id="anthropic",
            model_id="claude-3-sonnet",
            metadata={
                "purpose": "customer_support",
                "team": "support",
                "priority": "high"
            }
        )

        saved_config = await llm_manager.save_user_config(config)
        retrieved_config = await llm_manager.get_user_config(config.user_id)

        assert retrieved_config.metadata["purpose"] == "customer_support"
        assert retrieved_config.metadata["team"] == "support"
        assert retrieved_config.metadata["priority"] == "high"

    @pytest.mark.asyncio
    async def test_test_config_mock(self, llm_manager: LLMManager, sample_config: LLMConfig):
        """Test configuration testing (mock implementation)."""
        request = LLMTestRequest(
            config=sample_config,
            prompt="Hello, how are you?"
        )

        response = await llm_manager.test_config(request)

        assert response.success is True
        assert response.response_text is not None
        assert "MOCK" in response.response_text
        assert response.error is None
        assert response.latency_ms > 0
        assert response.tokens_used is not None

    @pytest.mark.asyncio
    async def test_test_config_with_cost_calculation(
        self,
        llm_manager: LLMManager,
        sample_config: LLMConfig
    ):
        """Test configuration testing with cost calculation."""
        request = LLMTestRequest(
            config=sample_config,
            prompt="Test prompt for cost calculation"
        )

        response = await llm_manager.test_config(request)

        assert response.success is True
        # Cost should be calculated for models with pricing info
        assert response.cost_usd is not None
        assert response.cost_usd > 0

    @pytest.mark.asyncio
    async def test_config_is_active_flag(self, llm_manager: LLMManager):
        """Test is_active flag handling."""
        config = LLMConfig(
            user_id="test_active",
            provider_id="openai",
            model_id="gpt-4",
            is_active=False
        )

        saved_config = await llm_manager.save_user_config(config)
        retrieved_config = await llm_manager.get_user_config(config.user_id)

        assert retrieved_config.is_active is False

    @pytest.mark.asyncio
    async def test_local_model_config(self, llm_manager: LLMManager, local_config: LLMConfig):
        """Test configuration for local models."""
        saved_config = await llm_manager.save_user_config(local_config)
        retrieved_config = await llm_manager.get_user_config(local_config.user_id)

        assert retrieved_config.provider_id == "local"
        assert retrieved_config.model_id == "llama-2-7b"
        assert retrieved_config.custom_endpoint == "http://localhost:11434"

    @pytest.mark.asyncio
    async def test_manager_close(self, llm_manager: LLMManager):
        """Test manager cleanup."""
        # Should not raise exception
        await llm_manager.close()
