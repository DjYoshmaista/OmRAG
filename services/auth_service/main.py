"""
Auth Service - User authentication and authorization.

Provides JWT-based authentication, user management, and service-to-service auth.
"""

from aiohttp import web
import time
import redis.asyncio as redis
import traceback
import json
import os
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

try:
    from services.auth_service.config import get_config
    from services.auth_service.models import (
        APIKeyCreate,
        APIKeyInfo,
        APIKeyResponse,
        AuthError,
        MFAEnrollRequest,
        MFAEnrollResponse,
        MFAStatus,
        MFAVerifyEnrollment,
        MFAVerifyLogin,
        PasswordChange,
        RoleAssignment,
        ServiceAuthRequest,
        TokenRefresh,
        UserCreate,
        UserLogin,
    )
    from services.auth_service.password import PasswordManager
    from services.auth_service.jwt_manager import JWTManager
    from services.auth_service.user_store import UserStore
    from services.auth_service.oauth_providers import create_oauth_provider, OAuthConfig
    from services.auth_service.api_keys import APIKeyManager
    from services.auth_service.mfa import MFAManager
    from services.auth_service.rate_limiter import RateLimiter, RateLimitTier
except ModuleNotFoundError:
    import os
    import sys
    sys.path.append(os.path.dirname(__file__))
    from config import get_config  # type: ignore
    from models import (  # type: ignore
        APIKeyCreate,
        APIKeyInfo,
        APIKeyResponse,
        AuthError,
        MFAEnrollRequest,
        MFAEnrollResponse,
        MFAStatus,
        MFAVerifyEnrollment,
        MFAVerifyLogin,
        PasswordChange,
        RoleAssignment,
        ServiceAuthRequest,
        TokenRefresh,
        UserCreate,
        UserLogin,
    )
    from password import PasswordManager  # type: ignore
    from jwt_manager import JWTManager  # type: ignore
    from user_store import UserStore  # type: ignore
    from oauth_providers import create_oauth_provider, OAuthConfig  # type: ignore
    from api_keys import APIKeyManager  # type: ignore
    from mfa import MFAManager  # type: ignore
    from rate_limiter import RateLimiter, RateLimitTier  # type: ignore
