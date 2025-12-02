"""
Integration tests for the Consolidation Service.
"""
import pytest
import httpx
import asyncio

@pytest.mark.asyncio
async def test_consolidation_service_health(http_client, service_url):
    """Test Consolidation Service health endpoint."""
    url = service_url["consolidation"]
    try:
        response = await http_client.get(f"{url}/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] in ["healthy", "degraded"]
    except httpx.ConnectError:
        pytest.skip("Consolidation Service not running")

@pytest.mark.asyncio
async def test_trigger_consolidation(http_client, service_url):
    """Test triggering the consolidation process."""
    url = service_url["consolidation"]
    
    # Trigger consolidation
    try:
        response = await http_client.post(
            f"{url}/consolidate",
            json={"trigger": "integration_test"}
        )
        # Expect 200 (started) or 202 (accepted)
        assert response.status_code in [200, 202]
        data = response.json()
        assert "job_id" in data or "status" in data
    except httpx.ConnectError:
        pytest.skip("Consolidation Service not running")

@pytest.mark.asyncio
async def test_get_consolidation_status(http_client, service_url):
    """Test retrieving consolidation status/stats."""
    url = service_url["consolidation"]
    
    try:
        response = await http_client.get(f"{url}/stats")
        assert response.status_code == 200
        data = response.json()
        
        # Check for stats directly or nested
        stats = data.get("statistics", data)
        
        # Just check that we got some response structure we expect
        assert any(key in stats for key in ["last_consolidation", "total_consolidations", "avg_episodes_per_consolidation"])
    except httpx.ConnectError:
        pytest.skip("Consolidation Service not running")
