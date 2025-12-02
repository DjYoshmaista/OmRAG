"""
Per-User Rate Limiting

Provides token bucket-based rate limiting per user, API key, or service.
Complements the API Gateway's global rate limiting with user-specific quotas.

Key Features:
- Token bucket algorithm (smooth rate limiting)
- Per-user, per-API-key, and per-service limits
- Role-based rate limit tiers (free, premium, admin)
- Sliding window implementation using Redis
- Automatic limit replenishment
- Rate limit headers in responses

Architecture:
- Uses Redis sorted sets for sliding window tracking
- Atomic operations via Lua scripts
- Configurable burst sizes and refill rates
- Support for multiple rate limit dimensions (per-minute, per-hour, per-day)

Rate Limit Tiers:
- Free tier: 60 req/min, 1000 req/hour
- Premium tier: 300 req/min, 10000 req/hour
- Admin tier: 1000 req/min, unlimited per hour
- Service-to-service: 5000 req/min, unlimited per hour
"""

import time
import random
from typing import Optional, Tuple, Dict
from dataclasses import dataclass
from enum import Enum
import redis.asyncio as redis
from structlog import get_logger

logger = get_logger(__name__)


class RateLimitTier(Enum):
    """Rate limit tiers with different quotas."""
    FREE = "free"
    PREMIUM = "premium"
    ADMIN = "admin"
    SERVICE = "service"


@dataclass
class RateLimitConfig:
    """Rate limit configuration for a tier.

    Attributes:
        requests_per_minute: Maximum requests per minute
        requests_per_hour: Maximum requests per hour (None = unlimited)
        burst_size: Maximum burst size (tokens available immediately)
    """
    requests_per_minute: int
    requests_per_hour: Optional[int]
    burst_size: int


# Default rate limit configurations per tier
DEFAULT_RATE_LIMITS = {
    RateLimitTier.FREE: RateLimitConfig(
        requests_per_minute=60,
        requests_per_hour=1000,
        burst_size=10
    ),
    RateLimitTier.PREMIUM: RateLimitConfig(
        requests_per_minute=300,
        requests_per_hour=10000,
        burst_size=50
    ),
    RateLimitTier.ADMIN: RateLimitConfig(
        requests_per_minute=1000,
        requests_per_hour=None,  # Unlimited
        burst_size=100
    ),
    RateLimitTier.SERVICE: RateLimitConfig(
        requests_per_minute=5000,
        requests_per_hour=None,  # Unlimited
        burst_size=500
    ),
}


@dataclass
class RateLimitResult:
    """Result of a rate limit check.

    Attributes:
        allowed: Whether the request is allowed
        limit: Maximum requests allowed in the window
        remaining: Requests remaining in current window
        reset_time: Unix timestamp when the limit resets
        retry_after: Seconds to wait before retrying (if not allowed)
    """
    allowed: bool
    limit: int
    remaining: int
    reset_time: int
    retry_after: Optional[int] = None


