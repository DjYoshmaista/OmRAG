"""
Integration tests for API endpoints.

✓ FUNCTIONAL - Comprehensive endpoint tests
"""
import pytest
from fastapi.testclient import TestClient

from services.llm_config_service.models import LLMConfig, LLMConfigParameters


class TestHealthEndpoint:
    """Tests for /health endpoint."""

    def test_health_check(self, app_client: TestClient):
        """Test health check returns healthy status."""
        response = app_client.get("/health")

        assert response.status_code == 200
        data = response.json()

        assert data["status"] in ["healthy", "degraded"]
        assert data["service"] == "llm-config-service"
        assert data["version"] == "1.0.0"
        assert "dependencies" in data
        assert "redis" in data["dependencies"]


class TestMetricsEndpoint:
    """Tests for /metrics endpoint."""

    def test_metrics(self, app_client: TestClient):
        """Test metrics endpoint returns Prometheus metrics."""
        response = app_client.get("/metrics")

        assert response.status_code == 200
        assert "text/plain" in response.headers["content-type"]
        # Check for some expected metrics
        assert b"llm_providers_total" in response.content
        assert b"llm_models_total" in response.content


class TestProvidersEndpoint:
    """Tests for /api/v1/llm/providers endpoint."""

    def test_list_providers(self, app_client: TestClient):
        """Test listing all providers."""
        response = app_client.get("/api/v1/llm/providers")

        assert response.status_code == 200
        providers = response.json()

        assert isinstance(providers, list)
        assert len(providers) >= 3

        # Check provider structure
        provider_ids = {p["provider_id"] for p in providers}
        assert "openai" in provider_ids
        assert "anthropic" in provider_ids
        assert "local" in provider_ids

        # Check OpenAI provider details
        openai = next(p for p in providers if p["provider_id"] == "openai")
        assert openai["name"] == "OpenAI"
        assert openai["requires_api_key"] is True
        assert "streaming" in openai["supported_features"]


class TestProviderModelsEndpoint:
    """Tests for /api/v1/llm/providers/{provider_id}/models endpoint."""

    def test_list_openai_models(self, app_client: TestClient):
        """Test listing OpenAI models."""
        response = app_client.get("/api/v1/llm/providers/openai/models")

        assert response.status_code == 200
        models = response.json()

        assert isinstance(models, list)
        assert len(models) >= 3

        model_ids = {m["model_id"] for m in models}
        assert "gpt-4" in model_ids
        assert "gpt-4-turbo" in model_ids
        assert "gpt-3.5-turbo" in model_ids

        # Check model details
        gpt4 = next(m for m in models if m["model_id"] == "gpt-4")
        assert gpt4["provider_id"] == "openai"
        assert gpt4["context_window"] == 8192
        assert gpt4["supports_streaming"] is True

    def test_list_anthropic_models(self, app_client: TestClient):
        """Test listing Anthropic models."""
        response = app_client.get("/api/v1/llm/providers/anthropic/models")

        assert response.status_code == 200
        models = response.json()

        assert len(models) >= 3
        model_ids = {m["model_id"] for m in models}
        assert "claude-3-opus" in model_ids
        assert "claude-3-sonnet" in model_ids
        assert "claude-3-haiku" in model_ids

    def test_list_local_models(self, app_client: TestClient):
        """Test listing local models."""
        response = app_client.get("/api/v1/llm/providers/local/models")

        assert response.status_code == 200
        models = response.json()

        assert len(models) >= 2
        model_ids = {m["model_id"] for m in models}
        assert "llama-2-7b" in model_ids
        assert "mistral-7b" in model_ids

    def test_list_models_invalid_provider(self, app_client: TestClient):
        """Test listing models for non-existent provider."""
        response = app_client.get("/api/v1/llm/providers/nonexistent/models")

        assert response.status_code == 404


