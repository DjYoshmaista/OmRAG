"""
Auth Service - User authentication and authorization.

Provides JWT-based authentication, user management, and service-to-service auth.
"""

from aiohttp import web
import time
import redis.asyncio as redis
import traceback
import json
from datetime import datetime
from typing import Optional

def json_datetime_serializer(obj):
    """JSON serializer for objects not serializable by default json code"""
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError(f"Object of type {obj.__class__.__name__} is not JSON serializable")

# Import shared monitoring utilities
from shared.utils.python import (
    configure_logging,
    get_logger,
    EventLogger,
    get_metrics,
    get_metrics_content_type,
    set_service_info,
    set_service_health,
    HTTP_REQUESTS_TOTAL,
    HTTP_REQUEST_DURATION_SECONDS,
    HTTP_REQUESTS_IN_PROGRESS,
)

from config import get_config
from models import (
    UserCreate,
    UserLogin,
    TokenRefresh,
    PasswordChange,
    RoleAssignment,
    AuthError,
    ServiceAuthRequest
)
from password import PasswordManager
from jwt_manager import JWTManager
from user_store import UserStore

# Configure structured logging
configure_logging(
    service_name="auth-service",
    log_level="INFO",
    json_logs=True
)

logger = get_logger(__name__)
event_logger = EventLogger("auth-service")

# Set service info
set_service_info("auth-service", "1.0.0", tier="security")
set_service_health("auth-service", True)


@web.middleware
async def metrics_middleware(request, handler):
    """Middleware to track HTTP request metrics."""
    method = request.method
    path = request.path

    # Track in-progress requests
    HTTP_REQUESTS_IN_PROGRESS.labels(
        service="auth-service",
        method=method,
        endpoint=path
    ).inc()

    start_time = time.time()
    status = 500

    try:
        response = await handler(request)
        status = response.status
        return response
    except web.HTTPException as e:
        status = e.status
        raise
    except Exception as e:
        logger.error("request_failed",
                    method=method,
                    path=path,
                    error=str(e))
        raise
    finally:
        duration = time.time() - start_time

        HTTP_REQUESTS_TOTAL.labels(
            service="auth-service",
            method=method,
            endpoint=path,
            status=status
        ).inc()

        HTTP_REQUEST_DURATION_SECONDS.labels(
            service="auth-service",
            method=method,
            endpoint=path
        ).observe(duration)

        HTTP_REQUESTS_IN_PROGRESS.labels(
            service="auth-service",
            method=method,
            endpoint=path
        ).dec()


