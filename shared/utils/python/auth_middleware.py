"""
Authentication middleware for O-RAG services.

Provides middleware and decorators for protecting endpoints with JWT authentication.
"""

import httpx
from aiohttp import web
from functools import wraps
from typing import Optional, List, Callable, Set
import os


class AuthMiddleware:
    """
    Authentication middleware for aiohttp services.

    Validates JWT tokens by calling the Auth Service.
    """

    def __init__(
        self,
        auth_service_url: Optional[str] = None,
        *,
        enabled: bool = True,
        bypass_endpoints: Optional[Set[str]] = None,
    ):
        """
        Initialize auth middleware.

        Args:
            auth_service_url: URL of Auth Service (defaults to environment variable)
            enabled: Whether authentication is enforced
            bypass_endpoints: Paths that never require auth (e.g., /health, /metrics)
        """
        self.auth_service_url = auth_service_url or os.getenv(
            "AUTH_SERVICE_URL",
            "http://auth-service:8013"
        )
        self.enabled = enabled
        self.bypass_endpoints = bypass_endpoints or {"/health", "/metrics"}

    async def validate_token(self, token: str) -> Optional[dict]:
        """
        Validate a JWT token with the Auth Service.

        Args:
            token: JWT token string

        Returns:
            User info dict if valid, None otherwise
        """
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.post(
                    f"{self.auth_service_url}/api/v1/auth/validate",
                    headers={"Authorization": f"Bearer {token}"}
                )

                if response.status_code == 200:
                    data = response.json()
                    if data.get("valid"):
                        return {
                            "user_id": data["user_id"],
                            "username": data["username"],
                            "roles": data["roles"],
                            "token_type": data["token_type"]
                        }
                return None

        except Exception:
            return None

    @web.middleware
    async def middleware(self, request: web.Request, handler: Callable):
        """
        Middleware to protect endpoints.

        Checks for Authorization header and validates token.
        Public endpoints can skip auth by setting request.skip_auth = True.
        """
        # Skip if auth is disabled
        if not self.enabled:
            return await handler(request)

        # Skip well-known public endpoints
        if request.path in self.bypass_endpoints:
            return await handler(request)

        # Allow public endpoints
        if hasattr(handler, 'skip_auth') and handler.skip_auth:
            return await handler(request)

        # If a previous middleware already authenticated the request, accept it.
        # This enables "JWT or API key" patterns and service-to-service auth.
        if request.get("user") or request.get("api_key_user") or request.get("service"):
            # Normalize common fields for downstream handlers.
            principal = request.get("user") or request.get("api_key_user") or request.get("service")
            if isinstance(principal, dict):
                if "user_id" in principal and "user_id" not in request:
                    request["user_id"] = principal.get("user_id")
                if "username" in principal and "username" not in request:
                    request["username"] = principal.get("username")
                if "roles" in principal and "roles" not in request:
                    request["roles"] = principal.get("roles")
            return await handler(request)

        # Check for Authorization header
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            raise web.HTTPUnauthorized(
                text='{"error": "Missing or invalid authorization header"}',
                content_type="application/json"
            )

        # Extract and validate token
        token = auth_header.split(' ')[1]
        user_info = await self.validate_token(token)

        if not user_info:
            raise web.HTTPUnauthorized(
                text='{"error": "Invalid or expired token"}',
                content_type="application/json"
            )

        # Attach user info to request
        request['auth'] = user_info
        request['user'] = user_info  # canonical alias expected by other middleware
        request['user_id'] = user_info['user_id']
        request['username'] = user_info['username']
        request['roles'] = user_info['roles']

        return await handler(request)


def public(handler: Callable) -> Callable:
    """
    Decorator to mark an endpoint as public (no authentication required).

    Usage:
        @public
        async def health(self, request: web.Request):
            return web.json_response({"status": "ok"})
    """
    handler.skip_auth = True
    return handler


def require_auth(handler: Callable) -> Callable:
    """
    Decorator to require authentication (default behavior).

    This is optional since authentication is required by default.
    Use for explicit documentation purposes.

    Usage:
        @require_auth
        async def get_episodes(self, request: web.Request):
            user_id = request['user_id']
            return web.json_response({...})
    """
    return handler


def require_role(*roles: str):
    """
    Decorator to require specific role(s) for an endpoint.

    Args:
        *roles: Required role names

    Usage:
        @require_role("admin")
        async def delete_user(self, request: web.Request):
            return web.json_response({"message": "Deleted"})

        @require_role("admin", "moderator")
        async def moderate_content(self, request: web.Request):
            return web.json_response({"message": "Moderated"})
    """
    def decorator(handler: Callable) -> Callable:
        @wraps(handler)
        async def wrapper(self, request: web.Request):
            # Check if user is authenticated
            if 'roles' not in request:
                raise web.HTTPUnauthorized(
                    text='{"error": "Authentication required"}',
                    content_type="application/json"
                )

            # Check if user has required role
            user_roles = request['roles']
            if not any(role in user_roles for role in roles):
                raise web.HTTPForbidden(
                    text='{"error": "Insufficient permissions"}',
                    content_type="application/json"
                )

            return await handler(self, request)
        return wrapper
    return decorator


def get_current_user(request: web.Request) -> Optional[dict]:
    """
    Get current authenticated user from request.

    Args:
        request: aiohttp request

    Returns:
        User info dict or None

    Usage:
        user = get_current_user(request)
        if user:
            print(f"User ID: {user['user_id']}")
            print(f"Username: {user['username']}")
            print(f"Roles: {user['roles']}")
    """
    return request.get('user') or request.get('auth') or request.get('api_key_user')


def has_role(request: web.Request, role: str) -> bool:
    """
    Check if current user has a specific role.

    Args:
        request: aiohttp request
        role: Role name

    Returns:
        True if user has role

    Usage:
        if has_role(request, "admin"):
            # Admin-only logic
            pass
    """
    user_roles = request.get('roles', [])
    return role in user_roles


# Optional: Service-to-service authentication
class ServiceAuth:
    """
    Service-to-service authentication helper.

    Manages service tokens for inter-service communication.
    """

    def __init__(
        self,
        auth_service_url: Optional[str] = None,
        service_name: Optional[str] = None,
        service_secret: Optional[str] = None
    ):
        """
        Initialize service auth.

        Args:
            auth_service_url: URL of Auth Service
            service_name: This service's name
            service_secret: This service's secret
        """
        self.auth_service_url = auth_service_url or os.getenv(
            "AUTH_SERVICE_URL",
            "http://auth-service:8013"
        )
        self.service_name = service_name or os.getenv("SERVICE_NAME")
        self.service_secret = service_secret or os.getenv("SERVICE_SECRET")
        self.service_token = None

    async def authenticate(self) -> bool:
        """
        Authenticate service and get token.

        Returns:
            True if successful
        """
        if not self.service_name or not self.service_secret:
            return False

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    f"{self.auth_service_url}/api/v1/service/auth",
                    json={
                        "service_name": self.service_name,
                        "service_secret": self.service_secret
                    }
                )

                if response.status_code == 200:
                    data = response.json()
                    self.service_token = data["service_token"]
                    return True

                return False

        except Exception:
            return False

    def get_auth_header(self) -> dict:
        """
        Get Authorization header for service requests.

        Returns:
            Dict with Authorization header

        Usage:
            service_auth = ServiceAuth()
            await service_auth.authenticate()

            headers = service_auth.get_auth_header()
            response = await client.get("http://other-service/api/...", headers=headers)
        """
        if not self.service_token:
            return {}

        return {"Authorization": f"Bearer {self.service_token}"}
