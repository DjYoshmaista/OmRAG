"""
Tests for Pydantic models.

✓ FUNCTIONAL - Comprehensive model validation tests
"""
import pytest
from datetime import datetime
from pydantic import ValidationError

from services.llm_config_service.models import (
    LLMProvider,
    LLMModel,
    LLMConfigParameters,
    LLMConfig,
    LLMTestRequest,
    LLMTestResponse,
    HealthResponse
)


class TestLLMProvider:
    """Tests for LLMProvider model."""

    def test_valid_provider(self):
        """Test creating a valid provider."""
        provider = LLMProvider(
            provider_id="openai",
            name="OpenAI",
            description="OpenAI GPT models",
            requires_api_key=True,
            supported_features=["streaming", "function_calling"]
        )

        assert provider.provider_id == "openai"
        assert provider.name == "OpenAI"
        assert provider.requires_api_key is True
        assert len(provider.supported_features) == 2
        assert provider.status == "active"

    def test_provider_defaults(self):
        """Test provider default values."""
        provider = LLMProvider(
            provider_id="test",
            name="Test Provider",
            description="Test",
            requires_api_key=False
        )

        assert provider.supported_features == []
        assert provider.status == "active"


class TestLLMModel:
    """Tests for LLMModel model."""

    def test_valid_model(self):
        """Test creating a valid model."""
        model = LLMModel(
            model_id="gpt-4",
            provider_id="openai",
            name="GPT-4",
            description="Most capable GPT-4 model",
            context_window=8192,
            max_output_tokens=4096,
            cost_per_1k_input_tokens=0.03,
            cost_per_1k_output_tokens=0.06
        )

        assert model.model_id == "gpt-4"
        assert model.context_window == 8192
        assert model.supports_streaming is True
        assert model.cost_per_1k_input_tokens == 0.03

    def test_model_defaults(self):
        """Test model default values."""
        model = LLMModel(
            model_id="test-model",
            provider_id="test",
            name="Test Model",
            description="Test",
            context_window=4096,
            max_output_tokens=2048
        )

        assert model.supports_streaming is True
        assert model.supports_function_calling is False
        assert model.status == "active"
        assert model.cost_per_1k_input_tokens is None


class TestLLMConfigParameters:
    """Tests for LLMConfigParameters model."""

    def test_valid_parameters(self):
        """Test creating valid parameters."""
        params = LLMConfigParameters(
            temperature=0.7,
            top_p=0.9,
            max_tokens=2048,
            frequency_penalty=0.5,
            presence_penalty=0.3
        )

        assert params.temperature == 0.7
        assert params.top_p == 0.9
        assert params.max_tokens == 2048

    def test_parameter_defaults(self):
        """Test parameter default values."""
        params = LLMConfigParameters()

        assert params.temperature == 0.7
        assert params.top_p == 1.0
        assert params.max_tokens == 2048
        assert params.frequency_penalty == 0.0
        assert params.presence_penalty == 0.0
        assert params.stop_sequences == []

    def test_temperature_validation(self):
        """Test temperature bounds validation."""
        # Valid
        LLMConfigParameters(temperature=0.0)
        LLMConfigParameters(temperature=1.0)
        LLMConfigParameters(temperature=2.0)

        # Invalid
        with pytest.raises(ValidationError):
            LLMConfigParameters(temperature=-0.1)
        with pytest.raises(ValidationError):
            LLMConfigParameters(temperature=2.1)

    def test_top_p_validation(self):
        """Test top_p bounds validation."""
        # Valid
        LLMConfigParameters(top_p=0.0)
        LLMConfigParameters(top_p=0.5)
        LLMConfigParameters(top_p=1.0)

        # Invalid
        with pytest.raises(ValidationError):
            LLMConfigParameters(top_p=-0.1)
        with pytest.raises(ValidationError):
            LLMConfigParameters(top_p=1.1)

    def test_max_tokens_validation(self):
        """Test max_tokens bounds validation."""
        # Valid
        LLMConfigParameters(max_tokens=1)
        LLMConfigParameters(max_tokens=100000)

        # Invalid
        with pytest.raises(ValidationError):
            LLMConfigParameters(max_tokens=0)
        with pytest.raises(ValidationError):
            LLMConfigParameters(max_tokens=100001)

    def test_stop_sequences_validation(self):
        """Test stop sequences validation."""
        # Valid
        LLMConfigParameters(stop_sequences=["stop1", "stop2"])
        LLMConfigParameters(stop_sequences=["a", "b", "c", "d"])

        # Invalid - too many sequences
        with pytest.raises(ValidationError):
            LLMConfigParameters(stop_sequences=["a", "b", "c", "d", "e"])


