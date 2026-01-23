"""
Knowledge Base Resource - MCP resource for accessing OmRAG knowledge base.

This resource enables MCP clients to browse and read documents from
the OmRAG knowledge base.
"""

import json
import logging
from typing import Any, Dict, List, Optional

from ..client import OmRAGClient, OmRAGClientError, client

logger = logging.getLogger(__name__)


class KnowledgeBaseResource:
    """
    Knowledge Base Resource implementation.

    Provides MCP resource access to documents in the OmRAG knowledge base.
    """

    def __init__(self, omrag_client: Optional[OmRAGClient] = None):
        self.client = omrag_client or client

    def get_resource_definitions(self) -> List[Dict[str, Any]]:
        """Get list of resource definitions for MCP registration."""
        return [
            {
                "uri": "omrag://knowledge-base/documents",
                "name": "Knowledge Base Documents",
                "description": "List all documents in the OmRAG knowledge base",
                "mimeType": "application/json",
            },
            {
                "uri": "omrag://knowledge-base/collections",
                "name": "Document Collections",
                "description": "List document collections/namespaces",
                "mimeType": "application/json",
            },
            {
                "uri": "omrag://knowledge-base/status",
                "name": "Knowledge Base Status",
                "description": "Get knowledge base service status",
                "mimeType": "application/json",
            },
        ]

    async def read_resource(self, uri: str) -> str:
        """
        Read a knowledge base resource.

        Args:
            uri: Resource URI

        Returns:
            Resource content as JSON string
        """
        logger.debug(f"Reading resource: {uri}")

        try:
            if uri == "omrag://knowledge-base/documents":
                return await self._list_documents()
            elif uri == "omrag://knowledge-base/collections":
                return await self._list_collections()
            elif uri == "omrag://knowledge-base/status":
                return await self._get_status()
            elif uri.startswith("omrag://knowledge-base/document/"):
                doc_id = uri.split("/")[-1]
                return await self._get_document(doc_id)
            else:
                return json.dumps({"error": f"Unknown resource: {uri}"})

        except OmRAGClientError as e:
            logger.error(f"Resource read failed: {e}")
            return json.dumps({"error": str(e)})
        except Exception as e:
            logger.exception(f"Unexpected error reading resource: {e}")
            return json.dumps({"error": str(e)})

    async def _list_documents(self) -> str:
        """List all documents in the knowledge base."""
        try:
            documents = await self.client.kb_list_documents()

            # Format for readability
            result = {
                "total": len(documents) if isinstance(documents, list) else 0,
                "documents": [],
            }

            if isinstance(documents, list):
                for doc in documents:
                    result["documents"].append(
                        {
                            "document_id": doc.get("document_id"),
                            "title": doc.get("title"),
                            "status": doc.get("status"),
                            "collection_id": doc.get("collection_id"),
                            "chunk_count": doc.get("chunk_count", 0),
                            "created_at": doc.get("created_at"),
                        }
                    )

            return json.dumps(result, indent=2)

        except Exception as e:
            return json.dumps({"error": str(e), "documents": []})

    async def _list_collections(self) -> str:
        """List document collections."""
        try:
            documents = await self.client.kb_list_documents()

            # Extract unique collections
            collections = {}
            if isinstance(documents, list):
                for doc in documents:
                    coll_id = doc.get("collection_id") or "default"
                    if coll_id not in collections:
                        collections[coll_id] = {
                            "collection_id": coll_id,
                            "document_count": 0,
                        }
                    collections[coll_id]["document_count"] += 1

            result = {
                "total": len(collections),
                "collections": list(collections.values()),
            }

            return json.dumps(result, indent=2)

        except Exception as e:
            return json.dumps({"error": str(e), "collections": []})

    async def _get_status(self) -> str:
        """Get knowledge base service status."""
        try:
            health = await self.client.check_health(
                self.client.config.services.knowledge_base
            )

            result = {
                "service": "knowledge-base",
                "url": self.client.config.services.knowledge_base,
                "status": health.get("status", "unknown"),
                "dependencies": health.get("dependencies", {}),
            }

            return json.dumps(result, indent=2)

        except Exception as e:
            return json.dumps(
                {
                    "service": "knowledge-base",
                    "status": "error",
                    "error": str(e),
                }
            )

    async def _get_document(self, document_id: str) -> str:
        """Get a specific document by ID."""
        try:
            document = await self.client.kb_get_document(document_id)
            return json.dumps(document, indent=2)
        except Exception as e:
            return json.dumps({"error": str(e), "document_id": document_id})


# Handler functions for MCP registration
async def documents_handler(uri: str) -> str:
    """MCP handler for documents resource."""
    resource = KnowledgeBaseResource()
    return await resource.read_resource(uri)


async def collections_handler(uri: str) -> str:
    """MCP handler for collections resource."""
    resource = KnowledgeBaseResource()
    return await resource.read_resource(uri)


async def status_handler(uri: str) -> str:
    """MCP handler for status resource."""
    resource = KnowledgeBaseResource()
    return await resource.read_resource(uri)
