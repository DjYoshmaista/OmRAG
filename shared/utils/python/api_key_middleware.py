"""
API Key Authentication Middleware

Provides middleware for authenticating requests using API keys as an alternative to JWT tokens.
Works alongside JWT authentication to support both interactive (browser/JWT) and
programmatic (CLI/API key) access patterns.

Usage:
    from shared.utils.python.api_key_middleware import APIKeyAuth

    # In your service:
    api_key_auth = APIKeyAuth(auth_service_url="http://auth-service:8013")

    @require_api_key
    async def protected_endpoint(request):
        # Access authenticated user from request
        user = request.get('api_key_user')
        return web.json_response({"message": f"Hello {user['username']}"})
"""

from functools import wraps
from typing import Optional, Dict, Callable, Set
import httpx
from aiohttp import web
from structlog import get_logger

logger = get_logger(__name__)


class APIKeyAuth:
    """API Key authentication helper.

    Validates API keys by calling the auth service's validation endpoint.
    """

    def __init__(
        self,
        auth_service_url: str,
        *,
        enabled: bool = True,
        bypass_endpoints: Optional[Set[str]] = None,
    ):
        """Initialize API Key authenticator.

        Args:
            auth_service_url: Base URL of auth service (e.g., "http://auth-service:8013")
            enabled: Whether API key auth is active
            bypass_endpoints: Paths that should never attempt API key auth
        """
        self.auth_service_url = auth_service_url.rstrip('/')
        self.validation_endpoint = f"{self.auth_service_url}/api/v1/auth/validate-api-key"
        self.enabled = enabled
        self.bypass_endpoints = bypass_endpoints or {"/health", "/metrics"}
        self.logger = logger.bind(component="api_key_auth")

    async def validate_api_key(self, api_key: str) -> Optional[Dict]:
        """Validate an API key with the auth service.

        Args:
            api_key: API key to validate

        Returns:
            User information dict if valid, None otherwise
            {
                "user_id": "user_123",
                "username": "john_doe",
                "email": "john@example.com",
                "scopes": ["read", "write"],
                "key_id": "key_abc123"
            }
        """
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.validation_endpoint,
                    json={"api_key": api_key},
                    timeout=5.0
                )

                if response.status_code == 200:
                    data = response.json()
                    if data.get("valid"):
                        self.logger.info("api_key_validated",
                                       user_id=data.get("user_id"))
                        return data
                    else:
                        self.logger.warning("invalid_api_key",
                                          error=data.get("error"))
                        return None
                else:
                    self.logger.error("api_key_validation_failed",
                                    status=response.status_code)
                    return None

        except Exception as e:
            self.logger.error("api_key_validation_error", error=str(e))
            return None

    def extract_api_key(self, request: web.Request) -> Optional[str]:
        """Extract API key from request.

        Supports multiple methods:
        1. Authorization header: "Authorization: Bearer omrag_xyz123..."
        2. X-API-Key header: "X-API-Key: omrag_xyz123..."
        3. Query parameter: "?api_key=omrag_xyz123..."

        Args:
            request: aiohttp Request object

        Returns:
            API key string if found, None otherwise
        """
        # If a JWT is present, prefer it over API key (avoid ambiguity).
        auth_header = request.headers.get('Authorization', '')
        if auth_header.startswith('Bearer ') and not auth_header.startswith('Bearer omrag_'):
            return None

        # Try Authorization header (Bearer token format)
        if auth_header.startswith('Bearer omrag_'):
            return auth_header.split(' ', 1)[1]

        # Try X-API-Key header
        api_key_header = request.headers.get('X-API-Key', '')
        if api_key_header.startswith('omrag_'):
            return api_key_header

        # Try query parameter (least secure, use only for testing)
        api_key_param = request.query.get('api_key', '')
        if api_key_param.startswith('omrag_'):
            return api_key_param

        return None

    async def authenticate_request(self, request: web.Request) -> Optional[Dict]:
        """Authenticate a request using API key.

        Args:
            request: aiohttp Request object

        Returns:
            User information dict if authenticated, None otherwise
        """
        api_key = self.extract_api_key(request)
        if not api_key:
            return None

        return await self.validate_api_key(api_key)

    @web.middleware
    async def middleware(self, request: web.Request, handler: Callable):
        """aiohttp middleware that authenticates requests using API keys.

        If an API key is provided and valid, attaches the principal to:
        - request['api_key_user'] (full API key auth payload)
        - request['user'] (canonical alias for downstream middleware/handlers)
        - request['user_id'], request['username'], request['email'] when available

        If an API key is provided but invalid, returns 401.
        If no API key is provided, passes through.
        """
        if not self.enabled or request.path in self.bypass_endpoints:
            return await handler(request)

        api_key = self.extract_api_key(request)
        if not api_key:
            return await handler(request)

        user = await self.validate_api_key(api_key)
        if not user:
            raise web.HTTPUnauthorized(
                text='{"error":"Unauthorized - invalid API key"}',
                content_type="application/json",
            )

        # Attach user info to request
        request["api_key_user"] = user
        request["user"] = user
        if "user_id" in user:
            request["user_id"] = user.get("user_id")
        if "username" in user:
            request["username"] = user.get("username")
        if "email" in user:
            request["email"] = user.get("email")
        request.setdefault("roles", [])  # API keys do not imply roles by default

        return await handler(request)