class TestLLMConfig:
    """Tests for LLMConfig model."""

    def test_valid_config(self):
        """Test creating a valid configuration."""
        config = LLMConfig(
            user_id="user123",
            provider_id="openai",
            model_id="gpt-4",
            api_key="sk-test-key"
        )

        assert config.user_id == "user123"
        assert config.provider_id == "openai"
        assert config.model_id == "gpt-4"
        assert config.api_key == "sk-test-key"

    def test_config_defaults(self):
        """Test configuration default values."""
        config = LLMConfig(
            user_id="user123",
            provider_id="openai",
            model_id="gpt-4"
        )

        assert config.config_id is None
        assert config.api_key is None
        assert config.custom_endpoint is None
        assert config.metadata == {}
        assert config.is_active is True
        assert isinstance(config.parameters, LLMConfigParameters)

    def test_config_with_custom_parameters(self):
        """Test configuration with custom parameters."""
        params = LLMConfigParameters(temperature=0.5, max_tokens=1000)
        config = LLMConfig(
            user_id="user123",
            provider_id="openai",
            model_id="gpt-4",
            parameters=params
        )

        assert config.parameters.temperature == 0.5
        assert config.parameters.max_tokens == 1000

    def test_config_with_metadata(self):
        """Test configuration with metadata."""
        config = LLMConfig(
            user_id="user123",
            provider_id="openai",
            model_id="gpt-4",
            metadata={"purpose": "testing", "team": "ml"}
        )

        assert config.metadata["purpose"] == "testing"
        assert config.metadata["team"] == "ml"


class TestLLMTestRequest:
    """Tests for LLMTestRequest model."""

    def test_valid_test_request(self):
        """Test creating a valid test request."""
        config = LLMConfig(
            user_id="user123",
            provider_id="openai",
            model_id="gpt-4"
        )
        request = LLMTestRequest(
            config=config,
            prompt="Hello, world!"
        )

        assert request.config.user_id == "user123"
        assert request.prompt == "Hello, world!"

    def test_prompt_min_length(self):
        """Test prompt minimum length validation."""
        config = LLMConfig(
            user_id="user123",
            provider_id="openai",
            model_id="gpt-4"
        )

        # Valid
        LLMTestRequest(config=config, prompt="a")

        # Invalid - empty
        with pytest.raises(ValidationError):
            LLMTestRequest(config=config, prompt="")


class TestLLMTestResponse:
    """Tests for LLMTestResponse model."""

    def test_successful_response(self):
        """Test successful test response."""
        response = LLMTestResponse(
            success=True,
            response_text="Test response",
            latency_ms=150.5,
            tokens_used=50,
            cost_usd=0.001
        )

        assert response.success is True
        assert response.response_text == "Test response"
        assert response.error is None
        assert response.latency_ms == 150.5

    def test_failed_response(self):
        """Test failed test response."""
        response = LLMTestResponse(
            success=False,
            error="API key invalid",
            latency_ms=10.0
        )

        assert response.success is False
        assert response.error == "API key invalid"
        assert response.response_text is None


class TestHealthResponse:
    """Tests for HealthResponse model."""

    def test_healthy_response(self):
        """Test healthy status response."""
        response = HealthResponse(
            status="healthy",
            dependencies={"redis": "healthy"}
        )

        assert response.status == "healthy"
        assert response.service == "llm-config-service"
        assert response.version == "1.0.0"
        assert isinstance(response.timestamp, datetime)
        assert response.dependencies["redis"] == "healthy"

    def test_degraded_response(self):
        """Test degraded status response."""
        response = HealthResponse(
            status="degraded",
            dependencies={"redis": "unhealthy"}
        )

        assert response.status == "degraded"
        assert response.dependencies["redis"] == "unhealthy"