class RateLimiter:
    """Per-user rate limiter using Redis."""

    # Lua script for atomic rate limit check and update
    # Uses sliding window algorithm with Redis sorted sets
    RATE_LIMIT_SCRIPT = """
    local key = KEYS[1]
    local now = tonumber(ARGV[1])
    local window = tonumber(ARGV[2])
    local limit = tonumber(ARGV[3])
    local member = ARGV[4]

    -- Remove old entries outside the window
    redis.call('ZREMRANGEBYSCORE', key, 0, now - window)

    -- Count current requests in window
    local current = redis.call('ZCARD', key)

    if current < limit then
        -- Add current request with unique member
        redis.call('ZADD', key, now, member)
        redis.call('EXPIRE', key, window)
        return {1, limit - current - 1, now + window}
    else
        -- Rate limit exceeded
        local oldest = redis.call('ZRANGE', key, 0, 0, 'WITHSCORES')[2]
        local reset_time = tonumber(oldest) + window
        return {0, 0, reset_time}
    end
    """

    def __init__(self, redis_client: redis.Redis, rate_limits: Optional[Dict[RateLimitTier, RateLimitConfig]] = None):
        """Initialize rate limiter.

        Args:
            redis_client: Async Redis client
            rate_limits: Custom rate limit configurations (uses defaults if None)
        """
        self.redis = redis_client
        self.rate_limits = rate_limits or DEFAULT_RATE_LIMITS
        self.logger = logger.bind(component="rate_limiter")

        # Register Lua script
        self.rate_limit_script_sha = None

    async def _ensure_script_loaded(self):
        """Ensure Lua script is loaded into Redis."""
        if not self.rate_limit_script_sha:
            self.rate_limit_script_sha = await self.redis.script_load(self.RATE_LIMIT_SCRIPT)

    def _get_tier_for_user(self, roles: list) -> RateLimitTier:
        """Determine rate limit tier based on user roles.

        Args:
            roles: List of user roles

        Returns:
            RateLimitTier enum value
        """
        if "admin" in roles or "superuser" in roles:
            return RateLimitTier.ADMIN
        elif "premium" in roles or "paid" in roles:
            return RateLimitTier.PREMIUM
        else:
            return RateLimitTier.FREE

    def _get_tier_for_scope(self, scopes: list) -> RateLimitTier:
        """Determine rate limit tier based on API key scopes.

        Args:
            scopes: List of API key scopes

        Returns:
            RateLimitTier enum value
        """
        if "admin" in scopes or "unlimited" in scopes:
            return RateLimitTier.ADMIN
        elif "premium" in scopes:
            return RateLimitTier.PREMIUM
        else:
            return RateLimitTier.FREE

    async def check_rate_limit(
        self,
        identifier: str,
        tier: Optional[RateLimitTier] = None,
        window_seconds: int = 60
    ) -> RateLimitResult:
        """Check if request is within rate limit.

        Args:
            identifier: Unique identifier (user_id, api_key_id, service_name)
            tier: Rate limit tier (uses FREE if None)
            window_seconds: Time window in seconds (60 for per-minute, 3600 for per-hour)

        Returns:
            RateLimitResult with limit status

        Example:
            result = await rate_limiter.check_rate_limit("user_123", RateLimitTier.PREMIUM, 60)
            if not result.allowed:
                return error_response(429, retry_after=result.retry_after)
        """
        await self._ensure_script_loaded()

        tier = tier or RateLimitTier.FREE
        config = self.rate_limits[tier]

        # Determine limit based on window
        if window_seconds == 60:
            limit = config.requests_per_minute
        elif window_seconds == 3600:
            limit = config.requests_per_hour
            if limit is None:
                # Unlimited for this window
                return RateLimitResult(
                    allowed=True,
                    limit=999999,
                    remaining=999999,
                    reset_time=int(time.time()) + window_seconds
                )
        else:
            # Custom window - use per-minute rate scaled to window
            limit = int(config.requests_per_minute * (window_seconds / 60))

        # Redis key for this identifier and window
        key = f"rate_limit:{identifier}:{window_seconds}"
        now = time.time()
        unique_member = f"{identifier}:{now}:{random.random()}"

        try:
            # Execute Lua script atomically
            result = await self.redis.evalsha(
                self.rate_limit_script_sha,
                1,
                key,
                now,
                window_seconds,
                limit,
                unique_member
            )

            allowed = bool(result[0])
            remaining = int(result[1])
            reset_time = int(result[2])

            if allowed:
                self.logger.debug("rate_limit_check",
                                identifier=identifier,
                                tier=tier.value,
                                window=window_seconds,
                                allowed=True,
                                remaining=remaining)
                return RateLimitResult(
                    allowed=True,
                    limit=limit,
                    remaining=remaining,
                    reset_time=reset_time
                )
            else:
                retry_after = reset_time - now
                self.logger.warning("rate_limit_exceeded",
                                  identifier=identifier,
                                  tier=tier.value,
                                  window=window_seconds,
                                  retry_after=retry_after)
                return RateLimitResult(
                    allowed=False,
                    limit=limit,
                    remaining=0,
                    reset_time=reset_time,
                    retry_after=retry_after
                )

        except Exception as e:
            self.logger.error("rate_limit_check_error",
                            identifier=identifier,
                            error=str(e))
            # Fail open - allow request on error
            return RateLimitResult(
                allowed=True,
                limit=limit,
                remaining=limit,
                reset_time=int(time.time()) + window_seconds
            )

    async def check_user_rate_limit(self, user_id: str, roles: list) -> RateLimitResult:
        """Check rate limit for a user (per-minute window).

        Args:
            user_id: User ID
            roles: User roles (determines tier)

        Returns:
            RateLimitResult
        """
        tier = self._get_tier_for_user(roles)
        return await self.check_rate_limit(f"user:{user_id}", tier, 60)

    async def check_api_key_rate_limit(self, key_id: str, scopes: list) -> RateLimitResult:
        """Check rate limit for an API key (per-minute window).

        Args:
            key_id: API key ID
            scopes: API key scopes (determines tier)

        Returns:
            RateLimitResult
        """
        tier = self._get_tier_for_scope(scopes)
        return await self.check_rate_limit(f"api_key:{key_id}", tier, 60)

    async def check_service_rate_limit(self, service_name: str) -> RateLimitResult:
        """Check rate limit for a service (per-minute window).

        Args:
            service_name: Service name

        Returns:
            RateLimitResult
        """
        return await self.check_rate_limit(f"service:{service_name}", RateLimitTier.SERVICE, 60)

    async def reset_rate_limit(self, identifier: str, window_seconds: int = 60):
        """Reset rate limit for an identifier (admin function).

        Args:
            identifier: Unique identifier
            window_seconds: Time window to reset
        """
        key = f"rate_limit:{identifier}:{window_seconds}"
        await self.redis.delete(key)
        self.logger.info("rate_limit_reset",
                        identifier=identifier,
                        window=window_seconds)

    async def get_rate_limit_stats(self, identifier: str, window_seconds: int = 60) -> Dict:
        """Get current rate limit statistics for an identifier.

        Args:
            identifier: Unique identifier
            window_seconds: Time window

        Returns:
            Dictionary with stats (current_count, window_start, window_end)
        """
        key = f"rate_limit:{identifier}:{window_seconds}"
        now = int(time.time())
        window_start = now - window_seconds

        # Remove old entries
        await self.redis.zremrangebyscore(key, 0, window_start)

        # Count current requests
        current_count = await self.redis.zcard(key)

        # Get oldest request timestamp
        oldest_entries = await self.redis.zrange(key, 0, 0, withscores=True)
        oldest_timestamp = int(oldest_entries[0][1]) if oldest_entries else now

        return {
            "current_count": current_count,
            "window_start": window_start,
            "window_end": now,
            "oldest_request": oldest_timestamp
        }
