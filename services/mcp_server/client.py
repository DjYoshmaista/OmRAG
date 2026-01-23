"""
HTTP Client for communicating with OmRAG services.

Provides async HTTP client with authentication, retry logic, and error handling.
"""

import asyncio
import logging
from typing import Any, Dict, List, Optional

import httpx

from .config import MCPServerConfig, config

logger = logging.getLogger(__name__)


class OmRAGClientError(Exception):
    """Base exception for OmRAG client errors."""

    def __init__(
        self,
        message: str,
        status_code: Optional[int] = None,
        details: Optional[Dict] = None,
    ):
        super().__init__(message)
        self.status_code = status_code
        self.details = details or {}


class OmRAGClient:
    """
    Async HTTP client for OmRAG services.

    Handles authentication, retries, and error handling for all OmRAG service calls.
    """

    def __init__(self, cfg: Optional[MCPServerConfig] = None):
        self.config = cfg or config
        self._client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client."""
        if self._client is None or self._client.is_closed:
            headers = {"Content-Type": "application/json"}
            if self.config.auth_token:
                headers["Authorization"] = f"Bearer {self.config.auth_token}"

            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(
                    connect=self.config.connect_timeout,
                    read=self.config.request_timeout,
                    write=self.config.request_timeout,
                    pool=self.config.request_timeout,
                ),
                headers=headers,
            )
        return self._client

    async def close(self):
        """Close the HTTP client."""
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    async def _request(
        self,
        method: str,
        url: str,
        json: Optional[Dict] = None,
        params: Optional[Dict] = None,
        retries: int = 3,
    ) -> Dict[str, Any]:
        """
        Make HTTP request with retry logic.

        Args:
            method: HTTP method (GET, POST, etc.)
            url: Full URL to request
            json: JSON body for POST/PUT requests
            params: Query parameters
            retries: Number of retries on failure

        Returns:
            Response JSON as dictionary

        Raises:
            OmRAGClientError: On request failure
        """
        client = await self._get_client()
        last_error = None

        for attempt in range(retries):
            try:
                response = await client.request(
                    method=method,
                    url=url,
                    json=json,
                    params=params,
                )

                if response.status_code >= 400:
                    error_detail = response.text
                    try:
                        error_detail = response.json()
                    except Exception:
                        pass

                    raise OmRAGClientError(
                        f"Request failed with status {response.status_code}",
                        status_code=response.status_code,
                        details={"error": error_detail, "url": url},
                    )

                return response.json()

            except httpx.TimeoutException as e:
                last_error = OmRAGClientError(
                    f"Request timeout: {e}", details={"url": url}
                )
                logger.warning(
                    f"Request timeout (attempt {attempt + 1}/{retries}): {url}"
                )

            except httpx.ConnectError as e:
                last_error = OmRAGClientError(
                    f"Connection error: {e}", details={"url": url}
                )
                logger.warning(
                    f"Connection error (attempt {attempt + 1}/{retries}): {url}"
                )

            except OmRAGClientError:
                raise

            except Exception as e:
                last_error = OmRAGClientError(
                    f"Unexpected error: {e}", details={"url": url}
                )
                logger.error(f"Unexpected error: {e}")

            # Exponential backoff
            if attempt < retries - 1:
                await asyncio.sleep(2**attempt)

        raise last_error or OmRAGClientError("Request failed after retries")

    # ============================================================================
    # Knowledge Base Service
    # ============================================================================

    async def kb_search(
        self,
        query: str,
        collection_id: Optional[str] = None,
        user_id: str = "mcp_user",
        top_k: Optional[int] = None,
        min_score: Optional[float] = None,
        filters: Optional[Dict] = None,
    ) -> Dict[str, Any]:
        """
        Search knowledge base using semantic similarity.

        Args:
            query: Search query text
            collection_id: Optional collection to search within
            user_id: User ID for the search
            top_k: Number of results to return
            min_score: Minimum similarity score threshold
            filters: Additional metadata filters

        Returns:
            Search results with chunks and scores
        """
        url = f"{self.config.services.knowledge_base}/api/v1/search"

        payload = {
            "query": query,
            "user_id": user_id,
            "top_k": top_k or self.config.default_top_k,
            "min_score": min_score or self.config.default_min_score,
        }

        if collection_id:
            payload["collection_id"] = collection_id
        if filters:
            payload["filters"] = filters

        return await self._request("POST", url, json=payload)

    async def kb_create_document(
        self,
        title: str,
        content: str,
        user_id: str = "mcp_user",
        collection_id: Optional[str] = None,
        metadata: Optional[Dict] = None,
        chunking_strategy: str = "semantic",
        chunk_size: int = 512,
        chunk_overlap: int = 50,
    ) -> Dict[str, Any]:
        """
        Create a new document in the knowledge base.

        Args:
            title: Document title
            content: Document content
            user_id: Owner user ID
            collection_id: Optional collection to add to
            metadata: Additional metadata
            chunking_strategy: Chunking strategy (fixed_size, semantic, sliding_window, recursive)
            chunk_size: Target chunk size
            chunk_overlap: Overlap between chunks

        Returns:
            Created document details
        """
        url = f"{self.config.services.knowledge_base}/api/v1/documents"

        payload = {
            "user_id": user_id,
            "title": title,
            "content": content,
            "chunking_config": {
                "strategy": chunking_strategy,
                "chunk_size": chunk_size,
                "chunk_overlap": chunk_overlap,
            },
        }

        if collection_id:
            payload["collection_id"] = collection_id
        if metadata:
            payload["metadata"] = metadata

        return await self._request("POST", url, json=payload)

    async def kb_list_documents(
        self,
        user_id: str = "mcp_user",
        collection_id: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """List documents in knowledge base."""
        url = f"{self.config.services.knowledge_base}/api/v1/documents"
        params = {"user_id": user_id}
        if collection_id:
            params["collection_id"] = collection_id

        return await self._request("GET", url, params=params)

    async def kb_get_document(self, document_id: str) -> Dict[str, Any]:
        """Get a specific document by ID."""
        url = f"{self.config.services.knowledge_base}/api/v1/documents/{document_id}"
        return await self._request("GET", url)

    async def kb_delete_document(self, document_id: str) -> None:
        """Delete a document."""
        url = f"{self.config.services.knowledge_base}/api/v1/documents/{document_id}"
        await self._request("DELETE", url)

    # ============================================================================
    # Episodic Memory Service
    # ============================================================================

    async def episodic_search(
        self,
        query: str,
        top_k: Optional[int] = None,
        min_similarity: float = 0.5,
    ) -> Dict[str, Any]:
        """
        Search episodic memory for similar past experiences.

        Args:
            query: Search query
            top_k: Number of results
            min_similarity: Minimum similarity threshold

        Returns:
            List of similar episodes
        """
        url = f"{self.config.services.episodic_memory}/api/v1/episodes/search"

        payload = {
            "query_text": query,
            "top_k": top_k or self.config.default_top_k,
            "min_similarity": min_similarity,
        }

        return await self._request("POST", url, json=payload)

    async def episodic_get(self, episode_id: str) -> Dict[str, Any]:
        """Get a specific episode by ID."""
        url = f"{self.config.services.episodic_memory}/api/v1/episodes/{episode_id}"
        return await self._request("GET", url)

    # ============================================================================
    # Semantic Memory Service
    # ============================================================================

    async def semantic_search(
        self,
        query: str,
        top_k: Optional[int] = None,
        min_similarity: float = 0.5,
    ) -> Dict[str, Any]:
        """
        Search semantic memory for relevant principles/patterns.

        Args:
            query: Search query
            top_k: Number of results
            min_similarity: Minimum similarity threshold

        Returns:
            List of relevant principles
        """
        url = f"{self.config.services.semantic_memory}/api/v1/principles/search"

        payload = {
            "query_text": query,
            "top_k": top_k or self.config.default_top_k,
            "min_similarity": min_similarity,
        }

        return await self._request("POST", url, json=payload)

    async def semantic_get(self, principle_id: str) -> Dict[str, Any]:
        """Get a specific principle by ID."""
        url = f"{self.config.services.semantic_memory}/api/v1/principles/{principle_id}"
        return await self._request("GET", url)

    # ============================================================================
    # Meta-Planner Service
    # ============================================================================

    async def generate_plan(
        self,
        problem_description: str,
        context: Optional[Dict] = None,
        use_memory: bool = True,
    ) -> Dict[str, Any]:
        """
        Generate an execution plan for a problem.

        Args:
            problem_description: Description of the problem to solve
            context: Additional context information
            use_memory: Whether to use memory retrieval for context

        Returns:
            Generated plan with steps
        """
        url = f"{self.config.services.meta_planner}/api/v1/plans/generate"

        payload = {
            "problem_description": problem_description,
            "use_memory_retrieval": use_memory,
        }

        if context:
            payload["context"] = context

        return await self._request("POST", url, json=payload)

    # ============================================================================
    # Health Checks
    # ============================================================================

    async def check_health(self, service_url: str) -> Dict[str, Any]:
        """Check health of a service."""
        url = f"{service_url}/health"
        try:
            return await self._request("GET", url, retries=1)
        except OmRAGClientError as e:
            return {"status": "unhealthy", "error": str(e)}

    async def check_all_services(self) -> Dict[str, Dict[str, Any]]:
        """Check health of all OmRAG services."""
        services = {
            "knowledge_base": self.config.services.knowledge_base,
            "episodic_memory": self.config.services.episodic_memory,
            "semantic_memory": self.config.services.semantic_memory,
            "meta_planner": self.config.services.meta_planner,
            "embedding": self.config.services.embedding,
            "auth": self.config.services.auth,
        }

        results = {}
        for name, url in services.items():
            results[name] = await self.check_health(url)

        return results


# Global client instance
client = OmRAGClient()
