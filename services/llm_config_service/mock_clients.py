"""
Mock clients for inter-service communication.

⚠ MOCK - These are placeholder implementations that will be replaced in Week 8
with real HTTP clients using httpx.

All mock clients follow this pattern:
1. Clear ⚠ MOCK warning in docstring
2. Describe what the real implementation will do
3. Log warnings when called
4. Return empty/mock responses
"""
import structlog
from typing import Dict, Any

logger = structlog.get_logger(__name__)


class MockMetaPlannerClient:
    """
    ⚠ MOCK - Will call Meta-Planner Service (port 8010)

    Real implementation (Week 8):
    - POST http://meta-planner-service:8010/api/v1/llm/config/update
    - Notifies planner when LLM configuration changes
    - Allows planner to adjust its LLM usage based on new config
    - Uses httpx.AsyncClient with timeout and retry logic

    Mock behavior:
    - Logs warning message
    - Returns success=True without actual HTTP call
    """

    def __init__(self, base_url: str = "http://meta-planner-service:8010"):
        self.base_url = base_url
        logger.info("mock_client_initialized", client="MockMetaPlannerClient", base_url=base_url)

    async def notify_config_change(self, user_id: str, new_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Notify Meta-Planner service of configuration change.

        Args:
            user_id: User whose config changed
            new_config: New LLM configuration

        Returns:
            Response from Meta-Planner (mocked)
        """
        logger.warning(
            "mock_client_called",
            method="notify_config_change",
            user_id=user_id,
            message="⚠ MOCK: Would call Meta-Planner Service to notify config change"
        )

        # Mock response
        return {
            "success": True,
            "message": "MOCK: Configuration change notification received",
            "acknowledged": True
        }

    async def close(self) -> None:
        """Close the client connection (no-op for mock)."""
        logger.debug("mock_client_closed", client="MockMetaPlannerClient")