# Decorator for requiring API key authentication
def require_api_key(handler: Callable):
    """Decorator to require API key authentication for an endpoint.

    Usage:
        @require_api_key
        async def my_endpoint(request):
            user = request['api_key_user']
            return web.json_response({"user_id": user['user_id']})

    The decorator expects request.app['api_key_auth'] to be an APIKeyAuth instance.
    """
    @wraps(handler)
    async def wrapper(request: web.Request):
        api_key_auth = request.app.get('api_key_auth')

        if not api_key_auth:
            logger.error("api_key_auth_not_configured")
            return web.json_response(
                {"error": "API key authentication not configured"},
                status=500
            )

        # Try to authenticate with API key
        user = await api_key_auth.authenticate_request(request)

        if not user:
            return web.json_response(
                {"error": "Unauthorized - valid API key required"},
                status=401
            )

        # Attach user info to request for handler to use
        request['api_key_user'] = user

        return await handler(request)

    return wrapper


def require_api_key_or_jwt(handler: Callable):
    """Decorator to require either API key OR JWT token authentication.

    Tries JWT first (via existing auth middleware), falls back to API key.

    Usage:
        @require_api_key_or_jwt
        async def my_endpoint(request):
            # User info available in request['user'] (JWT) or request['api_key_user'] (API key)
            user = request.get('user') or request.get('api_key_user')
            return web.json_response({"user_id": user['user_id']})

    The decorator expects:
    - request.app['api_key_auth'] to be an APIKeyAuth instance
    - request['user'] to be set by JWT auth middleware if JWT is present
    """
    @wraps(handler)
    async def wrapper(request: web.Request):
        # Check if already authenticated via JWT
        if request.get('user'):
            return await handler(request)

        # Try API key authentication
        api_key_auth = request.app.get('api_key_auth')

        if not api_key_auth:
            logger.error("api_key_auth_not_configured")
            return web.json_response(
                {"error": "Authentication not configured"},
                status=500
            )

        user = await api_key_auth.authenticate_request(request)

        if not user:
            return web.json_response(
                {"error": "Unauthorized - valid JWT token or API key required"},
                status=401
            )

        # Attach user info to request
        request['api_key_user'] = user

        return await handler(request)

    return wrapper


def require_scope(required_scopes: list):
    """Decorator to require specific API key scopes.

    Must be used in combination with @require_api_key or @require_api_key_or_jwt.

    Usage:
        @require_api_key
        @require_scope(['write', 'admin'])
        async def admin_endpoint(request):
            return web.json_response({"message": "Admin access granted"})

    Args:
        required_scopes: List of scopes required (user must have ALL of them)
    """
    def decorator(handler: Callable):
        @wraps(handler)
        async def wrapper(request: web.Request):
            user = request.get('api_key_user') or request.get('user')

            if not user:
                return web.json_response(
                    {"error": "Unauthorized"},
                    status=401
                )

            user_scopes = user.get('scopes', [])

            # Check if user has all required scopes
            missing_scopes = [s for s in required_scopes if s not in user_scopes]

            if missing_scopes:
                logger.warning("insufficient_scopes",
                             user_id=user.get('user_id'),
                             required=required_scopes,
                             missing=missing_scopes)
                return web.json_response(
                    {
                        "error": "Insufficient permissions",
                        "required_scopes": required_scopes,
                        "missing_scopes": missing_scopes
                    },
                    status=403
                )

            return await handler(request)

        return wrapper

    return decorator
