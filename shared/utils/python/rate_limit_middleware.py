"""
Rate Limiting Middleware

Provides aiohttp middleware for enforcing per-user, per-API-key rate limits.
Integrates with the auth service's rate limiter via HTTP API.

Key Features:
- Automatic rate limit checking for authenticated requests
- Standard HTTP 429 responses with Retry-After header
- Rate limit headers on all responses (X-RateLimit-*)
- Configurable bypass for certain endpoints
- Graceful degradation on rate limiter failure

Usage:
    from shared.utils.python.rate_limit_middleware import RateLimitMiddleware

    # In your service:
    rate_limit_mw = RateLimitMiddleware(
        auth_service_url="http://auth-service:8013",
        enabled=True
    )

    app = web.Application(middlewares=[rate_limit_mw.middleware])

Response Headers:
    X-RateLimit-Limit: Maximum requests in window
    X-RateLimit-Remaining: Requests remaining
    X-RateLimit-Reset: Unix timestamp when limit resets
    Retry-After: Seconds to wait (only on 429)
"""

from functools import wraps
from typing import Optional, Set, Callable
import httpx
from aiohttp import web
from structlog import get_logger

logger = get_logger(__name__)


class RateLimitMiddleware:
    """Rate limiting middleware for aiohttp services."""

    def __init__(
        self,
        auth_service_url: str,
        enabled: bool = True,
        bypass_endpoints: Optional[Set[str]] = None,
        fail_open: bool = True
    ):
        """Initialize rate limit middleware.

        Args:
            auth_service_url: Base URL of auth service
            enabled: Whether rate limiting is active
            bypass_endpoints: Set of paths to skip rate limiting (e.g., /health, /metrics)
            fail_open: Allow requests if rate limiter is unavailable
        """
        self.auth_service_url = auth_service_url.rstrip('/')
        self.rate_limit_endpoint = f"{self.auth_service_url}/api/v1/internal/rate-limit"
        self.enabled = enabled
        self.bypass_endpoints = bypass_endpoints or {'/health', '/metrics'}
        self.fail_open = fail_open
        self.logger = logger.bind(component="rate_limit_middleware")

    async def check_rate_limit(
        self,
        user_id: Optional[str] = None,
        api_key_id: Optional[str] = None,
        service_name: Optional[str] = None,
        roles: Optional[list] = None,
        scopes: Optional[list] = None
    ) -> dict:
        """Check rate limit with auth service.

        Args:
            user_id: User ID (for user authentication)
            api_key_id: API key ID (for API key authentication)
            service_name: Service name (for service-to-service)
            roles: User roles (determines tier)
            scopes: API key scopes (determines tier)

        Returns:
            Rate limit result dict:
            {
                "allowed": true,
                "limit": 60,
                "remaining": 45,
                "reset_time": 1705334400,
                "retry_after": null
            }
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.rate_limit_endpoint,
                    json={
                        "user_id": user_id,
                        "api_key_id": api_key_id,
                        "service_name": service_name,
                        "roles": roles or [],
                        "scopes": scopes or []
                    },
                    timeout=2.0
                )

                if response.status_code == 200:
                    return response.json()
                else:
                    self.logger.error("rate_limit_check_failed",
                                    status=response.status_code)
                    if self.fail_open:
                        return {"allowed": True, "limit": 0, "remaining": 0, "reset_time": 0}
                    else:
                        return {"allowed": False, "limit": 0, "remaining": 0, "reset_time": 0}

        except Exception as e:
            self.logger.error("rate_limit_check_error", error=str(e))
            if self.fail_open:
                return {"allowed": True, "limit": 0, "remaining": 0, "reset_time": 0}
            else:
                return {"allowed": False, "limit": 0, "remaining": 0, "reset_time": 0}

    @web.middleware
    async def middleware(self, request: web.Request, handler):
        """aiohttp middleware for rate limiting.

        Checks rate limits for authenticated requests and adds rate limit
        headers to responses.
        """
        # Skip if rate limiting is disabled
        if not self.enabled:
            return await handler(request)

        # Skip bypass endpoints
        if request.path in self.bypass_endpoints:
            return await handler(request)

        # Extract authentication info from request
        user_id = None
        api_key_id = None
        service_name = None
        roles = []
        scopes = []

        # Prefer API key auth if present (enables per-api-key limits).
        if request.get('api_key_user'):
            api_key_user = request['api_key_user']
            user_id = api_key_user.get('user_id')
            api_key_id = api_key_user.get('key_id')
            scopes = api_key_user.get('scopes', [])

        # Check for user authentication (set by auth middleware)
        elif request.get('user') or request.get('auth'):
            user = request.get('user') or request.get('auth') or {}
            user_id = user.get('user_id')
            roles = user.get('roles', [])

        # Check for service authentication
        elif request.get('service'):
            service = request['service']
            service_name = service.get('service_name')

        # If no authentication, skip rate limiting
        # (unauthenticated endpoints are protected by API Gateway rate limits)
        if not user_id and not api_key_id and not service_name:
            return await handler(request)

        # Check rate limit
        rate_limit_result = await self.check_rate_limit(
            user_id=user_id,
            api_key_id=api_key_id,
            service_name=service_name,
            roles=roles,
            scopes=scopes
        )

        # If rate limit exceeded, return 429
        if not rate_limit_result.get('allowed', True):
            retry_after = rate_limit_result.get('retry_after', 60)

            self.logger.warning("rate_limit_exceeded",
                              user_id=user_id,
                              api_key_id=api_key_id,
                              service_name=service_name,
                              retry_after=retry_after)

            response = web.json_response(
                {
                    "error": "Rate limit exceeded",
                    "message": f"Too many requests. Please try again in {retry_after} seconds.",
                    "retry_after": retry_after
                },
                status=429
            )

            # Add rate limit headers
            response.headers['X-RateLimit-Limit'] = str(rate_limit_result.get('limit', 0))
            response.headers['X-RateLimit-Remaining'] = '0'
            response.headers['X-RateLimit-Reset'] = str(rate_limit_result.get('reset_time', 0))
            response.headers['Retry-After'] = str(retry_after)

            return response

        # Process request
        response = await handler(request)

        # Add rate limit headers to response
        if isinstance(response, web.Response):
            response.headers['X-RateLimit-Limit'] = str(rate_limit_result.get('limit', 0))
            response.headers['X-RateLimit-Remaining'] = str(rate_limit_result.get('remaining', 0))
            response.headers['X-RateLimit-Reset'] = str(rate_limit_result.get('reset_time', 0))

        return response


def require_rate_limit(handler: Callable):
    """Decorator to enforce rate limiting on a specific endpoint.

    This is useful for endpoints that need rate limiting but aren't
    covered by the global middleware (e.g., public endpoints).

    Usage:
        @require_rate_limit
        async def my_endpoint(request):
            # This endpoint will be rate limited per IP
            return web.json_response({"data": "..."})

    The decorator expects request.app['rate_limit_middleware'] to be set.
    """
    @wraps(handler)
    async def wrapper(request: web.Request):
        rate_limit_mw = request.app.get('rate_limit_middleware')

        if not rate_limit_mw or not rate_limit_mw.enabled:
            return await handler(request)

        # Use IP address as identifier for unauthenticated requests
        identifier = request.remote or "unknown"

        # Check rate limit
        rate_limit_result = await rate_limit_mw.check_rate_limit(
            user_id=f"ip:{identifier}"
        )

        if not rate_limit_result.get('allowed', True):
            retry_after = rate_limit_result.get('retry_after', 60)

            response = web.json_response(
                {
                    "error": "Rate limit exceeded",
                    "retry_after": retry_after
                },
                status=429
            )
            response.headers['Retry-After'] = str(retry_after)
            return response

        return await handler(request)

    return wrapper
