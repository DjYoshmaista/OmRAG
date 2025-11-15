"""
Episodic Memory Service - Main Entry Point

Provides HTTP API for storing and retrieving task execution episodes.
"""

import asyncio
import logging
from typing import Optional

from aiohttp import web
import structlog
import numpy as np

from config import load_config
from episodic_memory import EpisodicMemory

# Import Protocol Buffer schemas
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../shared/schemas/python"))
from episode_pb2 import Episode, EpisodeFilter, SearchEpisodesRequest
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


class EpisodicMemoryService:
    """Main service class for Episodic Memory API."""

    def __init__(self):
        self.config = load_config()
        self.episodic_memory = EpisodicMemory(self.config)
        self.app = web.Application()
        self._setup_routes()

    def _setup_routes(self):
        """Setup HTTP routes."""
        self.app.router.add_get("/health", self.health_check)
        self.app.router.add_post("/episodes", self.store_episode)
        self.app.router.add_get("/episodes/{id}", self.get_episode)
        self.app.router.add_post("/episodes/search", self.search_episodes)
        self.app.router.add_delete("/episodes/{id}", self.delete_episode)
        self.app.router.add_get("/statistics", self.get_statistics)

    async def health_check(self, request: web.Request) -> web.Response:
        """Health check endpoint."""
        return web.json_response({
            "status": "healthy",
            "service": "episodic_memory",
            "version": "0.1.0",
            "collection": self.config.collection.name,
        })

    async def store_episode(self, request: web.Request) -> web.Response:
        """Store a new episode."""
        try:
            data = await request.json()

            # Parse JSON to Episode protobuf
            episode = ParseDict(data, Episode())

            # Store episode
            episode_id = await self.episodic_memory.store_episode(episode)

            return web.json_response({
                "id": episode_id,
                "status": "stored",
            })

        except Exception as e:
            logger.error("Error storing episode", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_episode(self, request: web.Request) -> web.Response:
        """Get an episode by ID."""
        try:
            episode_id = request.match_info["id"]

            episode = await self.episodic_memory.get_episode(episode_id)

            if episode is None:
                return web.json_response(
                    {"error": "Episode not found"},
                    status=404,
                )

            # Convert to JSON
            episode_dict = MessageToDict(episode)

            return web.json_response(episode_dict)

        except Exception as e:
            logger.error("Error getting episode", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def search_episodes(self, request: web.Request) -> web.Response:
        """Search for similar episodes."""
        try:
            data = await request.json()

            query_text = data.get("query_text")
            query_embedding = data.get("query_embedding")
            top_k = data.get("top_k", self.config.default_top_k)
            filters_dict = data.get("filters")

            # Parse filters if provided
            filters = None
            if filters_dict:
                filters = ParseDict(filters_dict, EpisodeFilter())

            # Convert embedding to numpy if provided
            if query_embedding:
                query_embedding = np.array(query_embedding, dtype=np.float32)

            # Search
            results = await self.episodic_memory.search_episodes(
                query_text=query_text,
                query_embedding=query_embedding,
                top_k=top_k,
                filters=filters,
            )

            # Convert episodes to JSON
            response_results = []
            for result in results:
                episode_dict = MessageToDict(result["episode"])
                response_results.append({
                    "episode": episode_dict,
                    "score": result["score"],
                    "id": result["id"],
                })

            return web.json_response({
                "results": response_results,
                "count": len(response_results),
            })

        except Exception as e:
            logger.error("Error searching episodes", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def delete_episode(self, request: web.Request) -> web.Response:
        """Delete an episode."""
        try:
            episode_id = request.match_info["id"]

            deleted = await self.episodic_memory.delete_episode(episode_id)

            return web.json_response({
                "deleted": deleted,
                "id": episode_id,
            })

        except Exception as e:
            logger.error("Error deleting episode", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def get_statistics(self, request: web.Request) -> web.Response:
        """Get collection statistics."""
        try:
            stats = await self.episodic_memory.get_statistics()

            return web.json_response(stats)

        except Exception as e:
            logger.error("Error getting statistics", error=str(e))
            return web.json_response(
                {"error": str(e)},
                status=500,
            )

    async def start(self):
        """Start the service."""
        await self.episodic_memory.connect()
        logger.info(
            "Episodic Memory Service starting",
            host=self.config.host,
            port=self.config.port,
        )

    async def stop(self):
        """Stop the service."""
        await self.episodic_memory.disconnect()
        logger.info("Episodic Memory Service stopped")

    def run(self):
        """Run the service."""
        async def start_app():
            await self.start()
            runner = web.AppRunner(self.app)
            await runner.setup()
            site = web.TCPSite(runner, self.config.host, self.config.port)
            await site.start()
            logger.info(
                "Episodic Memory Service running",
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
    service = EpisodicMemoryService()
    service.run()


if __name__ == "__main__":
    main()