import base64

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
        if self.config.jwt.secret_key == "CHANGE_THIS_IN_PRODUCTION_USE_STRONG_SECRET":
            # Fail-fast in strict environments; warn otherwise
            if os.getenv("AUTH_FAIL_ON_DEFAULT_SECRET", "false").lower() == "true":
                raise RuntimeError("JWT secret_key is using the default value; set AUTH_JWT__SECRET_KEY")
            logger.warning(
                "auth_default_secret_in_use",
                message="JWT secret_key is using the default value; set AUTH_JWT__SECRET_KEY for non-dev environments"
            )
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
        self.api_key_manager = APIKeyManager(self.redis_client, self.config.password.bcrypt_rounds)
        self.mfa_manager = MFAManager(self.redis_client, issuer_name="OmRAG", bcrypt_rounds=self.config.password.bcrypt_rounds)
        self.rate_limiter = RateLimiter(self.redis_client)

        # Initialize OAuth providers
        self.oauth_providers = {}
        self._init_oauth_providers()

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

    def _init_oauth_providers(self):
        """Initialize OAuth providers based on configuration."""
        oauth_config = self.config.oauth

        # Initialize Google OAuth if enabled
        if oauth_config.google_enabled and oauth_config.google_client_id:
            google_config = OAuthConfig(
                client_id=oauth_config.google_client_id,
                client_secret=oauth_config.google_client_secret,
                redirect_uri=oauth_config.google_redirect_uri,
                scope=oauth_config.google_scope,
                authorize_url="https://accounts.google.com/o/oauth2/v2/auth",
                token_url="https://oauth2.googleapis.com/token",
                userinfo_url="https://www.googleapis.com/oauth2/v2/userinfo",
            )
            self.oauth_providers["google"] = create_oauth_provider("google", google_config)
            logger.info("oauth_provider_initialized", provider="google")

        # Initialize GitHub OAuth if enabled
        if oauth_config.github_enabled and oauth_config.github_client_id:
            github_config = OAuthConfig(
                client_id=oauth_config.github_client_id,
                client_secret=oauth_config.github_client_secret,
                redirect_uri=oauth_config.github_redirect_uri,
                scope=oauth_config.github_scope,
                authorize_url="https://github.com/login/oauth/authorize",
                token_url="https://github.com/login/oauth/access_token",
                userinfo_url="https://api.github.com/user",
            )
            self.oauth_providers["github"] = create_oauth_provider("github", github_config)
            logger.info("oauth_provider_initialized", provider="github")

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

        # OAuth endpoints
        self.app.router.add_get('/api/v1/auth/oauth/{provider}', self.oauth_login)
        self.app.router.add_get('/api/v1/auth/oauth/callback/{provider}', self.oauth_callback)

        # API Key endpoints
        self.app.router.add_post('/api/v1/api-keys', self.create_api_key)
        self.app.router.add_get('/api/v1/api-keys', self.list_api_keys)
        self.app.router.add_get('/api/v1/api-keys/{key_id}', self.get_api_key_info)
        self.app.router.add_delete('/api/v1/api-keys/{key_id}', self.delete_api_key)

        # MFA endpoints
        self.app.router.add_post('/api/v1/mfa/enroll', self.mfa_enroll)
        self.app.router.add_post('/api/v1/mfa/verify-enrollment', self.mfa_verify_enrollment)
        self.app.router.add_post('/api/v1/mfa/verify', self.mfa_verify_login)
        self.app.router.add_get('/api/v1/mfa/status', self.mfa_status)
        self.app.router.add_delete('/api/v1/mfa', self.mfa_disable)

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
        self.app.router.add_post('/api/v1/auth/validate-api-key', self.validate_api_key_endpoint)

        # Internal endpoints (for other services)
        self.app.router.add_post('/api/v1/internal/rate-limit', self.check_rate_limit_internal)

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
        except Exception as e:
            logger.warning("login_malformed_json", error=str(e))
            return web.json_response(
                AuthError(error="Invalid JSON payload").model_dump(),
                status=400
            )

        try:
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

        except ValueError as e:
            logger.warning("login_validation_failed", error=str(e))
            return web.json_response(
                AuthError(error=str(e)).model_dump(),
                status=400
            )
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
            success = await self.jwt_manager.blacklist_token(token)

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
            payload = await self.jwt_manager.verify_token(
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

            response_body = json.dumps(
                self.user_store.to_user_response(user).model_dump(),
                default=json_datetime_serializer
            )
            return web.Response(body=response_body, status=200, content_type='application/json')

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

            response_data = {
                "users": [u.model_dump() for u in users],
                "total": total,
                "limit": limit,
                "offset": offset
            }
            response_body = json.dumps(response_data, default=json_datetime_serializer)
            return web.Response(body=response_body, status=200, content_type='application/json')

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

            response_body = json.dumps(
                self.user_store.to_user_response(user).model_dump(),
                default=json_datetime_serializer
            )
            return web.Response(body=response_body, status=200, content_type='application/json')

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
                    {"valid": False, "error": "Missing or invalid authorization header"},
                    status=401
                )

            token = auth_header.split(' ')[1]

            # Verify token
            payload = await self.jwt_manager.verify_token(token)

            if not payload:
                return web.json_response(
                    {"valid": False, "error": "Invalid or expired token"},
                    status=200
                )

            # Build response based on token type
            response_data = {
                "valid": True,
                "token_type": payload.token_type
            }

            # Add user-specific fields if it's a user token
            if payload.token_type in ["access", "refresh"]:
                response_data.update({
                    "user_id": payload.sub,
                    "username": getattr(payload, 'username', None),
                    "roles": getattr(payload, 'roles', [])
                })
            elif payload.token_type == "service":
                response_data.update({
                    "service_name": payload.sub
                })

            return web.json_response(response_data)

        except Exception as e:
            logger.error("validate_token_error", error=str(e))
            return web.json_response(
                {"valid": False, "error": "Validation failed"},
                status=200
            )

    async def oauth_login(self, request: web.Request) -> web.Response:
        """Initiate OAuth login flow.

        GET /api/v1/auth/oauth/{provider}

        Generates authorization URL and redirects user to OAuth provider.
        Stores state parameter in Redis for CSRF protection.
        """
        try:
            provider_name = request.match_info['provider']
            provider = self.oauth_providers.get(provider_name)

            if not provider:
                return web.json_response(
                    AuthError(error=f"OAuth provider '{provider_name}' not configured").model_dump(),
                    status=400
                )

            # Generate state parameter for CSRF protection
            state = provider.generate_state()

            # Store state in Redis with 10-minute expiration
            await self.redis_client.setex(
                f"oauth_state:{state}",
                600,  # 10 minutes
                provider_name
            )

            # Generate authorization URL
            auth_url = provider.get_authorization_url(state)

            logger.info("oauth_login_initiated",
                       provider=provider_name,
                       state=state)

            event_logger.log_event(
                "oauth_login_initiated",
                f"OAuth login started for provider: {provider_name}",
                severity="info",
                category="security",
                metadata={"provider": provider_name}
            )

            # Redirect to OAuth provider
            raise web.HTTPFound(auth_url)

        except web.HTTPFound:
            raise  # Re-raise redirect
        except Exception as e:
            logger.error("oauth_login_error",
                        provider=provider_name,
                        error=str(e))
            return web.json_response(
                AuthError(error="OAuth login failed").model_dump(),
                status=500
            )

    async def oauth_callback(self, request: web.Request) -> web.Response:
        """Handle OAuth callback.

        GET /api/v1/auth/oauth/callback/{provider}?code=...&state=...

        Validates state parameter, exchanges code for token,
        retrieves user info, creates or updates user, and issues JWT tokens.
        """
        try:
            provider_name = request.match_info['provider']
            provider = self.oauth_providers.get(provider_name)

            if not provider:
                return web.json_response(
                    AuthError(error=f"OAuth provider '{provider_name}' not configured").model_dump(),
                    status=400
                )

            # Extract query parameters
            code = request.query.get('code')
            state = request.query.get('state')
            error = request.query.get('error')

            # Check for OAuth error
            if error:
                logger.warning("oauth_callback_error",
                             provider=provider_name,
                             error=error)
                return web.json_response(
                    AuthError(error=f"OAuth error: {error}").model_dump(),
                    status=400
                )

            # Validate required parameters
            if not code or not state:
                return web.json_response(
                    AuthError(error="Missing code or state parameter").model_dump(),
                    status=400
                )

            # Verify state parameter (CSRF protection)
            stored_provider = await self.redis_client.get(f"oauth_state:{state}")
            if not stored_provider or stored_provider != provider_name:
                logger.warning("oauth_state_mismatch",
                             provider=provider_name,
                             state=state)
                return web.json_response(
                    AuthError(error="Invalid state parameter").model_dump(),
                    status=400
                )

            # Delete used state
            await self.redis_client.delete(f"oauth_state:{state}")

            # Exchange code for access token
            token_data = await provider.exchange_code_for_token(code)
            access_token = token_data.get('access_token')

            if not access_token:
                return web.json_response(
                    AuthError(error="Failed to obtain access token").model_dump(),
                    status=500
                )

            # Get user info from provider
            user_info = await provider.get_user_info(access_token)

            # Extract email and name from provider-specific format
            email = user_info.get('email')
            if not email:
                return web.json_response(
                    AuthError(error="Email not provided by OAuth provider").model_dump(),
                    status=400
                )

            # Extract name (provider-specific)
            name = user_info.get('name') or user_info.get('login') or email.split('@')[0]

            # Create or update user
            # Check if user exists by email
            user = await self.user_store.get_user_by_email(email)

            if not user:
                # Create new user from OAuth data
                from models import UserCreate
                user_create = UserCreate(
                    username=email,  # Use email as username
                    email=email,
                    password=self.password_manager.generate_random_password(),  # Random password (won't be used)
                    full_name=name
                )
                user = await self.user_store.create_user(user_create)

                if not user:
                    return web.json_response(
                        AuthError(error="Failed to create user").model_dump(),
                        status=500
                    )

                logger.info("oauth_user_created",
                           provider=provider_name,
                           user_id=user.user_id,
                           email=email)
                event_logger.log_event(
                    "oauth_user_created",
                    f"User created via OAuth: {email}",
                    severity="info",
                    category="security",
                    metadata={
                        "provider": provider_name,
                        "user_id": user.user_id,
                        "email": email
                    }
                )
            else:
                logger.info("oauth_user_login",
                           provider=provider_name,
                           user_id=user.user_id,
                           email=email)

            # Create JWT token pair
            token_pair = self.jwt_manager.create_token_pair(user)

            logger.info("oauth_login_successful",
                       provider=provider_name,
                       user_id=user.user_id)

            event_logger.log_event(
                "oauth_login_successful",
                f"Successful OAuth login via {provider_name}",
                severity="info",
                category="security",
                metadata={
                    "provider": provider_name,
                    "user_id": user.user_id,
                    "email": email
                }
            )

            # Return tokens (in production, redirect to frontend with tokens)
            return web.json_response({
                "access_token": token_pair.access_token,
                "refresh_token": token_pair.refresh_token,
                "token_type": "Bearer",
                "expires_in": self.config.jwt.access_token_expire_minutes * 60,
                "user": self.user_store.to_user_response(user).model_dump()
            })

        except Exception as e:
            logger.error("oauth_callback_error",
                        provider=provider_name,
                        error=str(e),
                        traceback=traceback.format_exc())
            return web.json_response(
                AuthError(error="OAuth callback failed").model_dump(),
                status=500
            )

    async def create_api_key(self, request: web.Request) -> web.Response:
        """Create a new API key for the authenticated user.

        POST /api/v1/api-keys

        Request Body:
            {
                "name": "Production API",
                "scopes": ["read", "write"],
                "expires_in_days": 90
            }

        Response:
            {
                "key_id": "key_abc123",
                "name": "Production API",
                "api_key": "omrag_xyz789...",  // SHOWN ONLY ONCE!
                "scopes": ["read", "write"],
                "created_at": "2025-01-01T00:00:00Z",
                "expires_at": "2025-04-01T00:00:00Z"
            }
        """
        try:
            # Authenticate user
            current_user = await self._get_current_user_from_token(request)
            if not current_user:
                return web.json_response(
                    AuthError(error="Unauthorized").model_dump(),
                    status=401
                )

            # Parse request
            data = await request.json()
            key_create = APIKeyCreate(**data)

            # Create API key
            api_key, plain_key = await self.api_key_manager.create_api_key(
                user_id=current_user.user_id,
                name=key_create.name,
                scopes=key_create.scopes,
                expires_in_days=key_create.expires_in_days
            )

            logger.info("api_key_created",
                       key_id=api_key.key_id,
                       user_id=current_user.user_id,
                       name=key_create.name)

            event_logger.log_event(
                "api_key_created",
                f"API key created: {key_create.name}",
                severity="info",
                category="security",
                metadata={
                    "key_id": api_key.key_id,
                    "user_id": current_user.user_id,
                    "scopes": key_create.scopes
                }
            )

            # Return API key with plain text (ONLY TIME it's shown!)
            response = APIKeyResponse(
                key_id=api_key.key_id,
                name=api_key.name,
                api_key=plain_key,
                scopes=api_key.scopes,
                created_at=api_key.created_at,
                expires_at=api_key.expires_at
            )

            response_body = json.dumps(
                response.model_dump(),
                default=json_datetime_serializer
            )
            return web.Response(body=response_body, status=201, content_type='application/json')

        except Exception as e:
            logger.error("create_api_key_error",
                        error=str(e),
                        traceback=traceback.format_exc())
            return web.json_response(
                AuthError(error="Failed to create API key").model_dump(),
                status=500
            )

    async def list_api_keys(self, request: web.Request) -> web.Response:
        """List all API keys for the authenticated user.

        GET /api/v1/api-keys

        Response:
            {
                "api_keys": [
                    {
                        "key_id": "key_abc123",
                        "name": "Production API",
                        "scopes": ["read", "write"],
                        "created_at": "2025-01-01T00:00:00Z",
                        "last_used_at": "2025-01-15T12:00:00Z",
                        "expires_at": "2025-04-01T00:00:00Z",
                        "is_active": true
                    }
                ]
            }
        """
        try:
            # Authenticate user
            current_user = await self._get_current_user_from_token(request)
            if not current_user:
                return web.json_response(
                    AuthError(error="Unauthorized").model_dump(),
                    status=401
                )

            # Get user's API keys
            api_keys = await self.api_key_manager.list_user_api_keys(current_user.user_id)

            # Convert to response format (without plain keys)
            keys_info = [
                APIKeyInfo(
                    key_id=key.key_id,
                    name=key.name,
                    scopes=key.scopes,
                    created_at=key.created_at,
                    last_used_at=key.last_used_at,
                    expires_at=key.expires_at,
                    is_active=key.is_active
                ).model_dump()
                for key in api_keys
            ]

            response_body = json.dumps(
                {"api_keys": keys_info},
                default=json_datetime_serializer
            )
            return web.Response(body=response_body, status=200, content_type='application/json')

        except Exception as e:
            logger.error("list_api_keys_error",
                        error=str(e))
            return web.json_response(
                AuthError(error="Failed to list API keys").model_dump(),
                status=500
            )

    async def get_api_key_info(self, request: web.Request) -> web.Response:
        """Get information about a specific API key.

        GET /api/v1/api-keys/{key_id}
        """
        try:
            # Authenticate user
            current_user = await self._get_current_user_from_token(request)
            if not current_user:
                return web.json_response(
                    AuthError(error="Unauthorized").model_dump(),
                    status=401
                )

            key_id = request.match_info['key_id']

            # Get API key
            api_key = await self.api_key_manager.get_api_key(key_id)
            if not api_key:
                return web.json_response(
                    AuthError(error="API key not found").model_dump(),
                    status=404
                )

            # Verify ownership
            if api_key.user_id != current_user.user_id:
                return web.json_response(
                    AuthError(error="Forbidden").model_dump(),
                    status=403
                )

            # Return key info (without plain key)
            key_info = APIKeyInfo(
                key_id=api_key.key_id,
                name=api_key.name,
                scopes=api_key.scopes,
                created_at=api_key.created_at,
                last_used_at=api_key.last_used_at,
                expires_at=api_key.expires_at,
                is_active=api_key.is_active
            )

            response_body = json.dumps(
                key_info.model_dump(),
                default=json_datetime_serializer
            )
            return web.Response(body=response_body, status=200, content_type='application/json')

        except Exception as e:
            logger.error("get_api_key_info_error",
                        error=str(e))
            return web.json_response(
                AuthError(error="Failed to get API key info").model_dump(),
                status=500
            )

    async def delete_api_key(self, request: web.Request) -> web.Response:
        """Delete (permanently remove) an API key.

        DELETE /api/v1/api-keys/{key_id}
        """
        try:
            # Authenticate user
            current_user = await self._get_current_user_from_token(request)
            if not current_user:
                return web.json_response(
                    AuthError(error="Unauthorized").model_dump(),
                    status=401
                )

            key_id = request.match_info['key_id']

            # Get API key to verify ownership
            api_key = await self.api_key_manager.get_api_key(key_id)
            if not api_key:
                return web.json_response(
                    AuthError(error="API key not found").model_dump(),
                    status=404
                )

            # Verify ownership
            if api_key.user_id != current_user.user_id:
                return web.json_response(
                    AuthError(error="Forbidden").model_dump(),
                    status=403
                )

            # Delete key
            success = await self.api_key_manager.delete_api_key(key_id)

            if success:
                logger.info("api_key_deleted",
                           key_id=key_id,
                           user_id=current_user.user_id)

                event_logger.log_event(
                    "api_key_deleted",
                    f"API key deleted: {api_key.name}",
                    severity="info",
                    category="security",
                    metadata={
                        "key_id": key_id,
                        "user_id": current_user.user_id
                    }
                )

                return web.json_response({"message": "API key deleted successfully"})
            else:
                return web.json_response(
                    AuthError(error="Failed to delete API key").model_dump(),
                    status=500
                )

        except Exception as e:
            logger.error("delete_api_key_error",
                        error=str(e))
            return web.json_response(
                AuthError(error="Failed to delete API key").model_dump(),
                status=500
            )

    async def validate_api_key_endpoint(self, request: web.Request) -> web.Response:
        """Validate an API key (for other services).

        POST /api/v1/auth/validate-api-key

        Request Body:
            {"api_key": "omrag_xyz123..."}

        Response:
            {
                "valid": true,
                "user_id": "user_123",
                "username": "john_doe",
                "email": "john@example.com",
                "scopes": ["read", "write"],
                "key_id": "key_abc123"
            }
        """
        try:
            data = await request.json()
            api_key = data.get('api_key')

            if not api_key:
                return web.json_response(
                    {"valid": False, "error": "Missing api_key parameter"},
                    status=200
                )

            # Validate API key
            key_info = await self.api_key_manager.validate_api_key(api_key)

            if not key_info:
                return web.json_response(
                    {"valid": False, "error": "Invalid or expired API key"},
                    status=200
                )

            # Get user information
            user = await self.user_store.get_user_by_id(key_info.user_id)

            if not user:
                return web.json_response(
                    {"valid": False, "error": "User not found"},
                    status=200
                )

            # Return validation result with user info
            return web.json_response({
                "valid": True,
                "user_id": user.user_id,
                "username": user.username,
                "email": user.email,
                "roles": user.roles,
                "scopes": key_info.scopes,
                "key_id": key_info.key_id
            })

        except Exception as e:
            logger.error("validate_api_key_error", error=str(e))
            return web.json_response(
                {"valid": False, "error": "Validation failed"},
                status=200
            )

    async def mfa_enroll(self, request: web.Request) -> web.Response:
        """Start MFA enrollment (requires authentication).

        POST /api/v1/mfa/enroll
        Authorization: Bearer <access_token>

        Response: {
            "secret": "JBSWY3DPEHPK3PXP",
            "qr_code": "<base64-encoded PNG>",
            "backup_codes": ["a1b2c3d4", "e5f6g7h8", ...]
        }
        """
        try:
            # Authenticate user
            user = await self._get_current_user_from_token(request)
            if not user:
                return web.json_response(
                    {"error": "Unauthorized"},
                    status=401
                )

            # Check if already enrolled
            if await self.mfa_manager.is_mfa_enabled(user.user_id):
                return web.json_response(
                    {"error": "MFA already enabled. Disable first to re-enroll."},
                    status=400
                )

            # Start enrollment
            secret, qr_code_bytes, backup_codes = await self.mfa_manager.enroll_user(
                user.user_id,
                user.email
            )

            # Encode QR code to base64 for JSON response
            qr_code_b64 = base64.b64encode(qr_code_bytes).decode('utf-8')

            logger.info("mfa_enrollment_started",
                       user_id=user.user_id,
                       username=user.username)
            event_logger.log_event(
                "mfa_enrollment_started",
                f"User {user.username} started MFA enrollment",
                severity="info",
                category="security",
                metadata={"user_id": user.user_id}
            )

            return web.json_response({
                "secret": secret,
                "qr_code": qr_code_b64,
                "backup_codes": backup_codes
            })

        except Exception as e:
            logger.error("mfa_enroll_error",
                        error=str(e),
                        traceback=traceback.format_exc())
            return web.json_response(
                {"error": "MFA enrollment failed"},
                status=500
            )

    async def mfa_verify_enrollment(self, request: web.Request) -> web.Response:
        """Verify MFA enrollment with TOTP code (requires authentication).

        POST /api/v1/mfa/verify-enrollment
        Authorization: Bearer <access_token>
        Body: {"code": "123456"}

        Response: {"success": true, "message": "MFA enabled successfully"}
        """
        try:
            # Authenticate user
            user = await self._get_current_user_from_token(request)
            if not user:
                return web.json_response(
                    {"error": "Unauthorized"},
                    status=401
                )

            # Parse request
            data = await request.json()
            verify_req = MFAVerifyEnrollment(**data)

            # Verify and enable MFA
            success = await self.mfa_manager.verify_and_enable(
                user.user_id,
                verify_req.code
            )

            if not success:
                return web.json_response(
                    {"error": "Invalid code. Please try again."},
                    status=400
                )

            logger.info("mfa_enabled",
                       user_id=user.user_id,
                       username=user.username)
            event_logger.log_event(
                "mfa_enabled",
                f"User {user.username} enabled MFA",
                severity="info",
                category="security",
                metadata={"user_id": user.user_id}
            )

            return web.json_response({
                "success": True,
                "message": "MFA enabled successfully"
            })

        except Exception as e:
            logger.error("mfa_verify_enrollment_error",
                        error=str(e),
                        traceback=traceback.format_exc())
            return web.json_response(
                {"error": "MFA verification failed"},
                status=500
            )

    async def mfa_verify_login(self, request: web.Request) -> web.Response:
        """Verify MFA code during login (requires authentication).

        POST /api/v1/mfa/verify
        Authorization: Bearer <access_token>
        Body: {
            "code": "123456",
            "is_backup_code": false
        }

        Response: {"success": true, "message": "MFA verification successful"}
        """
        try:
            # Authenticate user
            user = await self._get_current_user_from_token(request)
            if not user:
                return web.json_response(
                    {"error": "Unauthorized"},
                    status=401
                )

            # Parse request
            data = await request.json()
            verify_req = MFAVerifyLogin(**data)

            # Verify code
            success = await self.mfa_manager.verify_login_code(
                user.user_id,
                verify_req.code,
                verify_req.is_backup_code
            )

            if not success:
                logger.warning("mfa_verification_failed",
                              user_id=user.user_id,
                              is_backup=verify_req.is_backup_code)
                return web.json_response(
                    {"error": "Invalid code"},
                    status=400
                )

            logger.info("mfa_verification_successful",
                       user_id=user.user_id,
                       username=user.username,
                       is_backup=verify_req.is_backup_code)
            event_logger.log_event(
                "mfa_verification_successful",
                f"User {user.username} verified MFA code",
                severity="info",
                category="authentication",
                metadata={
                    "user_id": user.user_id,
                    "is_backup_code": verify_req.is_backup_code
                }
            )

            return web.json_response({
                "success": True,
                "message": "MFA verification successful"
            })

        except Exception as e:
            logger.error("mfa_verify_login_error",
                        error=str(e),
                        traceback=traceback.format_exc())
            return web.json_response(
                {"error": "MFA verification failed"},
                status=500
            )

    async def mfa_status(self, request: web.Request) -> web.Response:
        """Get MFA status for current user (requires authentication).

        GET /api/v1/mfa/status
        Authorization: Bearer <access_token>

        Response: {
            "is_enabled": true,
            "enrolled_at": "2025-01-15T10:30:00Z",
            "remaining_backup_codes": 8
        }
        """
        try:
            # Authenticate user
            user = await self._get_current_user_from_token(request)
            if not user:
                return web.json_response(
                    {"error": "Unauthorized"},
                    status=401
                )

            # Get MFA config
            mfa_config = await self.mfa_manager.get_mfa_config(user.user_id)

            if not mfa_config:
                return web.json_response({
                    "is_enabled": False,
                    "enrolled_at": None,
                    "remaining_backup_codes": 0
                })

            remaining_codes = await self.mfa_manager.get_remaining_backup_codes(user.user_id)

            return web.json_response({
                "is_enabled": mfa_config.is_enabled,
                "enrolled_at": mfa_config.enrolled_at.isoformat() if mfa_config.enrolled_at else None,
                "remaining_backup_codes": remaining_codes
            })

        except Exception as e:
            logger.error("mfa_status_error",
                        error=str(e),
                        traceback=traceback.format_exc())
            return web.json_response(
                {"error": "Failed to get MFA status"},
                status=500
            )

    async def mfa_disable(self, request: web.Request) -> web.Response:
        """Disable MFA for current user (requires authentication).

        DELETE /api/v1/mfa
        Authorization: Bearer <access_token>

        Response: {"success": true, "message": "MFA disabled successfully"}
        """
        try:
            # Authenticate user
            user = await self._get_current_user_from_token(request)
            if not user:
                return web.json_response(
                    {"error": "Unauthorized"},
                    status=401
                )

            # Disable MFA
            success = await self.mfa_manager.disable_mfa(user.user_id)

            if not success:
                return web.json_response(
                    {"error": "MFA not enabled"},
                    status=400
                )

            logger.info("mfa_disabled",
                       user_id=user.user_id,
                       username=user.username)
            event_logger.log_event(
                "mfa_disabled",
                f"User {user.username} disabled MFA",
                severity="warning",
                category="security",
                metadata={"user_id": user.user_id}
            )

            return web.json_response({
                "success": True,
                "message": "MFA disabled successfully"
            })

        except Exception as e:
            logger.error("mfa_disable_error",
                        error=str(e),
                        traceback=traceback.format_exc())
            return web.json_response(
                {"error": "Failed to disable MFA"},
                status=500
            )

    async def check_rate_limit_internal(self, request: web.Request) -> web.Response:
        """Check rate limit (internal endpoint for other services).

        POST /api/v1/internal/rate-limit
        Body: {
            "user_id": "user_123",              // Optional
            "api_key_id": "key_abc",            // Optional
            "service_name": "vector-store",     // Optional
            "roles": ["user", "premium"],       // Optional
            "scopes": ["read", "write"]         // Optional
        }

        Response: {
            "allowed": true,
            "limit": 300,
            "remaining": 245,
            "reset_time": 1705334400,
            "retry_after": null
        }
        """
        try:
            data = await request.json()

            user_id = data.get('user_id')
            api_key_id = data.get('api_key_id')
            service_name = data.get('service_name')
            roles = data.get('roles', [])
            scopes = data.get('scopes', [])

            # Determine which rate limit to check
            if user_id:
                # User rate limit
                result = await self.rate_limiter.check_user_rate_limit(user_id, roles)
            elif api_key_id:
                # API key rate limit
                result = await self.rate_limiter.check_api_key_rate_limit(api_key_id, scopes)
            elif service_name:
                # Service rate limit
                result = await self.rate_limiter.check_service_rate_limit(service_name)
            else:
                # No identifier provided
                return web.json_response(
                    {"error": "No identifier provided"},
                    status=400
                )

            return web.json_response({
                "allowed": result.allowed,
                "limit": result.limit,
                "remaining": result.remaining,
                "reset_time": result.reset_time,
                "retry_after": result.retry_after
            })

        except Exception as e:
            logger.error("check_rate_limit_internal_error",
                        error=str(e),
                        traceback=traceback.format_exc())
            return web.json_response(
                {"error": "Rate limit check failed"},
                status=500
            )

    async def _get_current_user_from_token(self, request: web.Request):
        """Extract and validate user from Authorization header."""
        try:
            auth_header = request.headers.get('Authorization')
            if not auth_header or not auth_header.startswith('Bearer '):
                return None

            token = auth_header.split(' ')[1]

            # Verify token
            payload = await self.jwt_manager.verify_token(token, expected_type="access")
            if not payload:
                return None

            # Get user
            user = await self.user_store.get_user_by_id(payload.sub)
            return user
        except Exception as e:
            logger.error("get_user_from_token_error", error=str(e))
            return None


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