class TestConfigEndpoints:
    """Tests for /api/v1/llm/config endpoints."""

    def test_save_and_get_config(self, app_client: TestClient):
        """Test saving and retrieving configuration."""
        # Save config
        config_data = {
            "user_id": "test_user_api",
            "provider_id": "openai",
            "model_id": "gpt-4",
            "api_key": "sk-test-key",
            "parameters": {
                "temperature": 0.7,
                "top_p": 0.9,
                "max_tokens": 2048
            }
        }

        save_response = app_client.post("/api/v1/llm/config", json=config_data)

        assert save_response.status_code == 200
        saved_config = save_response.json()

        assert saved_config["user_id"] == "test_user_api"
        assert saved_config["provider_id"] == "openai"
        assert saved_config["model_id"] == "gpt-4"
        assert saved_config["config_id"] is not None
        assert saved_config["created_at"] is not None

        # Get config
        get_response = app_client.get(
            "/api/v1/llm/config",
            params={"user_id": "test_user_api"}
        )

        assert get_response.status_code == 200
        retrieved_config = get_response.json()

        assert retrieved_config["user_id"] == "test_user_api"
        assert retrieved_config["provider_id"] == "openai"
        assert retrieved_config["parameters"]["temperature"] == 0.7

    def test_get_config_not_found(self, app_client: TestClient):
        """Test getting non-existent configuration."""
        response = app_client.get(
            "/api/v1/llm/config",
            params={"user_id": "nonexistent_user"}
        )

        assert response.status_code == 404

    def test_save_config_invalid_provider(self, app_client: TestClient):
        """Test saving configuration with invalid provider."""
        config_data = {
            "user_id": "test_user",
            "provider_id": "invalid_provider",
            "model_id": "gpt-4"
        }

        response = app_client.post("/api/v1/llm/config", json=config_data)

        assert response.status_code == 400
        assert "Invalid provider" in response.json()["detail"]

    def test_save_config_invalid_model(self, app_client: TestClient):
        """Test saving configuration with invalid model."""
        config_data = {
            "user_id": "test_user",
            "provider_id": "openai",
            "model_id": "invalid_model"
        }

        response = app_client.post("/api/v1/llm/config", json=config_data)

        assert response.status_code == 400
        assert "Invalid model" in response.json()["detail"]

    def test_update_config(self, app_client: TestClient):
        """Test updating existing configuration."""
        # Create initial config
        config_data = {
            "user_id": "test_update_user",
            "provider_id": "openai",
            "model_id": "gpt-4",
            "parameters": {"temperature": 0.7}
        }

        app_client.post("/api/v1/llm/config", json=config_data)

        # Update config
        updated_data = {
            "user_id": "test_update_user",
            "provider_id": "openai",
            "model_id": "gpt-4-turbo",
            "parameters": {"temperature": 0.5, "max_tokens": 4096}
        }

        update_response = app_client.post("/api/v1/llm/config", json=updated_data)

        assert update_response.status_code == 200
        updated_config = update_response.json()

        assert updated_config["model_id"] == "gpt-4-turbo"
        assert updated_config["parameters"]["temperature"] == 0.5
        assert updated_config["parameters"]["max_tokens"] == 4096

    def test_save_config_with_all_parameters(self, app_client: TestClient):
        """Test saving configuration with all parameter options."""
        config_data = {
            "user_id": "test_full_params",
            "provider_id": "anthropic",
            "model_id": "claude-3-sonnet",
            "api_key": "sk-ant-test",
            "parameters": {
                "temperature": 0.5,
                "top_p": 0.95,
                "max_tokens": 4096,
                "frequency_penalty": 0.3,
                "presence_penalty": 0.2,
                "stop_sequences": ["END", "STOP"]
            },
            "metadata": {
                "purpose": "testing",
                "team": "qa"
            }
        }

        response = app_client.post("/api/v1/llm/config", json=config_data)

        assert response.status_code == 200
        saved_config = response.json()

        assert saved_config["parameters"]["frequency_penalty"] == 0.3
        assert saved_config["parameters"]["stop_sequences"] == ["END", "STOP"]
        assert saved_config["metadata"]["purpose"] == "testing"

    def test_save_config_local_model(self, app_client: TestClient):
        """Test saving configuration for local model."""
        config_data = {
            "user_id": "test_local",
            "provider_id": "local",
            "model_id": "llama-2-7b",
            "custom_endpoint": "http://localhost:11434",
            "parameters": {"temperature": 0.8}
        }

        response = app_client.post("/api/v1/llm/config", json=config_data)

        assert response.status_code == 200
        saved_config = response.json()

        assert saved_config["provider_id"] == "local"
        assert saved_config["custom_endpoint"] == "http://localhost:11434"


