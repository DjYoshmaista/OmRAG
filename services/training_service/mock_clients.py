"""
Mock Integration Clients for Training Service

⚠ MOCK - Week 1-7: Placeholder implementations
✓ Week 8+: Replace with real HTTP clients using httpx

This module provides mock clients for service integrations during prototyping.
All mocks will be replaced with real HTTP implementations in Week 8.
"""
import structlog
from typing import List, Dict, Any

logger = structlog.get_logger(__name__)


class MockEpisodicMemoryClient:
    """
    ⚠ MOCK - Will call Episodic Memory Service (port 8004)

    Real implementation (Week 8):
    - POST http://episodic-memory-service:8004/api/v1/memory/search
    - Fetch training examples from stored episodes
    - Filter by reward threshold, time range
    - Return episodes with their context and outcomes

    Mock behavior:
    - Logs warning on initialization
    - Returns dummy training examples
    - Simulates realistic data structure
    """

    def __init__(self, base_url: str):
        self.base_url = base_url
        logger.warning(
            "using_mock_client",
            client="EpisodicMemoryClient",
            type="mock",
            message="⚠ MOCK: Replace with real HTTP client in Week 8"
        )

    async def fetch_training_examples(self, query: str, limit: int = 100) -> List[Dict[str, Any]]:
        """
        ⚠ MOCK: Fetch training examples from episodes.

        Args:
            query: Search query for relevant episodes
            limit: Maximum number of examples to return

        Returns:
            List of training examples with input/output/reward
        """
        logger.info(
            "mock_fetch_training_examples",
            query=query,
            limit=limit,
            message="⚠ MOCK: Returning simulated data"
        )

        # Simulate realistic training examples
        return [
            {
                "id": f"episode_{i}",
                "input": f"Example input {i}: {query}",
                "output": f"Example output {i}",
                "reward": 0.9 - (i * 0.01),  # Decreasing reward
                "timestamp": "2025-11-25T00:00:00Z",
                "metadata": {"source": "mock", "query": query}
            }
            for i in range(min(limit, 100))
        ]

    async def close(self) -> None:
        """Cleanup resources."""
        logger.debug("mock_client_closed", client="EpisodicMemoryClient")


class MockLLMConfigClient:
    """
    ⚠ MOCK - Will call LLM Config Service (port 8014)

    Real implementation (Week 8):
    - GET http://llm-config-service:8014/api/v1/llm/config?user_id={user_id}
    - Fetch user's LLM configuration for training
    - Get model parameters (temperature, max_tokens, etc.)
    - Handle API key decryption

    Mock behavior:
    - Logs warning on initialization
    - Returns dummy LLM configuration
    - Simulates realistic config structure
    """

    def __init__(self, base_url: str):
        self.base_url = base_url
        logger.warning(
            "using_mock_client",
            client="LLMConfigClient",
            type="mock",
            message="⚠ MOCK: Replace with real HTTP client in Week 8"
        )

    async def get_config(self, user_id: str) -> Dict[str, Any]:
        """
        ⚠ MOCK: Get user's LLM configuration.

        Args:
            user_id: User identifier

        Returns:
            LLM configuration dictionary
        """
        logger.info(
            "mock_get_llm_config",
            user_id=user_id,
            message="⚠ MOCK: Returning simulated config"
        )

        return {
            "config_id": f"mock_config_{user_id}",
            "provider_id": "mock_provider",
            "model_id": "mock_model_v1",
            "api_key": "sk-mock-key-WILL-BE-REAL-IN-WEEK-8",
            "parameters": {
                "temperature": 0.7,
                "top_p": 1.0,
                "max_tokens": 2048,
                "frequency_penalty": 0.0,
                "presence_penalty": 0.0
            },
            "metadata": {
                "source": "mock",
                "user_id": user_id
            }
        }

    async def close(self) -> None:
        """Cleanup resources."""
        logger.debug("mock_client_closed", client="LLMConfigClient")
