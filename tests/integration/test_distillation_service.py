"""
Integration tests for the Distillation Service.
"""
import pytest
import httpx
import asyncio

@pytest.mark.asyncio
async def test_distillation_service_health(http_client, service_url):
    """Test Distillation Service health endpoint."""
    url = service_url["distillation"]
    try:
        response = await http_client.get(f"{url}/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
    except httpx.ConnectError:
        pytest.skip("Distillation Service not running")

@pytest.mark.asyncio
async def test_rank_documents(http_client, service_url):
    """Test ranking documents."""
    url = service_url["distillation"]
    
    try:
        # Mock documents
        documents = [
            {"id": "doc1", "text": "This is a relevant document about testing."},
            {"id": "doc2", "text": "This is completely irrelevant content."}
        ]
        
        # Mock embedding (768 dimensions for standard models)
        mock_embedding = [0.1] * 768
        
        response = await http_client.post(
            f"{url}/rank",
            json={
                "query": "testing document",
                "query_embedding": mock_embedding,
                "documents": documents,
                "top_k": 2
            }
        )
        
        if response.status_code == 500 and "connection" in response.text.lower():
             pytest.skip("Distillation Service dependency failure (Embedding/Redis)")

        if response.status_code != 200:
            print(f"Distillation rank failed: {response.status_code} - {response.text}")
        
        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert len(data["results"]) > 0
        assert data["results"][0]["id"] == "doc1" # Should be ranked first
        
    except httpx.ConnectError:
        pytest.skip("Distillation Service not running")
