"""
Tests for FastAPI HTTP endpoints.

✓ FUNCTIONAL - Complete API endpoint tests
"""
import pytest


def test_health_check(app_client):
    """Test health check endpoint."""
    response = app_client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["healthy", "degraded"]
    assert data["service"] == "knowledge-base-service"
    assert "redis" in data["dependencies"]


def test_metrics_endpoint(app_client):
    """Test Prometheus metrics endpoint."""
    response = app_client.get("/metrics")
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/plain; version=0.0.4; charset=utf-8"


def test_create_document(app_client, sample_create_request):
    """Test creating a document via API."""
    response = app_client.post("/api/v1/documents", json=sample_create_request.model_dump())
    assert response.status_code == 201

    data = response.json()
    assert data["user_id"] == sample_create_request.user_id
    assert data["title"] == sample_create_request.title
    assert data["status"] in ["pending", "processing"]


def test_list_documents(app_client, sample_create_request):
    """Test listing documents via API."""
    # Create a document first
    create_response = app_client.post("/api/v1/documents", json=sample_create_request.model_dump())
    assert create_response.status_code == 201

    # List documents
    response = app_client.get(
        "/api/v1/documents",
        params={"user_id": sample_create_request.user_id}
    )
    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1


def test_list_documents_with_filters(app_client, sample_create_request):
    """Test listing documents with collection filter."""
    # Create a document
    app_client.post("/api/v1/documents", json=sample_create_request.model_dump())

    # List with collection filter
    response = app_client.get(
        "/api/v1/documents",
        params={
            "user_id": sample_create_request.user_id,
            "collection_id": sample_create_request.collection_id
        }
    )
    assert response.status_code == 200

    data = response.json()
    assert all(d["collection_id"] == sample_create_request.collection_id for d in data)


def test_get_document(app_client, sample_create_request):
    """Test getting a specific document via API."""
    # Create document
    create_response = app_client.post("/api/v1/documents", json=sample_create_request.model_dump())
    document_id = create_response.json()["document_id"]

    # Get document
    response = app_client.get(f"/api/v1/documents/{document_id}")
    assert response.status_code == 200

    data = response.json()
    assert data["document_id"] == document_id
    assert data["title"] == sample_create_request.title


def test_get_nonexistent_document(app_client):
    """Test getting a non-existent document."""
    response = app_client.get("/api/v1/documents/nonexistent_id")
    assert response.status_code == 404


def test_update_document(app_client, sample_create_request, update_request):
    """Test updating a document via API."""
    # Create document
    create_response = app_client.post("/api/v1/documents", json=sample_create_request.model_dump())
    document_id = create_response.json()["document_id"]

    # Update document
    response = app_client.put(
        f"/api/v1/documents/{document_id}",
        json=update_request.model_dump()
    )
    assert response.status_code == 200

    data = response.json()
    assert data["title"] == update_request.title
    assert data["content"] == update_request.content


def test_update_nonexistent_document(app_client, update_request):
    """Test updating a non-existent document."""
    response = app_client.put(
        "/api/v1/documents/nonexistent_id",
        json=update_request.model_dump()
    )
    assert response.status_code == 404


def test_delete_document(app_client, sample_create_request):
    """Test deleting a document via API."""
    # Create document
    create_response = app_client.post("/api/v1/documents", json=sample_create_request.model_dump())
    document_id = create_response.json()["document_id"]

    # Delete document
    response = app_client.delete(f"/api/v1/documents/{document_id}")
    assert response.status_code == 204

    # Verify deleted
    get_response = app_client.get(f"/api/v1/documents/{document_id}")
    assert get_response.status_code == 404


def test_delete_nonexistent_document(app_client):
    """Test deleting a non-existent document."""
    response = app_client.delete("/api/v1/documents/nonexistent_id")
    assert response.status_code == 404


def test_bulk_upload(app_client, bulk_upload_request):
    """Test bulk document upload via API."""
    response = app_client.post(
        "/api/v1/documents/bulk",
        json=bulk_upload_request.model_dump()
    )
    assert response.status_code == 201

    data = response.json()
    assert data["total_submitted"] == len(bulk_upload_request.documents)
    assert data["total_created"] + data["total_failed"] == data["total_submitted"]
    assert len(data["document_ids"]) == data["total_created"]


def test_search(app_client, sample_create_request, search_request):
    """Test search via API."""
    # Create a document first
    app_client.post("/api/v1/documents", json=sample_create_request.model_dump())

    # Perform search
    response = app_client.post(
        "/api/v1/search",
        json=search_request.model_dump()
    )
    assert response.status_code == 200

    data = response.json()
    assert data["query"] == search_request.query
    assert "results" in data
    assert "execution_time_ms" in data


def test_complete_workflow(app_client, sample_create_request, update_request, search_request):
    """Test complete workflow: create → get → update → search → delete."""
    # 1. Create document
    create_response = app_client.post("/api/v1/documents", json=sample_create_request.model_dump())
    assert create_response.status_code == 201
    document_id = create_response.json()["document_id"]

    # 2. Get document
    get_response = app_client.get(f"/api/v1/documents/{document_id}")
    assert get_response.status_code == 200

    # 3. Update document
    update_response = app_client.put(
        f"/api/v1/documents/{document_id}",
        json=update_request.model_dump()
    )
    assert update_response.status_code == 200

    # 4. List documents
    list_response = app_client.get(
        "/api/v1/documents",
        params={"user_id": sample_create_request.user_id}
    )
    assert list_response.status_code == 200
    assert any(d["document_id"] == document_id for d in list_response.json())

    # 5. Search
    search_response = app_client.post("/api/v1/search", json=search_request.model_dump())
    assert search_response.status_code == 200

    # 6. Delete document
    delete_response = app_client.delete(f"/api/v1/documents/{document_id}")
    assert delete_response.status_code == 204
