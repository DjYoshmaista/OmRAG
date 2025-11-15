"""
Web Tools

Handles web search and web page fetching.
"""

import httpx
from typing import Dict, Any
from .base import Tool, ToolResult


class WebFetchTool(Tool):
    """Fetch content from a web URL."""

    @property
    def name(self) -> str:
        return "web_fetch"

    @property
    def description(self) -> str:
        return "Fetch content from a web URL"

    @property
    def enabled(self) -> bool:
        return self.config.tool.enable_web_fetch

    async def execute(self, parameters: Dict[str, Any]) -> ToolResult:
        """Execute web fetch."""
        url = parameters.get("url", "")

        if not url:
            return ToolResult(
                success=False,
                output=None,
                error="No URL provided"
            )

        # Basic URL validation
        if not url.startswith(("http://", "https://")):
            return ToolResult(
                success=False,
                output=None,
                error="Invalid URL: must start with http:// or https://"
            )

        try:
            async with httpx.AsyncClient(timeout=self.config.tool.web_timeout) as client:
                response = await client.get(url)
                response.raise_for_status()

                # Check response size
                content_length = len(response.content)
                max_size_bytes = self.config.tool.max_web_response_size_mb * 1024 * 1024

                if content_length > max_size_bytes:
                    return ToolResult(
                        success=False,
                        output=None,
                        error=f"Response too large: {content_length / (1024*1024):.2f}MB"
                    )

                # Get text content
                content = response.text

                self.logger.info(
                    "web_fetch_success",
                    url=url,
                    status_code=response.status_code,
                    content_length=content_length
                )

                return ToolResult(
                    success=True,
                    output=content,
                    metadata={
                        "url": url,
                        "status_code": response.status_code,
                        "content_length": content_length,
                        "content_type": response.headers.get("content-type", "")
                    }
                )

        except httpx.TimeoutException:
            return ToolResult(
                success=False,
                output=None,
                error=f"Request timed out after {self.config.tool.web_timeout}s"
            )
        except httpx.HTTPStatusError as e:
            return ToolResult(
                success=False,
                output=None,
                error=f"HTTP error {e.response.status_code}: {e.response.reason_phrase}"
            )
        except Exception as e:
            self.logger.error("web_fetch_error", url=url, error=str(e))
            return ToolResult(
                success=False,
                output=None,
                error=f"Fetch failed: {str(e)}"
            )


class WebSearchTool(Tool):
    """Search the web (mock implementation - would integrate with real search API)."""

    @property
    def name(self) -> str:
        return "web_search"

    @property
    def description(self) -> str:
        return "Search the web for information"

    @property
    def enabled(self) -> bool:
        return self.config.tool.enable_web_search

    async def execute(self, parameters: Dict[str, Any]) -> ToolResult:
        """Execute web search."""
        query = parameters.get("query", "")
        num_results = parameters.get("num_results", 5)

        if not query:
            return ToolResult(
                success=False,
                output=None,
                error="No search query provided"
            )

        # NOTE: This is a mock implementation
        # In production, integrate with Google Custom Search API, Bing API, etc.

        self.logger.info(
            "web_search_executed",
            query=query,
            num_results=num_results
        )

        # Mock results
        results = [
            {
                "title": f"Result {i+1} for: {query}",
                "url": f"https://example.com/result{i+1}",
                "snippet": f"This is a search result snippet for query: {query}. Result number {i+1}."
            }
            for i in range(num_results)
        ]

        return ToolResult(
            success=True,
            output=results,
            metadata={
                "query": query,
                "num_results": len(results),
                "provider": "mock"
            }
        )
