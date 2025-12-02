"""
Multi-layer caching implementation with L1 (in-memory) and L2 (Redis) tiers.
"""

import hashlib
import time
import zlib
from collections import OrderedDict
from typing import Any, Optional, Dict, List, Tuple
import logging
import redis.asyncio as aioredis
import msgpack
import structlog
from cache_config import ServiceConfig

logger = structlog.get_logger()

class LRUCache:
    """
    Simple LRU cache implementation for L1 tier.

    Uses OrderedDict for efficient LRU eviction.
    """

    def __init__(self, max_size: int, ttl: int):
        self.max_size = max_size
        self.ttl = ttl
        self.cache: OrderedDict = OrderedDict()
        self.access_times: Dict[str, float] = {}
        self.hit_count = 0
        self.miss_count = 0

    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if key not in self.cache:
            self.miss_count += 1
            return None

        # Check TTL
        if self.access_times.get(key, 0) + self.ttl < time.time():
            # Expired
            del self.cache[key]
            del self.access_times[key]
            self.miss_count += 1
            return None

        # Move to end (most recently used)
        self.cache.move_to_end(key)
        self.access_times[key] = time.time()
        self.hit_count += 1
        return self.cache[key]

    def set(self, key: str, value: Any) -> None:
        """Set value in cache."""
        if key in self.cache:
            self.cache[key] = value  # Update the value
            self.cache.move_to_end(key)
        else:
            self.cache[key] = value
            if len(self.cache) > self.max_size:
                # Evict least recently used
                oldest_key = next(iter(self.cache))
                del self.cache[oldest_key]
                if oldest_key in self.access_times:
                    del self.access_times[oldest_key]

        self.access_times[key] = time.time()

    def delete(self, key: str) -> bool:
        """Delete key from cache."""
        if key in self.cache:
            del self.cache[key]
            if key in self.access_times:
                del self.access_times[key]
            return True
        return False

    def clear(self) -> None:
        """Clear all cache entries."""
        self.cache.clear()
        self.access_times.clear()

    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total = self.hit_count + self.miss_count
        hit_rate = self.hit_count / total if total > 0 else 0.0

        return {
            "size": len(self.cache),
            "max_size": self.max_size,
            "hit_count": self.hit_count,
            "miss_count": self.miss_count,
            "hit_rate": hit_rate,
        }


