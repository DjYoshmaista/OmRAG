"""
Working Memory Manager - Redis-backed short-term memory storage.

Manages ephemeral session state including:
- Current conversation context
- Active plan state
- Intermediate execution results
- Tool call history
- User session metadata
"""

import logging
from typing import Any, Optional, Dict, List
import json
import zlib
import time

import redis.asyncio as redis
import msgpack

from .config import ServiceConfig


logger = logging.getLogger(__name__)


class WorkingMemory:
    """
    Working Memory Manager.

    Provides short-term, session-scoped storage with automatic expiration.
    Uses Redis for fast access and persistence.
    """

    def __init__(self, config: ServiceConfig):
        self.config = config
        self.redis_client: Optional[redis.Redis] = None
        self._key_prefix = config.session.key_prefix

    async def connect(self) -> None:
        """Establish connection to Redis."""
        logger.info(
            f"Connecting to Redis at {self.config.redis.host}:{self.config.redis.port}"
        )

        self.redis_client = await redis.Redis(
            host=self.config.redis.host,
            port=self.config.redis.port,
            db=self.config.redis.db,
            password=self.config.redis.password,
            max_connections=self.config.redis.max_connections,
            socket_timeout=self.config.redis.socket_timeout,
            socket_connect_timeout=self.config.redis.socket_connect_timeout,
            retry_on_timeout=self.config.redis.retry_on_timeout,
            decode_responses=False,  # We handle encoding/decoding
        )

        # Test connection
        await self.redis_client.ping()
        logger.info("Successfully connected to Redis")

    async def disconnect(self) -> None:
        """Close connection to Redis."""
        if self.redis_client:
            await self.redis_client.close()
            logger.info("Disconnected from Redis")

    def _make_key(self, session_id: str, key: str) -> str:
        """Create namespaced key."""
        return f"{self._key_prefix}{session_id}:{key}"

    def _serialize(self, data: Any) -> bytes:
        """Serialize data with optional compression."""
        # Use msgpack for efficient serialization
        serialized = msgpack.packb(data, use_bin_type=True)

        # Compress if enabled and data is large enough
        if (self.config.enable_compression and
            len(serialized) > self.config.compression_threshold):
            compressed = zlib.compress(serialized)
            # Add marker byte to indicate compression
            return b'\x01' + compressed

        # No compression marker
        return b'\x00' + serialized

    def _deserialize(self, data: bytes) -> Any:
        """Deserialize data with optional decompression."""
        if not data:
            return None

        # Check compression marker
        is_compressed = data[0] == 1
        payload = data[1:]

        if is_compressed:
            payload = zlib.decompress(payload)

        return msgpack.unpackb(payload, raw=False)

    async def set(
        self,
        session_id: str,
        key: str,
        value: Any,
        ttl: Optional[int] = None,
    ) -> bool:
        """
        Set a value in working memory.

        Args:
            session_id: Session identifier
            key: Key within the session
            value: Value to store (any JSON-serializable type)
            ttl: Time to live in seconds (uses default if None)

        Returns:
            True if successful
        """
        if not self.redis_client:
            raise RuntimeError("Not connected to Redis")

        redis_key = self._make_key(session_id, key)
        serialized = self._serialize(value)

        if ttl is None:
            ttl = self.config.session.default_ttl

        await self.redis_client.setex(redis_key, ttl, serialized)
        logger.debug(f"Set {redis_key} with TTL {ttl}s")

        return True

    async def get(
        self,
        session_id: str,
        key: str,
    ) -> Optional[Any]:
        """
        Get a value from working memory.

        Args:
            session_id: Session identifier
            key: Key within the session

        Returns:
            Value if found, None otherwise
        """
        if not self.redis_client:
            raise RuntimeError("Not connected to Redis")

        redis_key = self._make_key(session_id, key)
        data = await self.redis_client.get(redis_key)

        if data is None:
            logger.debug(f"Key not found: {redis_key}")
            return None

        value = self._deserialize(data)
        logger.debug(f"Retrieved {redis_key}")

        return value

    async def delete(
        self,
        session_id: str,
        key: str,
    ) -> bool:
        """
        Delete a value from working memory.

        Args:
            session_id: Session identifier
            key: Key within the session

        Returns:
            True if key existed and was deleted
        """
        if not self.redis_client:
            raise RuntimeError("Not connected to Redis")

        redis_key = self._make_key(session_id, key)
        result = await self.redis_client.delete(redis_key)

        logger.debug(f"Deleted {redis_key}")
        return result > 0

    async def exists(
        self,
        session_id: str,
        key: str,
    ) -> bool:
        """
        Check if a key exists in working memory.

        Args:
            session_id: Session identifier
            key: Key within the session

        Returns:
            True if key exists
        """
        if not self.redis_client:
            raise RuntimeError("Not connected to Redis")

        redis_key = self._make_key(session_id, key)
        result = await self.redis_client.exists(redis_key)

        return result > 0

    async def get_all(
        self,
        session_id: str,
    ) -> Dict[str, Any]:
        """
        Get all keys and values for a session.

        Args:
            session_id: Session identifier

        Returns:
            Dictionary of all key-value pairs
        """
        if not self.redis_client:
            raise RuntimeError("Not connected to Redis")

        pattern = self._make_key(session_id, "*")
        keys = []

        # Use SCAN for better performance with large datasets
        async for key in self.redis_client.scan_iter(match=pattern):
            keys.append(key)

        result = {}
        if keys:
            # Get all values in a pipeline for efficiency
            pipe = self.redis_client.pipeline()
            for key in keys:
                pipe.get(key)
            values = await pipe.execute()

            # Extract key names and deserialize
            prefix = self._make_key(session_id, "")
            for key, value in zip(keys, values):
                if value is not None:
                    key_name = key.decode('utf-8').replace(prefix, "")
                    result[key_name] = self._deserialize(value)

        return result

    async def clear_session(
        self,
        session_id: str,
    ) -> int:
        """
        Clear all data for a session.

        Args:
            session_id: Session identifier

        Returns:
            Number of keys deleted
        """
        if not self.redis_client:
            raise RuntimeError("Not connected to Redis")

        pattern = self._make_key(session_id, "*")
        keys = []

        async for key in self.redis_client.scan_iter(match=pattern):
            keys.append(key)

        if keys:
            count = await self.redis_client.delete(*keys)
            logger.info(f"Cleared {count} keys for session {session_id}")
            return count

        return 0

    async def extend_ttl(
        self,
        session_id: str,
        key: str,
        ttl: int,
    ) -> bool:
        """
        Extend the TTL of a key.

        Args:
            session_id: Session identifier
            key: Key within the session
            ttl: New TTL in seconds

        Returns:
            True if successful
        """
        if not self.redis_client:
            raise RuntimeError("Not connected to Redis")

        redis_key = self._make_key(session_id, key)
        result = await self.redis_client.expire(redis_key, ttl)

        return result > 0

    async def get_ttl(
        self,
        session_id: str,
        key: str,
    ) -> int:
        """
        Get remaining TTL of a key.

        Args:
            session_id: Session identifier
            key: Key within the session

        Returns:
            Remaining TTL in seconds, -1 if no TTL, -2 if key doesn't exist
        """
        if not self.redis_client:
            raise RuntimeError("Not connected to Redis")

        redis_key = self._make_key(session_id, key)
        ttl = await self.redis_client.ttl(redis_key)

        return ttl

    async def append_to_list(
        self,
        session_id: str,
        key: str,
        value: Any,
        max_length: Optional[int] = None,
        ttl: Optional[int] = None,
    ) -> int:
        """
        Append a value to a list in working memory.

        Args:
            session_id: Session identifier
            key: Key within the session
            value: Value to append
            max_length: Maximum list length (oldest items removed if exceeded)
            ttl: Time to live in seconds

        Returns:
            New length of the list
        """
        if not self.redis_client:
            raise RuntimeError("Not connected to Redis")

        redis_key = self._make_key(session_id, key)
        serialized = self._serialize(value)

        # Push to list
        length = await self.redis_client.rpush(redis_key, serialized)

        # Trim if max_length specified
        if max_length and length > max_length:
            await self.redis_client.ltrim(redis_key, -max_length, -1)
            length = max_length

        # Set TTL if specified
        if ttl:
            await self.redis_client.expire(redis_key, ttl)
        elif ttl is None:
            await self.redis_client.expire(redis_key, self.config.session.default_ttl)

        return length

    async def get_list(
        self,
        session_id: str,
        key: str,
        start: int = 0,
        end: int = -1,
    ) -> List[Any]:
        """
        Get a list from working memory.

        Args:
            session_id: Session identifier
            key: Key within the session
            start: Start index (0-based)
            end: End index (-1 for all)

        Returns:
            List of values
        """
        if not self.redis_client:
            raise RuntimeError("Not connected to Redis")

        redis_key = self._make_key(session_id, key)
        items = await self.redis_client.lrange(redis_key, start, end)

        return [self._deserialize(item) for item in items]

    async def health_check(self) -> Dict[str, Any]:
        """
        Perform health check.

        Returns:
            Health status information
        """
        if not self.redis_client:
            return {"status": "unhealthy", "error": "Not connected"}

        try:
            start = time.time()
            await self.redis_client.ping()
            latency = (time.time() - start) * 1000  # Convert to ms

            info = await self.redis_client.info("memory")

            return {
                "status": "healthy",
                "latency_ms": round(latency, 2),
                "used_memory_mb": round(info["used_memory"] / 1024 / 1024, 2),
                "connected_clients": info.get("connected_clients", 0),
            }
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return {
                "status": "unhealthy",
                "error": str(e),
            }
