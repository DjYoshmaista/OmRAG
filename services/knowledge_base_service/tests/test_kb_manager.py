"""
Tests for KnowledgeBaseManager business logic.

✓ FUNCTIONAL - Comprehensive manager tests with Redis
"""
import pytest
import asyncio
from services.knowledge_base_service.models import DocumentStatus


@pytest.mark.asyncio
async def test_create_and_get_document(kb_manager, sample_create_request):
    """Test creating and retrieving a document."""
    created = await kb_manager.create_document(sample_create_request)

    assert created.document_id is not None
    assert created.user_id == sample_create_request.user_id
    assert created.title == sample_create_request.title
    assert created.status == DocumentStatus.PENDING

    retrieved = await kb_manager.get_document(created.document_id)
    assert retrieved is not None
    assert retrieved.document_id == created.document_id


@pytest.mark.asyncio
async def test_list_documents(kb_manager, sample_create_request, minimal_create_request):
    """Test listing documents for a user."""
    doc1 = await kb_manager.create_document(sample_create_request)
    doc2 = await kb_manager.create_document(minimal_create_request)

    documents = await kb_manager.list_documents(sample_create_request.user_id)

    # Should find doc1
    doc_ids = [d.document_id for d in documents]
    assert doc1.document_id in doc_ids


@pytest.mark.asyncio
async def test_list_documents_with_collection_filter(kb_manager, sample_create_request):
    """Test filtering documents by collection."""
    doc = await kb_manager.create_document(sample_create_request)

    documents = await kb_manager.list_documents(
        user_id=sample_create_request.user_id,
        collection_id=sample_create_request.collection_id
    )

    assert len(documents) >= 1
    assert all(d.collection_id == sample_create_request.collection_id for d in documents)


@pytest.mark.asyncio
async def test_update_document(kb_manager, sample_create_request, update_request):
    """Test updating a document."""
    doc = await kb_manager.create_document(sample_create_request)

    updated = await kb_manager.update_document(doc.document_id, update_request)

    assert updated.title == update_request.title
    assert updated.content == update_request.content


@pytest.mark.asyncio
async def test_update_nonexistent_document(kb_manager, update_request):
    """Test updating a non-existent document."""
    with pytest.raises(ValueError, match="not found"):
        await kb_manager.update_document("nonexistent_id", update_request)


@pytest.mark.asyncio
async def test_delete_document(kb_manager, sample_create_request):
    """Test deleting a document."""
    doc = await kb_manager.create_document(sample_create_request)

    deleted = await kb_manager.delete_document(doc.document_id)
    assert deleted is True

    retrieved = await kb_manager.get_document(doc.document_id)
    assert retrieved is None


@pytest.mark.asyncio
async def test_delete_nonexistent_document(kb_manager):
    """Test deleting a non-existent document."""
    deleted = await kb_manager.delete_document("nonexistent_id")
    assert deleted is False


@pytest.mark.asyncio
async def test_document_processing(kb_manager, sample_create_request):
    """Test that document is processed asynchronously."""
    doc = await kb_manager.create_document(sample_create_request)

    # Wait for processing
    await asyncio.sleep(2)

    updated_doc = await kb_manager.get_document(doc.document_id)
    # Status should have changed from PENDING
    assert updated_doc.status in [DocumentStatus.PROCESSING, DocumentStatus.INDEXED, DocumentStatus.FAILED]


@pytest.mark.asyncio
async def test_bulk_upload(kb_manager, bulk_upload_request):
    """Test bulk document upload."""
    response = await kb_manager.bulk_upload(bulk_upload_request)

    assert response.total_submitted == len(bulk_upload_request.documents)
    assert response.total_created >= 0
    assert response.total_created + response.total_failed == response.total_submitted
    assert len(response.document_ids) == response.total_created


@pytest.mark.asyncio
async def test_search(kb_manager, sample_create_request, search_request):
    """Test search functionality."""
    # Create a document first
    await kb_manager.create_document(sample_create_request)

    # Search (with mock data)
    response = await kb_manager.search(search_request)

    assert response.query == search_request.query
    assert response.total_results >= 0
    assert response.execution_time_ms > 0


@pytest.mark.asyncio
async def test_document_size_validation(kb_manager):
    """Test document size validation."""
    from services.knowledge_base_service.conf import confClass as Config
    from services.knowledge_base_service.models import CreateDocumentRequest

    # Create document exceeding size limit
    large_content = "X" * (Config.MAX_DOCUMENT_SIZE_MB * 1024 * 1024 + 1000)
    request = CreateDocumentRequest(
        user_id="test_user",
        title="Too Large",
        content=large_content
    )

    with pytest.raises(ValueError, match="exceeds maximum"):
        await kb_manager.create_document(request)