class MultiLayerCache:
    """
    Multi-layer cache with L1 (in-memory) and L2 (Redis) tiers.

    Features:
    - Automatic promotion from L2 to L1 on cache hit
    - Hot key detection and tracking
    - Compression for large values
    - Lua scripts for atomic operations
    """

    def __init__(self, config: ServiceConfig):
        self.config = config

        # L1 cache (in-memory)
        self.l1_cache = LRUCache(config.l1.max_size, config.l1.ttl)

        # L2 cache (Redis)
        self.redis: Optional[aioredis.Redis] = None

        # Lua scripts
        self.lua_scripts: Dict[str, Any] = {}

        # Metrics
        self.metrics = {
            "l1_hits": 0,
            "l1_misses": 0,
            "l2_hits": 0,
            "l2_misses": 0,
            "total_sets": 0,
            "hot_keys": set(),
        }

    async def initialize(self) -> None:
        """Initialize Redis connection and load Lua scripts."""
        logger.info("Initializing multi-layer cache")

        # Connect to Redis
        self.redis = aioredis.Redis(
            host=self.config.redis.host,
            port=self.config.redis.port,
            db=self.config.redis.db,
            password=self.config.redis.password,
            max_connections=self.config.redis.max_connections,
            socket_timeout=self.config.redis.socket_timeout,
            socket_connect_timeout=self.config.redis.socket_connect_timeout,
            socket_keepalive=self.config.redis.socket_keepalive,
            retry_on_timeout=self.config.redis.retry_on_timeout,
            decode_responses=False,  # We handle our own decoding
        )

        # Test connection
        await self.redis.ping()

        # Load Lua scripts
        await self._load_lua_scripts()

        logger.info("Multi-layer cache initialized")

    async def _load_lua_scripts(self) -> None:
        """Load Lua scripts into Redis."""
        import os

        script_dir = os.path.join(os.path.dirname(__file__), "lua_scripts")

        scripts = {
            "conditional_set": "conditional_set.lua",
            "multi_get": "multi_get.lua",
            "increment_access": "increment_access_count.lua",
            "cache_warming": "cache_warming.lua",
        }

        for name, filename in scripts.items():
            script_path = os.path.join(script_dir, filename)
            if os.path.exists(script_path):
                with open(script_path, "r") as f:
                    script_content = f.read()
                    self.lua_scripts[name] = self.redis.register_script(script_content)
                    logger.info(f"Loaded Lua script: {name}")

    async def close(self) -> None:
        """Close Redis connection."""
        if self.redis:
            await self.redis.close()
            logger.info("Redis connection closed")

    def _make_key(self, key: str) -> str:
        """Create namespaced key with prefix."""
        return f"{self.config.l2.key_prefix}{key}"

    def _hash_key(self, key: str) -> str:
        """Create hash of key for consistent key naming."""
        return hashlib.sha256(key.encode()).hexdigest()[:16]

    def _serialize(self, value: Any) -> bytes:
        """Serialize and optionally compress value."""
        serialized = msgpack.packb(value, use_bin_type=True)

        if (
            self.config.enable_compression
            and len(serialized) > self.config.compression_threshold
        ):
            return b"1" + zlib.compress(serialized)
        else:
            return b"0" + serialized

    def _deserialize(self, data: bytes) -> Any:
        """Deserialize and decompress value."""
        if not data:
            return None

        compressed = data[0:1] == b"1"
        payload = data[1:]

        if compressed:
            payload = zlib.decompress(payload)

        return msgpack.unpackb(payload, raw=False)

    async def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache (checks L1, then L2).

        Promotes L2 hits to L1 for faster subsequent access.
        """
        # Check L1 first
        value = self.l1_cache.get(key)
        if value is not None:
            self.metrics["l1_hits"] += 1
            logger.debug("L1 cache hit", key=key)
            return value

        self.metrics["l1_misses"] += 1

        # Check L2 (Redis)
        redis_key = self._make_key(key)
        try:
            data = await self.redis.get(redis_key)
            if data:
                self.metrics["l2_hits"] += 1
                value = self._deserialize(data)

                # Promote to L1
                self.l1_cache.set(key, value)

                # Track access for hot key detection
                if self.config.hot_key.enable:
                    await self._track_access(key)

                logger.debug("L2 cache hit (promoted to L1)", key=key)
                return value
            else:
                self.metrics["l2_misses"] += 1
                logger.debug("Cache miss (L1 and L2)", key=key)
                return None

        except Exception as e:
            logger.error("Error accessing L2 cache", error=str(e), key=key)
            return None

    async def set(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None,
        l1_only: bool = False,
    ) -> bool:
        """
        Set value in cache.

        Args:
            key: Cache key
            value: Value to cache
            ttl: Time to live in seconds (uses default if None)
            l1_only: If True, only set in L1 cache
        """
        try:
            # Set in L1
            self.l1_cache.set(key, value)

            # Set in L2 (Redis) unless l1_only
            if not l1_only:
                redis_key = self._make_key(key)
                serialized = self._serialize(value)
                effective_ttl = ttl or self.config.l2.default_ttl

                await self.redis.setex(
                    redis_key,
                    effective_ttl,
                    serialized,
                )

                logger.debug("Set in L1 and L2 cache", key=key, ttl=effective_ttl)
            else:
                logger.debug("Set in L1 cache only", key=key)

            self.metrics["total_sets"] += 1
            return True

        except Exception as e:
            logger.error("Error setting cache value", error=str(e), key=key)
            return False

    async def delete(self, key: str) -> bool:
        """Delete key from both L1 and L2 caches."""
        try:
            # Delete from L1
            l1_deleted = self.l1_cache.delete(key)

            # Delete from L2
            redis_key = self._make_key(key)
            l2_deleted = await self.redis.delete(redis_key)

            logger.debug("Deleted from cache", key=key, l1=l1_deleted, l2=bool(l2_deleted))
            return l1_deleted or bool(l2_deleted)

        except Exception as e:
            logger.error("Error deleting cache key", error=str(e), key=key)
            return False

    async def exists(self, key: str) -> bool:
        """Check if key exists in either L1 or L2."""
        # Check L1
        if self.l1_cache.get(key) is not None:
            return True

        # Check L2
        redis_key = self._make_key(key)
        try:
            return await self.redis.exists(redis_key)
        except Exception as e:
            logger.error("Error checking key existence", error=str(e), key=key)
            return False

    async def multi_get(self, keys: List[str]) -> Dict[str, Any]:
        """Get multiple keys at once (batched operation)."""
        results = {}

        # Check L1 first
        l2_keys = []
        for key in keys:
            value = self.l1_cache.get(key)
            if value is not None:
                results[key] = value
                self.metrics["l1_hits"] += 1
            else:
                l2_keys.append(key)
                self.metrics["l1_misses"] += 1

        # Fetch remaining from L2
        if l2_keys:
            redis_keys = [self._make_key(k) for k in l2_keys]
            try:
                l2_values = await self.redis.mget(redis_keys)
                for i, value_data in enumerate(l2_values):
                    if value_data:
                        key = l2_keys[i]
                        value = self._deserialize(value_data)
                        results[key] = value
                        self.metrics["l2_hits"] += 1
                        # Promote to L1
                        self.l1_cache.set(key, value)
                    else:
                        self.metrics["l2_misses"] += 1

            except Exception as e:
                logger.error("Error in multi_get", error=str(e))

        return results

    async def multi_set(self, items: Dict[str, Any], ttl: Optional[int] = None) -> int:
        """Set multiple keys at once (batched operation)."""
        count = 0

        # Set in L1
        for key, value in items.items():
            self.l1_cache.set(key, value)
            count += 1

        # Set in L2 (Redis) using pipeline
        try:
            effective_ttl = ttl or self.config.l2.default_ttl
            pipe = self.redis.pipeline()

            for key, value in items.items():
                redis_key = self._make_key(key)
                serialized = self._serialize(value)
                pipe.setex(redis_key, effective_ttl, serialized)

            await pipe.execute()
            logger.debug("Multi-set completed", count=count)

        except Exception as e:
            logger.error("Error in multi_set", error=str(e))

        return count

    async def _track_access(self, key: str) -> None:
        """Track key access for hot key detection."""
        if "increment_access" not in self.lua_scripts:
            return

        try:
            redis_key = self._make_key(key)
            count = await self.lua_scripts["increment_access"](
                keys=[redis_key],
                args=[self.config.hot_key.window_seconds],
            )

            # Check if key is hot
            if count >= self.config.hot_key.threshold:
                self.metrics["hot_keys"].add(key)
                logger.info("Hot key detected", key=key, access_count=count)

        except Exception as e:
            logger.error("Error tracking access", error=str(e), key=key)

    async def get_hot_keys(self) -> List[str]:
        """Get list of detected hot keys."""
        return list(self.metrics["hot_keys"])

    async def warm_cache(self, items: Dict[str, Any], ttl: Optional[int] = None) -> int:
        """Warm cache with batch of items (cache warming strategy)."""
        if not self.config.warming.enable:
            logger.warning("Cache warming is disabled")
            return 0

        logger.info("Starting cache warming", item_count=len(items))
        return await self.multi_set(items, ttl)

    async def clear_all(self) -> None:
        """Clear all cache entries (both L1 and L2)."""
        # Clear L1
        self.l1_cache.clear()

        # Clear L2 (scan and delete keys with our prefix)
        try:
            pattern = f"{self.config.l2.key_prefix}*"
            cursor = 0
            while True:
                cursor, keys = await self.redis.scan(cursor, match=pattern, count=100)
                if keys:
                    await self.redis.delete(*keys)
                if cursor == 0:
                    break

            logger.info("Cache cleared (L1 and L2)")

        except Exception as e:
            logger.error("Error clearing cache", error=str(e))

    async def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive cache statistics."""
        l1_stats = self.l1_cache.get_stats()

        total_requests = (
            self.metrics["l1_hits"]
            + self.metrics["l1_misses"]
        )

        overall_hit_rate = (
            (self.metrics["l1_hits"] + self.metrics["l2_hits"]) / total_requests
            if total_requests > 0
            else 0.0
        )

        # Get Redis info
        redis_info = {}
        try:
            info = await self.redis.info("memory")
            redis_info = {
                "used_memory": info.get("used_memory", 0),
                "used_memory_human": info.get("used_memory_human", "0B"),
                "maxmemory": info.get("maxmemory", 0),
            }
        except Exception as e:
            logger.error("Error getting Redis info", error=str(e))

        return {
            "l1": l1_stats,
            "l2": redis_info,
            "metrics": {
                "l1_hits": self.metrics["l1_hits"],
                "l1_misses": self.metrics["l1_misses"],
                "l2_hits": self.metrics["l2_hits"],
                "l2_misses": self.metrics["l2_misses"],
                "total_sets": self.metrics["total_sets"],
                "overall_hit_rate": overall_hit_rate,
                "hot_key_count": len(self.metrics["hot_keys"]),
            },
        }

    async def health_check(self) -> Dict[str, Any]:
        """Health check for cache service."""
        try:
            # Ping Redis
            await self.redis.ping()
            redis_healthy = True
        except Exception as e:
            logger.error("Redis health check failed", error=str(e))
            redis_healthy = False

        l1_stats = self.l1_cache.get_stats()

        return {
            "status": "healthy" if redis_healthy else "degraded",
            "redis_connected": redis_healthy,
            "l1_size": l1_stats["size"],
            "l1_hit_rate": l1_stats["hit_rate"],
        }