class AuthService:
    """Auth Service HTTP API."""

    def __init__(self):
        """Initialize Auth Service."""
        self.config = get_config()
        self.app = web.Application(middlewares=[metrics_middleware])

        # Initialize Redis
        self.redis_client = redis.Redis(
            host=self.config.redis.host,
            port=self.config.redis.port,
            db=self.config.redis.db,
            password=self.config.redis.password,
            decode_responses=True
        )

        # Initialize managers
        self.password_manager = PasswordManager(self.config.password)
        self.jwt_manager = JWTManager(self.config.jwt, self.redis_client)
        self.user_store = UserStore(self.redis_client, self.password_manager)

        # Setup routes
        self._setup_routes()

        logger.info("auth_service_initialized",
                   port=self.config.port)
        event_logger.log_event(
            "service_started",
            f"Auth service initialized on port {self.config.port}",
            severity="info",
            category="lifecycle",
            metadata={"service": "auth-service", "port": self.config.port}
        )

    def _setup_routes(self):
        """Configure HTTP routes."""
        # Health and metrics
        self.app.router.add_get('/health', self.health)
        self.app.router.add_get('/metrics', self.metrics)

        # Authentication endpoints
        self.app.router.add_post('/api/v1/auth/register', self.register)
        self.app.router.add_post('/api/v1/auth/login', self.login)
        self.app.router.add_post('/api/v1/auth/logout', self.logout)
        self.app.router.add_post('/api/v1/auth/refresh', self.refresh_token)

        # User management
        self.app.router.add_get('/api/v1/users/me', self.get_current_user)
        self.app.router.add_post('/api/v1/users/me/password', self.change_password)
        self.app.router.add_get('/api/v1/users', self.list_users)
        self.app.router.add_get('/api/v1/users/{user_id}', self.get_user)

        # Admin endpoints
        self.app.router.add_post('/api/v1/admin/users/{user_id}/roles', self.assign_roles)
        self.app.router.add_delete('/api/v1/admin/users/{user_id}', self.delete_user)

        # Service-to-service auth
        self.app.router.add_post('/api/v1/service/auth', self.service_auth)

        # Token validation (for other services)
        self.app.router.add_post('/api/v1/auth/validate', self.validate_token)

    async def health(self, request: web.Request) -> web.Response:
        """Health check endpoint."""
        try:
            # Check Redis connectivity
            await self.redis_client.ping()

            health_status = {
                "status": "healthy",
                "service": "auth-service",
                "version": "1.0.0",
                "redis": "connected"
            }

            return web.json_response(health_status)

        except Exception as e:
            logger.error("health_check_failed", error=str(e))
            set_service_health("auth-service", False)

            return web.json_response(
                {"status": "unhealthy", "error": str(e)},
                status=503
            )

    async def metrics(self, request: web.Request) -> web.Response:
        """Prometheus metrics endpoint."""
        metrics_output = get_metrics()
        return web.Response(
            body=metrics_output,
            content_type=get_metrics_content_type()
        )

    async def register(self, request: web.Request) -> web.Response:
        """Register a new user."""
        try:
            if not self.config.enable_registration:
                return web.json_response(
                    AuthError(error="Registration is disabled").model_dump(),
                    status=403
                )

            data = await request.json()
            user_create = UserCreate(**data)

            logger.info("user_registration_attempt",
                       username=user_create.username,
                       email=user_create.email)

            user = await self.user_store.create_user(user_create)

            if not user:
                logger.warning("registration_failed_duplicate",
                              username=user_create.username)
                return web.json_response(
                    AuthError(error="Username or email already exists").model_dump(),
                    status=400
                )

            # Create token pair
            token_pair = self.jwt_manager.create_token_pair(user)

            logger.info("user_registered",
                       user_id=user.user_id,
                       username=user.username)

            event_logger.log_event(
                "user_registered",
                f"User registered: {user.username}",
                severity="info",
                category="security",
                metadata={
                    "user_id": user.user_id,
                    "username": user.username
                }
            )

            response_data = {
                "user": self.user_store.to_user_response(user).model_dump(),
                "tokens": token_pair.model_dump()
            }

            response_body = json.dumps(response_data, default=json_datetime_serializer)
            return web.Response(body=response_body, status=201, content_type='application/json')

        except ValueError as e:
            logger.warning("registration_validation_failed", error=str(e))
            return web.json_response(
                AuthError(error=str(e)).model_dump(),
                status=400
            )
        except Exception as e:
            logger.error("registration_error",
                        error=str(e),
                        error_type=type(e).__name__,
                        traceback=traceback.format_exc())
            return web.json_response(
                AuthError(error="Registration failed").model_dump(),
                status=500
            )

    async def login(self, request: web.Request) -> web.Response:
        """Authenticate user and return tokens."""
        try:
            data = await request.json()
            user_login = UserLogin(**data)

            logger.info("login_attempt", username=user_login.username)

            # Get user
            user = await self.user_store.get_user_by_username(user_login.username)

            if not user:
                logger.warning("login_failed_user_not_found",
                              username=user_login.username)
                return web.json_response(
                    AuthError(error="Invalid credentials").model_dump(),
                    status=401
                )

            # Verify password
            if not self.password_manager.verify_password(
                user_login.password,
                user.password_hash
            ):
                logger.warning("login_failed_invalid_password",
                              username=user_login.username,
                              user_id=user.user_id)
                event_logger.log_event(
                    "login_failed",
                    f"Login failed for user: {user.username}",
                    severity="warning",
                    category="security",
                    metadata={
                        "user_id": user.user_id,
                        "username": user.username,
                        "reason": "invalid_password"
                    }
                )
                return web.json_response(
                    AuthError(error="Invalid credentials").model_dump(),
                    status=401
                )

            # Check if user is active
            if not user.is_active:
                logger.warning("login_failed_inactive_user",
                              username=user_login.username,
                              user_id=user.user_id)
                return web.json_response(
                    AuthError(error="Account is inactive").model_dump(),
                    status=403
                )

            # Update last login
            await self.user_store.update_last_login(user.user_id)

            # Create token pair
            token_pair = self.jwt_manager.create_token_pair(user)

            logger.info("login_successful",
                       user_id=user.user_id,
                       username=user.username)

            event_logger.log_event(
                "user_login",
                f"User logged in: {user.username}",
                severity="info",
                category="security",
                metadata={
                    "user_id": user.user_id,
                    "username": user.username
                }
            )

            response_data = {
                "user": self.user_store.to_user_response(user).model_dump(),
                "tokens": token_pair.model_dump()
            }

            response_body = json.dumps(response_data, default=json_datetime_serializer)
            return web.Response(body=response_body, status=200, content_type='application/json')

        except Exception as e:
            logger.error("login_error",
                        error=str(e),
                        error_type=type(e).__name__)
            return web.json_response(
                AuthError(error="Login failed").model_dump(),
                status=500
            )

    async def logout(self, request: web.Request) -> web.Response:
        """Logout user by blacklisting token."""
        try:
            # Get token from Authorization header
            auth_header = request.headers.get('Authorization')
            if not auth_header or not auth_header.startswith('Bearer '):
                return web.json_response(
                    AuthError(error="Missing or invalid authorization header").model_dump(),
                    status=401
                )

            token = auth_header.split(' ')[1]

            # Blacklist the token
            success = self.jwt_manager.blacklist_token(token)

            if success:
                logger.info("user_logged_out")
                event_logger.log_event(
                    "user_logout",
                    "User logged out successfully",
                    severity="info",
                    category="security"
                )
                return web.json_response({"message": "Logged out successfully"})
            else:
                return web.json_response(
                    AuthError(error="Logout failed").model_dump(),
                    status=500
                )

        except Exception as e:
            logger.error("logout_error", error=str(e))
            return web.json_response(
                AuthError(error="Logout failed").model_dump(),
                status=500
            )

    async def refresh_token(self, request: web.Request) -> web.Response:
        """Refresh access token using refresh token."""
        try:
            data = await request.json()
            token_refresh = TokenRefresh(**data)

            # Verify refresh token
            payload = self.jwt_manager.verify_token(
                token_refresh.refresh_token,
                expected_type="refresh"
            )

            if not payload:
                logger.warning("token_refresh_failed_invalid_token")
                return web.json_response(
                    AuthError(error="Invalid or expired refresh token").model_dump(),
                    status=401
                )

            # Get user
            user = await self.user_store.get_user_by_id(payload.sub)
            if not user:
                return web.json_response(
                    AuthError(error="User not found").model_dump(),
                    status=404
                )

            # Create new token pair
            token_pair = self.jwt_manager.create_token_pair(user)

            logger.info("token_refreshed", user_id=user.user_id)

            return web.json_response(token_pair.model_dump())

        except Exception as e:
            logger.error("token_refresh_error", error=str(e))
            return web.json_response(
                AuthError(error="Token refresh failed").model_dump(),
                status=500
            )

    async def get_current_user(self, request: web.Request) -> web.Response:
        """Get current authenticated user."""
        try:
            # Verify token and get user
            user = await self._get_current_user_from_token(request)
            if not user:
                return web.json_response(
                    AuthError(error="Unauthorized").model_dump(),
                    status=401
                )

            return web.json_response(
                self.user_store.to_user_response(user).model_dump()
            )

        except Exception as e:
            logger.error("get_current_user_error", error=str(e))
            return web.json_response(
                AuthError(error="Failed to get user").model_dump(),
                status=500
            )

    async def change_password(self, request: web.Request) -> web.Response:
        """Change user password."""
        try:
            user = await self._get_current_user_from_token(request)
            if not user:
                return web.json_response(
                    AuthError(error="Unauthorized").model_dump(),
                    status=401
                )

            data = await request.json()
            password_change = PasswordChange(**data)

            success = await self.user_store.change_password(
                user.user_id,
                password_change.current_password,
                password_change.new_password
            )

            if success:
                logger.info("password_changed", user_id=user.user_id)
                event_logger.log_event(
                    "password_changed",
                    f"Password changed for user: {user.user_id}",
                    severity="info",
                    category="security",
                    metadata={"user_id": user.user_id}
                )
                return web.json_response({"message": "Password changed successfully"})
            else:
                return web.json_response(
                    AuthError(error="Password change failed").model_dump(),
                    status=400
                )

        except ValueError as e:
            return web.json_response(
                AuthError(error=str(e)).model_dump(),
                status=400
            )
        except Exception as e:
            logger.error("password_change_error", error=str(e))
            return web.json_response(
                AuthError(error="Password change failed").model_dump(),
                status=500
            )

    async def list_users(self, request: web.Request) -> web.Response:
        """List all users (admin only)."""
        try:
            user = await self._get_current_user_from_token(request)
            if not user or "admin" not in user.roles:
                return web.json_response(
                    AuthError(error="Forbidden").model_dump(),
                    status=403
                )

            limit = int(request.query.get('limit', 100))
            offset = int(request.query.get('offset', 0))

            users = await self.user_store.list_users(limit, offset)
            total = await self.user_store.get_user_count()

            return web.json_response({
                "users": [u.model_dump() for u in users],
                "total": total,
                "limit": limit,
                "offset": offset
            })

        except Exception as e:
            logger.error("list_users_error", error=str(e))
            return web.json_response(
                AuthError(error="Failed to list users").model_dump(),
                status=500
            )

    async def get_user(self, request: web.Request) -> web.Response:
        """Get user by ID (admin only)."""
        try:
            current_user = await self._get_current_user_from_token(request)
            if not current_user or "admin" not in current_user.roles:
                return web.json_response(
                    AuthError(error="Forbidden").model_dump(),
                    status=403
                )

            user_id = request.match_info['user_id']
            user = await self.user_store.get_user_by_id(user_id)

            if not user:
                return web.json_response(
                    AuthError(error="User not found").model_dump(),
                    status=404
                )

            return web.json_response(
                self.user_store.to_user_response(user).model_dump()
            )

        except Exception as e:
            logger.error("get_user_error", error=str(e))
            return web.json_response(
                AuthError(error="Failed to get user").model_dump(),
                status=500
            )

    async def assign_roles(self, request: web.Request) -> web.Response:
        """Assign roles to user (admin only)."""
        try:
            current_user = await self._get_current_user_from_token(request)
            if not current_user or "admin" not in current_user.roles:
                return web.json_response(
                    AuthError(error="Forbidden").model_dump(),
                    status=403
                )

            user_id = request.match_info['user_id']
            data = await request.json()
            role_assignment = RoleAssignment(user_id=user_id, **data)

            success = await self.user_store.assign_roles(
                role_assignment.user_id,
                role_assignment.roles
            )

            if success:
                logger.info("roles_assigned",
                           user_id=role_assignment.user_id,
                           roles=role_assignment.roles)
                event_logger.log_event(
                    "roles_assigned",
                    f"Roles assigned to user: {role_assignment.user_id}",
                    severity="info",
                    category="security",
                    metadata={
                        "user_id": role_assignment.user_id,
                        "roles": role_assignment.roles,
                        "assigned_by": current_user.user_id
                    }
                )
                return web.json_response({"message": "Roles assigned successfully"})
            else:
                return web.json_response(
                    AuthError(error="Failed to assign roles").model_dump(),
                    status=400
                )

        except Exception as e:
            logger.error("assign_roles_error", error=str(e))
            return web.json_response(
                AuthError(error="Failed to assign roles").model_dump(),
                status=500
            )

    async def delete_user(self, request: web.Request) -> web.Response:
        """Delete user (admin only)."""
        try:
            current_user = await self._get_current_user_from_token(request)
            if not current_user or "admin" not in current_user.roles:
                return web.json_response(
                    AuthError(error="Forbidden").model_dump(),
                    status=403
                )

            user_id = request.match_info['user_id']

            # Prevent self-deletion
            if user_id == current_user.user_id:
                return web.json_response(
                    AuthError(error="Cannot delete your own account").model_dump(),
                    status=400
                )

            success = await self.user_store.delete_user(user_id)

            if success:
                logger.info("user_deleted",
                           user_id=user_id,
                           deleted_by=current_user.user_id)
                event_logger.log_event(
                    "user_deleted",
                    f"User deleted: {user_id}",
                    severity="warning",
                    actionable=True,
                    category="security",
                    metadata={
                        "user_id": user_id,
                        "deleted_by": current_user.user_id
                    }
                )
                return web.json_response({"message": "User deleted successfully"})
            else:
                return web.json_response(
                    AuthError(error="User not found").model_dump(),
                    status=404
                )

        except Exception as e:
            logger.error("delete_user_error", error=str(e))
            return web.json_response(
                AuthError(error="Failed to delete user").model_dump(),
                status=500
            )

    async def service_auth(self, request: web.Request) -> web.Response:
        """Service-to-service authentication."""
        try:
            data = await request.json()
            service_request = ServiceAuthRequest(**data)

            # Verify service credentials (implement your own logic)
            # For now, we'll use a simple check
            # In production, store service secrets in Redis/environment
            if service_request.service_secret != "CHANGE_THIS_SERVICE_SECRET":
                logger.warning("service_auth_failed",
                              service=service_request.service_name)
                event_logger.log_event(
                    "service_auth_failed",
                    f"Service authentication failed: {service_request.service_name}",
                    severity="error",
                    actionable=True,
                    category="security",
                    metadata={"service": service_request.service_name}
                )
                return web.json_response(
                    AuthError(error="Invalid service credentials").model_dump(),
                    status=401
                )

            # Create service token
            service_token = self.jwt_manager.create_service_token(
                service_request.service_name
            )

            logger.info("service_authenticated",
                       service=service_request.service_name)

            return web.json_response({
                "service_token": service_token,
                "token_type": "service",
                "expires_in": 86400  # 24 hours
            })

        except Exception as e:
            logger.error("service_auth_error", error=str(e))
            return web.json_response(
                AuthError(error="Service authentication failed").model_dump(),
                status=500
            )

    async def validate_token(self, request: web.Request) -> web.Response:
        """Validate a JWT token (for other services to verify tokens)."""
        try:
            auth_header = request.headers.get('Authorization')
            if not auth_header or not auth_header.startswith('Bearer '):
                return web.json_response(
                    AuthError(error="Missing or invalid authorization header").model_dump(),
                    status=401
                )

            token = auth_header.split(' ')[1]

            # Verify token
            payload = self.jwt_manager.verify_token(token)

            if not payload:
                return web.json_response(
                    {"valid": False, "error": "Invalid or expired token"}
                )

            return web.json_response({
                "valid": True,
                "user_id": payload.sub,
                "username": payload.username,
                "roles": payload.roles,
                "token_type": payload.token_type
            })

        except Exception as e:
            logger.error("validate_token_error", error=str(e))
            return web.json_response(
                {"valid": False, "error": "Validation failed"}
            )

    async def _get_current_user_from_token(self, request: web.Request):
        """Extract and validate user from Authorization header."""
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return None

        token = auth_header.split(' ')[1]

        # Verify token
        payload = self.jwt_manager.verify_token(token, expected_type="access")
        if not payload:
            return None

        # Get user
        user = await self.user_store.get_user_by_id(payload.sub)
        return user


def main():
    """Service entry point."""
    config = get_config()

    logger.info("starting_auth_service",
               host=config.host,
               port=config.port)

    # Initialize service
    service = AuthService()

    # Run web server
    web.run_app(
        service.app,
        host=config.host,
        port=config.port,
        access_log=None  # We use structured logging instead
    )


if __name__ == "__main__":
    main()