class TestTestEndpoint:
    """Tests for /api/v1/llm/test endpoint."""

    def test_test_config(self, app_client: TestClient):
        """Test configuration testing endpoint (mock)."""
        test_request = {
            "config": {
                "user_id": "test_user",
                "provider_id": "openai",
                "model_id": "gpt-4",
                "parameters": {"temperature": 0.7}
            },
            "prompt": "Hello, how are you?"
        }

        response = app_client.post("/api/v1/llm/test", json=test_request)

        assert response.status_code == 200
        test_response = response.json()

        assert test_response["success"] is True
        assert test_response["response_text"] is not None
        assert "MOCK" in test_response["response_text"]
        assert test_response["error"] is None
        assert test_response["latency_ms"] > 0
        assert test_response["tokens_used"] is not None

    def test_test_config_with_long_prompt(self, app_client: TestClient):
        """Test configuration with longer prompt."""
        test_request = {
            "config": {
                "user_id": "test_user",
                "provider_id": "anthropic",
                "model_id": "claude-3-sonnet",
                "parameters": {"temperature": 0.5}
            },
            "prompt": "This is a longer test prompt " * 10
        }

        response = app_client.post("/api/v1/llm/test", json=test_request)

        assert response.status_code == 200
        test_response = response.json()

        assert test_response["success"] is True
        assert test_response["tokens_used"] > 0

    def test_test_config_cost_calculation(self, app_client: TestClient):
        """Test that cost is calculated in test response."""
        test_request = {
            "config": {
                "user_id": "test_user",
                "provider_id": "openai",
                "model_id": "gpt-4",
                "parameters": {"temperature": 0.7}
            },
            "prompt": "Test prompt for cost calculation"
        }

        response = app_client.post("/api/v1/llm/test", json=test_request)

        assert response.status_code == 200
        test_response = response.json()

        # Should have cost calculation for models with pricing
        assert test_response["cost_usd"] is not None
        assert test_response["cost_usd"] > 0


class TestEndToEndWorkflow:
    """End-to-end workflow tests."""

    def test_complete_workflow(self, app_client: TestClient):
        """Test complete user workflow."""
        # 1. List providers
        providers_response = app_client.get("/api/v1/llm/providers")
        assert providers_response.status_code == 200
        providers = providers_response.json()

        # 2. List models for chosen provider
        models_response = app_client.get("/api/v1/llm/providers/openai/models")
        assert models_response.status_code == 200
        models = models_response.json()

        # 3. Save configuration
        config_data = {
            "user_id": "workflow_user",
            "provider_id": "openai",
            "model_id": models[0]["model_id"],
            "api_key": "sk-test",
            "parameters": {"temperature": 0.7}
        }
        save_response = app_client.post("/api/v1/llm/config", json=config_data)
        assert save_response.status_code == 200

        # 4. Test configuration
        test_request = {
            "config": config_data,
            "prompt": "Test prompt"
        }
        test_response = app_client.post("/api/v1/llm/test", json=test_request)
        assert test_response.status_code == 200
        assert test_response.json()["success"] is True

        # 5. Retrieve configuration
        get_response = app_client.get(
            "/api/v1/llm/config",
            params={"user_id": "workflow_user"}
        )
        assert get_response.status_code == 200
        retrieved = get_response.json()
        assert retrieved["user_id"] == "workflow_user"
