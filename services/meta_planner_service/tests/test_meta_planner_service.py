import pytest
from ..main import MetaPlannerService

@pytest.fixture
def app():
    """Service application instance."""
    service = MetaPlannerService()
    return service.app

@pytest.mark.asyncio
async def test_health_endpoint(aiohttp_client, app):
    """Test health endpoint returns 200."""
    client = await aiohttp_client(app)
    response = await client.get("/health")
    assert response.status == 200
    data = await response.json()
    assert "service" in data
    assert data["service"] == "meta-planner"