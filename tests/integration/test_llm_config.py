"""
Integration tests for the LLM Config Service.
"""
import pytest
import httpx
import time

@pytest.mark.asyncio
async def test_llm_config_service_health(http_client, service_url):
    """Test LLM Config Service health endpoint."""
    url = service_url["llm_config"]
    try:
        response = await http_client.get(f"{url}/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "llm-config-service"
    except httpx.ConnectError:
        pytest.skip("LLM Config Service not running")

@pytest.mark.asyncio
async def test_get_providers(http_client, service_url):
    """Test listing LLM providers."""
    url = service_url["llm_config"]
    try:
        response = await http_client.get(f"{url}/api/v1/llm/providers")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        providers = [p["provider_id"] for p in data]
        assert "openai" in providers
        assert "anthropic" in providers
    except httpx.ConnectError:
        pytest.skip("LLM Config Service not running")

@pytest.mark.asyncio
async def test_save_and_get_config(http_client, service_url):
    """Test saving and retrieving a configuration."""
    url = service_url["llm_config"]
    user_id = f"test_user_{int(time.time())}"
    
    config_data = {
        "user_id": user_id,
        "provider_id": "openai",
        "model_id": "gpt-4",
        "api_key": "sk-test-key",
        "parameters": {
            "temperature": 0.7,
            "max_tokens": 1000
        },
        "metadata": {
            "purpose": "integration_test"
        }
    }
    
    try:
        # Save config
        response = await http_client.post(
            f"{url}/api/v1/llm/config",
            json=config_data
        )
        assert response.status_code == 200
        saved_config = response.json()
        assert saved_config["user_id"] == user_id
        assert saved_config["provider_id"] == "openai"
        
        # Get config
        response = await http_client.get(
            f"{url}/api/v1/llm/config",
            params={"user_id": user_id}
        )
        assert response.status_code == 200
        retrieved_config = response.json()
        assert retrieved_config["user_id"] == user_id
        assert retrieved_config["parameters"]["temperature"] == 0.7
    except httpx.ConnectError:
        pytest.skip("LLM Config Service not running")

@pytest.mark.asyncio
async def test_test_config_endpoint(http_client, service_url):
    """Test the configuration testing endpoint."""
    url = service_url["llm_config"]
    
    test_payload = {
        "config": {
            "user_id": "test_user",
            "provider_id": "openai",
            "model_id": "gpt-4",
            "parameters": {"temperature": 0.7}
        },
        "prompt": "Hello integration test"
    }
    
    try:
        response = await http_client.post(
            f"{url}/api/v1/llm/test",
            json=test_payload
        )
        assert response.status_code == 200
        result = response.json()
        assert result["success"] is True
        assert result["response_text"] is not None
        # Verify mock response marker (Week 1-7 behavior)
        assert "MOCK RESPONSE" in result["response_text"]
    except httpx.ConnectError:
        pytest.skip("LLM Config Service not running")
