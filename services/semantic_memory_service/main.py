"""
Semantic Memory Service - Main Entry Point

Provides HTTP API for storing and retrieving abstracted principles and patterns.
"""

import asyncio
import logging

from aiohttp import web
import structlog
import numpy as np

from config import load_config
from semantic_memory import SemanticMemory

# Import Protocol Buffer schemas
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../shared/schemas/python"))
from principle_pb2 import Principle
from google.protobuf.json_format import MessageToDict, ParseDict


# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer(),
    ]
)
logger = structlog.get_logger()


class SemanticMemoryService:
    """Main service class for Semantic Memory API."""

    def __init__(self):
        self.config = load_config()
        self.semantic_memory = SemanticMemory(self.config)
        self.app = web.Application()
        self._setup_routes()

    def _setup_routes(self):
        """Setup HTTP routes."""
        self.app.router.add_get("/health", self.health_check)
        self.app.router.add_post("/principles", self.store_principle)
        self.app.router.add_get("/principles/{id}", self.get_principle)
        self.app.router.add_post("/principles/search", self.search_principles)
        self.app.router.add_delete("/principles/{id}", self.delete_principle)
        self.app.router.add_post("/principles/{id}/use", self.update_usage)
        self.app.router.add_get("/principles/domain/{domain}", self.list_by_domain)
        self.app.router.add_get("/statistics", self.get_statistics)

    async def health_check(self, request: web.Request) -> web.Response:
        """Health check endpoint."""
        return web.json_response({
            "status": "healthy",
            "service": "semantic_memory",
            "version": "0.1.0",
            "collection": self.config.collection.name,
        })

    async def store_principle(self, request: web.Request) -> web.Response:
        """Store a new principle."""
        try:
            data = await request.json()

            # Parse JSON to Principle protobuf
            principle = ParseDict(data, Principle())

            # Store principle
            principle_id = await self.semantic_memory.store_principle(principle)

            return web.json_response({
                "id": principle_id,
                "status": "stored",
            })

        except Exception as e:
            logger.error("Error storing principle", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_principle(self, request: web.Request) -> web.Response:
        """Get a principle by ID."""
        try:
            principle_id = request.match_info["id"]

            principle = await self.semantic_memory.get_principle(principle_id)

            if principle is None:
                return web.json_response(
                    {"error": "Principle not found"},
                    status=404,
                )

            # Convert to JSON
            principle_dict = MessageToDict(principle)

            return web.json_response(principle_dict)

        except Exception as e:
            logger.error("Error getting principle", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def search_principles(self, request: web.Request) -> web.Response:
        """Search for relevant principles."""
        try:
            data = await request.json()

            query_text = data.get("query_text")
            query_embedding = data.get("query_embedding")
            top_k = data.get("top_k", self.config.default_top_k)
            domain = data.get("domain")
            category = data.get("category")
            min_confidence = data.get("min_confidence")

            # Convert embedding to numpy if provided
            if query_embedding:
                query_embedding = np.array(query_embedding, dtype=np.float32)

            # Search
            results = await self.semantic_memory.search_principles(
                query_text=query_text,
                query_embedding=query_embedding,
                top_k=top_k,
                domain=domain,
                category=category,
                min_confidence=min_confidence,
            )

            # Convert principles to JSON
            response_results = []
            for result in results:
                principle_dict = MessageToDict(result["principle"])
                response_results.append({
                    "principle": principle_dict,
                    "score": result["score"],
                    "id": result["id"],
                })

            return web.json_response({
                "results": response_results,
                "count": len(response_results),
            })

        except Exception as e:
            logger.error("Error searching principles", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def delete_principle(self, request: web.Request) -> web.Response:
        """Delete a principle."""
        try:
            principle_id = request.match_info["id"]

            deleted = await self.semantic_memory.delete_principle(principle_id)

            return web.json_response({
                "deleted": deleted,
                "id": principle_id,
            })

        except Exception as e:
            logger.error("Error deleting principle", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def update_usage(self, request: web.Request) -> web.Response:
        """Update usage count for a principle."""
        try:
            principle_id = request.match_info["id"]

            updated = await self.semantic_memory.update_usage(principle_id)

            return web.json_response({
                "updated": updated,
                "id": principle_id,
            })

        except Exception as e:
            logger.error("Error updating usage", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def list_by_domain(self, request: web.Request) -> web.Response:
        """List principles by domain."""
        try:
            domain = request.match_info["domain"]
            limit = int(request.query.get("limit", 100))

            principles = await self.semantic_memory.list_by_domain(domain, limit)

            # Convert to JSON
            principles_dicts = [MessageToDict(p) for p in principles]

            return web.json_response({
                "principles": principles_dicts,
                "count": len(principles_dicts),
                "domain": domain,
            })

        except Exception as e:
            logger.error("Error listing by domain", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_statistics(self, request: web.Request) -> web.Response:
        """Get collection statistics."""
        try:
            stats = await self.semantic_memory.get_statistics()

            return web.json_response(stats)

        except Exception as e:
            logger.error("Error getting statistics", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def start(self):
        """Start the service."""
        await self.semantic_memory.connect()
        logger.info(
            "Semantic Memory Service starting",
            host=self.config.host,
            port=self.config.port,
        )

    async def stop(self):
        """Stop the service."""
        await self.semantic_memory.disconnect()
        logger.info("Semantic Memory Service stopped")

    def run(self):
        """Run the service."""
        async def start_app():
            await self.start()
            runner = web.AppRunner(self.app)
            await runner.setup()
            site = web.TCPSite(runner, self.config.host, self.config.port)
            await site.start()
            logger.info(
                "Semantic Memory Service running",
                host=self.config.host,
                port=self.config.port,
            )
            # Keep running
            await asyncio.Event().wait()

        try:
            asyncio.run(start_app())
        except KeyboardInterrupt:
            logger.info("Shutting down...")
        finally:
            asyncio.run(self.stop())


def main():
    """Main entry point."""
    service = SemanticMemoryService()
    service.run()


if __name__ == "__main__":
    main()
