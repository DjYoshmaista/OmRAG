# Phases 9-13 Implementation Plan

**Document Version**: 1.0.0
**Created**: November 25, 2025
**Project**: Omega-RAG (O-RAG)
**Status**: Ready to Begin Phase 9

---

## Executive Summary

This document provides a **comprehensive implementation plan** for Phases 9-13 of the Omega-RAG development roadmap. These phases focus on **production readiness**, **security hardening**, **performance optimization**, and **Kubernetes deployment**.

**Timeline**: 10 weeks (December 2025 - February 2026)
**Team Size**: 1-2 developers
**Prerequisites**: Phases 1-8 complete (✅ ACHIEVED)

### Phase Overview

| Phase | Name | Duration | Focus Area |
|-------|------|----------|------------|
| **9** | Advanced Authentication | 2 weeks | OAuth2, API keys, MFA, per-user rate limiting |
| **10** | Production Hardening | 2 weeks | Circuit breakers, retry logic, error handling |
| **11** | Performance Optimization | 2 weeks | Batch ops, caching, query optimization |
| **12** | Kubernetes Deployment | 2 weeks | K8s manifests, ConfigMaps, Secrets, Ingress |
| **13** | Horizontal Scaling | 2 weeks | HPA, StatefulSets, load balancing |

---

## Table of Contents

1. [Phase 9: Advanced Authentication](#phase-9-advanced-authentication)
2. [Phase 10: Production Hardening](#phase-10-production-hardening)
3. [Phase 11: Performance Optimization](#phase-11-performance-optimization)
4. [Phase 12: Kubernetes Deployment](#phase-12-kubernetes-deployment)
5. [Phase 13: Horizontal Scaling](#phase-13-horizontal-scaling)
6. [Dependencies & Critical Path](#dependencies--critical-path)
7. [Testing Strategy](#testing-strategy)
8. [Success Criteria](#success-criteria)
9. [Risk Mitigation](#risk-mitigation)

---

## Phase 9: Advanced Authentication

**Duration**: 2 weeks (Weeks 17-18, Dec 2-13, 2025)
**Prerequisites**: Phase 7 complete (basic JWT auth working)
**Team**: 1 developer

### Objectives

Extend the existing authentication system with enterprise-grade features for production deployment.

### Detailed Task Breakdown

#### Week 1: OAuth2/OIDC Integration

**Day 1-2: OAuth2 Provider Integration**

**File**: `services/auth_service/oauth_providers.py` (NEW)

Create OAuth2 provider abstraction:
```python
from abc import ABC, abstractmethod
from dataclasses import dataclass
import httpx
import structlog

logger = structlog.get_logger()

@dataclass
class OAuthConfig:
    client_id: str
    client_secret: str
    redirect_uri: str
    authorization_endpoint: str
    token_endpoint: str
    userinfo_endpoint: str
    scopes: list[str]

class OAuthProvider(ABC):
    def __init__(self, config: OAuthConfig):
        self.config = config
        self.client = httpx.AsyncClient()

    @abstractmethod
    async def get_authorization_url(self, state: str) -> str:
        """Generate OAuth authorization URL."""
        pass

    @abstractmethod
    async def exchange_code(self, code: str) -> dict:
        """Exchange authorization code for access token."""
        pass

    @abstractmethod
    async def get_user_info(self, access_token: str) -> dict:
        """Fetch user information from provider."""
        pass

class GoogleOAuthProvider(OAuthProvider):
    """Google OAuth2.0 implementation."""

    async def get_authorization_url(self, state: str) -> str:
        params = {
            "client_id": self.config.client_id,
            "redirect_uri": self.config.redirect_uri,
            "response_type": "code",
            "scope": " ".join(self.config.scopes),
            "state": state,
            "access_type": "offline",
            "prompt": "consent"
        }
        query_string = "&".join(f"{k}={v}" for k, v in params.items())
        return f"{self.config.authorization_endpoint}?{query_string}"

    async def exchange_code(self, code: str) -> dict:
        response = await self.client.post(
            self.config.token_endpoint,
            data={
                "code": code,
                "client_id": self.config.client_id,
                "client_secret": self.config.client_secret,
                "redirect_uri": self.config.redirect_uri,
                "grant_type": "authorization_code"
            }
        )
        response.raise_for_status()
        return response.json()

    async def get_user_info(self, access_token: str) -> dict:
        response = await self.client.get(
            self.config.userinfo_endpoint,
            headers={"Authorization": f"Bearer {access_token}"}
        )
        response.raise_for_status()
        return response.json()

class GitHubOAuthProvider(OAuthProvider):
    """GitHub OAuth2.0 implementation."""
    # Similar implementation for GitHub
```

**File**: `services/auth_service/main.py` (UPDATE)

Add OAuth endpoints:
```python
@routes.get("/api/v1/oauth/{provider}/authorize")
async def oauth_authorize(request):
    """Initiate OAuth flow."""
    provider_name = request.match_info["provider"]
    provider = get_oauth_provider(provider_name)

    # Generate and store state token (CSRF protection)
    state = secrets.token_urlsafe(32)
    await redis_client.setex(f"oauth:state:{state}", 600, provider_name)

    authorization_url = await provider.get_authorization_url(state)
    return web.json_response({"authorization_url": authorization_url})

@routes.get("/api/v1/oauth/{provider}/callback")
async def oauth_callback(request):
    """Handle OAuth callback."""
    provider_name = request.match_info["provider"]
    code = request.query.get("code")
    state = request.query.get("state")

    # Verify state token
    stored_provider = await redis_client.get(f"oauth:state:{state}")
    if not stored_provider or stored_provider.decode() != provider_name:
        raise web.HTTPUnauthorized(reason="Invalid state parameter")

    # Exchange code for tokens
    provider = get_oauth_provider(provider_name)
    tokens = await provider.exchange_code(code)
    user_info = await provider.get_user_info(tokens["access_token"])

    # Create or update user in system
    user = await create_or_update_oauth_user(provider_name, user_info)

    # Generate internal JWT tokens
    access_token = jwt_manager.create_access_token(user["id"], user["roles"])
    refresh_token = jwt_manager.create_refresh_token(user["id"])

    return web.json_response({
        "user": user,
        "tokens": {
            "access_token": access_token,
            "refresh_token": refresh_token
        }
    })
```

**Tests**: `services/auth_service/tests/test_oauth.py` (NEW)
- Test OAuth flow for Google and GitHub
- Test state parameter validation
- Test user creation from OAuth profile
- Test error handling for invalid codes

**Day 3-4: API Key Management**

**File**: `services/auth_service/api_keys.py` (NEW)

```python
from datetime import datetime, timedelta
import secrets
import hashlib
from dataclasses import dataclass
from typing import Optional

@dataclass
class APIKey:
    key_id: str
    key_hash: str  # Never store plain keys
    name: str
    user_id: str
    scopes: list[str]
    created_at: datetime
    expires_at: Optional[datetime]
    last_used_at: Optional[datetime]
    is_active: bool

class APIKeyManager:
    def __init__(self, redis_client):
        self.redis = redis_client

    def generate_key(self) -> tuple[str, str]:
        """Generate API key and return (key_id, plain_key)."""
        key_id = f"orag_{secrets.token_urlsafe(16)}"
        plain_key = secrets.token_urlsafe(32)
        return key_id, plain_key

    def hash_key(self, plain_key: str) -> str:
        """Hash API key for storage."""
        return hashlib.sha256(plain_key.encode()).hexdigest()

    async def create_key(
        self,
        user_id: str,
        name: str,
        scopes: list[str],
        expires_in_days: Optional[int] = None
    ) -> tuple[str, str]:
        """Create new API key."""
        key_id, plain_key = self.generate_key()
        key_hash = self.hash_key(plain_key)

        expires_at = None
        if expires_in_days:
            expires_at = datetime.utcnow() + timedelta(days=expires_in_days)

        api_key = APIKey(
            key_id=key_id,
            key_hash=key_hash,
            name=name,
            user_id=user_id,
            scopes=scopes,
            created_at=datetime.utcnow(),
            expires_at=expires_at,
            last_used_at=None,
            is_active=True
        )

        # Store in Redis
        await self.redis.hset(
            f"api_key:{key_id}",
            mapping={
                "key_hash": key_hash,
                "name": name,
                "user_id": user_id,
                "scopes": ",".join(scopes),
                "created_at": api_key.created_at.isoformat(),
                "expires_at": expires_at.isoformat() if expires_at else "",
                "is_active": "1"
            }
        )

        # Index by user
        await self.redis.sadd(f"user:{user_id}:api_keys", key_id)

        # Return plain key (only time it's visible)
        return key_id, plain_key

    async def validate_key(self, plain_key: str) -> Optional[APIKey]:
        """Validate API key and return key info."""
        # Extract key_id prefix
        if not plain_key.startswith("orag_"):
            return None

        key_hash = self.hash_key(plain_key)

        # Find key by hash (requires scanning, consider optimization)
        # For now, extract key_id from plain_key format
        key_id = plain_key.split("_")[0] + "_" + plain_key.split("_")[1][:16]

        key_data = await self.redis.hgetall(f"api_key:{key_id}")
        if not key_data:
            return None

        # Verify hash matches
        if key_data[b"key_hash"].decode() != key_hash:
            return None

        # Check if active
        if key_data[b"is_active"] != b"1":
            return None

        # Check expiration
        expires_at_str = key_data[b"expires_at"].decode()
        if expires_at_str:
            expires_at = datetime.fromisoformat(expires_at_str)
            if datetime.utcnow() > expires_at:
                return None

        # Update last used
        await self.redis.hset(
            f"api_key:{key_id}",
            "last_used_at",
            datetime.utcnow().isoformat()
        )

        return APIKey(
            key_id=key_id,
            key_hash=key_hash,
            name=key_data[b"name"].decode(),
            user_id=key_data[b"user_id"].decode(),
            scopes=key_data[b"scopes"].decode().split(","),
            created_at=datetime.fromisoformat(key_data[b"created_at"].decode()),
            expires_at=datetime.fromisoformat(expires_at_str) if expires_at_str else None,
            last_used_at=datetime.utcnow(),
            is_active=True
        )
```

**File**: `services/auth_service/main.py` (UPDATE)

Add API key endpoints:
```python
@routes.post("/api/v1/api-keys")
@require_auth
async def create_api_key(request):
    """Create new API key."""
    user_id = request["user_id"]
    data = await request.json()

    key_id, plain_key = await api_key_manager.create_key(
        user_id=user_id,
        name=data["name"],
        scopes=data.get("scopes", ["read"]),
        expires_in_days=data.get("expires_in_days")
    )

    return web.json_response({
        "key_id": key_id,
        "key": plain_key,  # Only returned once
        "message": "Store this key securely. It cannot be retrieved again."
    }, status=201)

@routes.get("/api/v1/api-keys")
@require_auth
async def list_api_keys(request):
    """List user's API keys."""
    user_id = request["user_id"]
    keys = await api_key_manager.list_user_keys(user_id)
    return web.json_response({"keys": keys})

@routes.delete("/api/v1/api-keys/{key_id}")
@require_auth
async def revoke_api_key(request):
    """Revoke API key."""
    user_id = request["user_id"]
    key_id = request.match_info["key_id"]

    await api_key_manager.revoke_key(key_id, user_id)
    return web.json_response({"message": "API key revoked"})
```

**Day 5: Multi-Factor Authentication (MFA)**

**File**: `services/auth_service/mfa.py` (NEW)

```python
import pyotp
import qrcode
import io
import base64

class MFAManager:
    def __init__(self, redis_client):
        self.redis = redis_client

    async def setup_totp(self, user_id: str, username: str) -> dict:
        """Generate TOTP secret and QR code."""
        secret = pyotp.random_base32()

        # Store secret (encrypted in production)
        await self.redis.hset(f"user:{user_id}:mfa", "totp_secret", secret)
        await self.redis.hset(f"user:{user_id}:mfa", "enabled", "0")

        # Generate QR code
        totp_uri = pyotp.totp.TOTP(secret).provisioning_uri(
            name=username,
            issuer_name="OmegaRAG"
        )

        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(totp_uri)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        qr_code_base64 = base64.b64encode(buffer.getvalue()).decode()

        return {
            "secret": secret,
            "qr_code": qr_code_base64,
            "totp_uri": totp_uri
        }

    async def verify_totp(self, user_id: str, token: str) -> bool:
        """Verify TOTP token."""
        mfa_data = await self.redis.hgetall(f"user:{user_id}:mfa")
        if not mfa_data or b"totp_secret" not in mfa_data:
            return False

        secret = mfa_data[b"totp_secret"].decode()
        totp = pyotp.TOTP(secret)

        # Verify with time window
        return totp.verify(token, valid_window=1)

    async def enable_mfa(self, user_id: str):
        """Enable MFA for user."""
        await self.redis.hset(f"user:{user_id}:mfa", "enabled", "1")

    async def disable_mfa(self, user_id: str):
        """Disable MFA for user."""
        await self.redis.hset(f"user:{user_id}:mfa", "enabled", "0")

    async def is_mfa_enabled(self, user_id: str) -> bool:
        """Check if MFA is enabled."""
        mfa_data = await self.redis.hgetall(f"user:{user_id}:mfa")
        if not mfa_data:
            return False
        return mfa_data.get(b"enabled") == b"1"
```

Add MFA endpoints to `main.py` and update login flow to check MFA requirement.

#### Week 2: Rate Limiting and Polish

**Day 6-7: Per-User Rate Limiting**

**File**: `services/auth_service/rate_limiter.py` (NEW)

```python
from datetime import datetime
from typing import Optional

class RateLimiter:
    """Token bucket rate limiter per user/API key."""

    def __init__(self, redis_client):
        self.redis = redis_client

    async def check_rate_limit(
        self,
        identifier: str,  # user_id or api_key_id
        limit: int = 100,  # requests per window
        window: int = 60   # seconds
    ) -> tuple[bool, dict]:
        """
        Check if request is within rate limit.
        Returns (allowed, info_dict)
        """
        key = f"rate_limit:{identifier}"
        now = datetime.utcnow().timestamp()

        # Sliding window log approach
        # Remove old entries
        await self.redis.zremrangebyscore(key, 0, now - window)

        # Count requests in window
        count = await self.redis.zcard(key)

        if count >= limit:
            # Rate limited
            oldest = await self.redis.zrange(key, 0, 0, withscores=True)
            reset_at = oldest[0][1] + window if oldest else now + window

            return False, {
                "allowed": False,
                "limit": limit,
                "remaining": 0,
                "reset_at": int(reset_at)
            }

        # Add current request
        await self.redis.zadd(key, {str(now): now})
        await self.redis.expire(key, window)

        return True, {
            "allowed": True,
            "limit": limit,
            "remaining": limit - count - 1,
            "reset_at": int(now + window)
        }
```

Update `AuthMiddleware` to include rate limiting:
```python
@web.middleware
async def rate_limit_middleware(request, handler):
    """Apply rate limiting to authenticated requests."""
    if hasattr(request, "user_id"):
        identifier = request.user_id
    elif hasattr(request, "api_key_id"):
        identifier = request.api_key_id
    else:
        # Public endpoint, use IP-based rate limiting
        identifier = f"ip:{request.remote}"

    allowed, info = await rate_limiter.check_rate_limit(identifier)

    # Add rate limit headers
    response = await handler(request)
    response.headers["X-RateLimit-Limit"] = str(info["limit"])
    response.headers["X-RateLimit-Remaining"] = str(info["remaining"])
    response.headers["X-RateLimit-Reset"] = str(info["reset_at"])

    if not allowed:
        raise web.HTTPTooManyRequests(
            headers={
                "Retry-After": str(info["reset_at"] - int(datetime.utcnow().timestamp()))
            }
        )

    return response
```

**Day 8-10: Integration, Testing, Documentation**

1. Update all services to support API key authentication
2. Write comprehensive integration tests
3. Update auth service README with OAuth, API key, MFA examples
4. Create user guide for OAuth setup
5. Add Prometheus metrics for:
   - OAuth logins by provider
   - API key usage
   - MFA enrollment rate
   - Rate limit hits per user

### Deliverables

- ✅ OAuth2 integration with Google and GitHub
- ✅ API key CRUD endpoints
- ✅ TOTP-based MFA support
- ✅ Per-user/API-key rate limiting
- ✅ 50+ integration tests
- ✅ Updated documentation

### Testing Checklist

```bash
# OAuth flow tests
pytest services/auth_service/tests/test_oauth.py -v

# API key tests
pytest services/auth_service/tests/test_api_keys.py -v

# MFA tests
pytest services/auth_service/tests/test_mfa.py -v

# Rate limiting tests
pytest services/auth_service/tests/test_rate_limiting.py -v

# Integration tests
pytest tests/integration/test_advanced_auth.py -v
```

---

## Phase 10: Production Hardening

**Duration**: 2 weeks (Weeks 19-20, Dec 16-27, 2025)
**Prerequisites**: Phase 9 complete
**Team**: 1-2 developers

### Objectives

Implement comprehensive error handling, circuit breakers, retry logic, and graceful degradation patterns across all services.

### Detailed Task Breakdown

#### Week 1: Circuit Breakers and Retry Logic

**Day 1-3: Circuit Breaker Implementation**

**File**: `shared/utils/python/circuit_breaker.py` (UPDATE/ENHANCE)

```python
from enum import Enum
from datetime import datetime, timedelta
from typing import Callable, Optional, Any
import asyncio
import structlog

logger = structlog.get_logger()

class CircuitState(Enum):
    CLOSED = "closed"  # Normal operation
    OPEN = "open"      # Failing, rejecting requests
    HALF_OPEN = "half_open"  # Testing if service recovered

class CircuitBreakerConfig:
    failure_threshold: int = 5  # Failures before opening
    success_threshold: int = 2  # Successes to close from half-open
    timeout: int = 60  # Seconds before attempting half-open
    expected_exception: type = Exception

class CircuitBreaker:
    """
    Production-grade circuit breaker with metrics.
    """

    def __init__(self, name: str, config: Optional[CircuitBreakerConfig] = None):
        self.name = name
        self.config = config or CircuitBreakerConfig()
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time: Optional[datetime] = None
        self.metrics = {
            "total_calls": 0,
            "successful_calls": 0,
            "failed_calls": 0,
            "rejected_calls": 0,
            "state_changes": 0
        }

    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to try half-open state."""
        if self.state != CircuitState.OPEN:
            return False
        if not self.last_failure_time:
            return True

        elapsed = (datetime.utcnow() - self.last_failure_time).total_seconds()
        return elapsed >= self.config.timeout

    def _transition_to(self, new_state: CircuitState):
        """Transition to new state with logging."""
        old_state = self.state
        self.state = new_state
        self.metrics["state_changes"] += 1

        logger.warning(
            "circuit_breaker_state_change",
            circuit_name=self.name,
            old_state=old_state.value,
            new_state=new_state.value,
            failure_count=self.failure_count,
            success_count=self.success_count
        )

    async def call(self, func: Callable, *args, **kwargs) -> Any:
        """
        Execute function with circuit breaker protection.
        """
        self.metrics["total_calls"] += 1

        # Check if circuit is open
        if self.state == CircuitState.OPEN:
            if self._should_attempt_reset():
                self._transition_to(CircuitState.HALF_OPEN)
            else:
                self.metrics["rejected_calls"] += 1
                raise CircuitBreakerOpenError(
                    f"Circuit breaker '{self.name}' is open"
                )

        try:
            # Execute function
            if asyncio.iscoroutinefunction(func):
                result = await func(*args, **kwargs)
            else:
                result = func(*args, **kwargs)

            # Success
            self._on_success()
            return result

        except self.config.expected_exception as e:
            # Expected failure
            self._on_failure()
            raise
        except Exception as e:
            # Unexpected error
            logger.error(
                "circuit_breaker_unexpected_error",
                circuit_name=self.name,
                error=str(e)
            )
            raise

    def _on_success(self):
        """Handle successful call."""
        self.metrics["successful_calls"] += 1
        self.failure_count = 0

        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= self.config.success_threshold:
                self._transition_to(CircuitState.CLOSED)
                self.success_count = 0

    def _on_failure(self):
        """Handle failed call."""
        self.metrics["failed_calls"] += 1
        self.failure_count += 1
        self.last_failure_time = datetime.utcnow()

        if self.state == CircuitState.HALF_OPEN:
            self._transition_to(CircuitState.OPEN)
            self.success_count = 0
        elif self.state == CircuitState.CLOSED:
            if self.failure_count >= self.config.failure_threshold:
                self._transition_to(CircuitState.OPEN)

class CircuitBreakerOpenError(Exception):
    """Raised when circuit breaker is open."""
    pass

# Global circuit breaker registry
_circuit_breakers: dict[str, CircuitBreaker] = {}

def get_circuit_breaker(name: str, config: Optional[CircuitBreakerConfig] = None) -> CircuitBreaker:
    """Get or create circuit breaker by name."""
    if name not in _circuit_breakers:
        _circuit_breakers[name] = CircuitBreaker(name, config)
    return _circuit_breakers[name]
```

**Day 4-5: Retry Logic with Exponential Backoff**

**File**: `shared/utils/python/retry.py` (NEW)

```python
import asyncio
from typing import Callable, Optional, Type
from functools import wraps
import structlog

logger = structlog.get_logger()

class RetryConfig:
    max_attempts: int = 3
    initial_delay: float = 1.0  # seconds
    max_delay: float = 60.0
    exponential_base: float = 2.0
    jitter: bool = True
    retryable_exceptions: tuple = (Exception,)

def calculate_delay(attempt: int, config: RetryConfig) -> float:
    """Calculate retry delay with exponential backoff."""
    delay = min(
        config.initial_delay * (config.exponential_base ** attempt),
        config.max_delay
    )

    if config.jitter:
        import random
        delay *= (0.5 + random.random())  # Add jitter: [0.5x, 1.5x]

    return delay

def retry_async(config: Optional[RetryConfig] = None):
    """
    Decorator for async functions with retry logic.

    Usage:
        @retry_async(RetryConfig(max_attempts=5))
        async def fetch_data():
            ...
    """
    config = config or RetryConfig()

    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_exception = None

            for attempt in range(config.max_attempts):
                try:
                    return await func(*args, **kwargs)
                except config.retryable_exceptions as e:
                    last_exception = e

                    if attempt < config.max_attempts - 1:
                        delay = calculate_delay(attempt, config)
                        logger.warning(
                            "retry_attempt",
                            function=func.__name__,
                            attempt=attempt + 1,
                            max_attempts=config.max_attempts,
                            delay=delay,
                            error=str(e)
                        )
                        await asyncio.sleep(delay)
                    else:
                        logger.error(
                            "retry_exhausted",
                            function=func.__name__,
                            attempts=config.max_attempts,
                            error=str(e)
                        )

            raise last_exception

        return wrapper
    return decorator

def retry_with_circuit_breaker(
    circuit_breaker_name: str,
    retry_config: Optional[RetryConfig] = None,
    circuit_config: Optional[CircuitBreakerConfig] = None
):
    """
    Combine retry logic with circuit breaker.
    """
    retry_config = retry_config or RetryConfig()
    circuit_breaker = get_circuit_breaker(circuit_breaker_name, circuit_config)

    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            @retry_async(retry_config)
            async def wrapped_with_retry():
                return await circuit_breaker.call(func, *args, **kwargs)

            return await wrapped_with_retry()

        return wrapper
    return decorator
```

#### Week 2: Error Handling and Graceful Degradation

**Day 6-7: Standardized Error Handling**

**File**: `shared/utils/python/error_handling.py` (NEW)

```python
from enum import Enum
from typing import Optional, Dict, Any
from aiohttp import web
import structlog

logger = structlog.get_logger()

class ErrorCode(Enum):
    """Standardized error codes across services."""

    # Client errors (4xx)
    INVALID_REQUEST = ("INVALID_REQUEST", 400)
    UNAUTHORIZED = ("UNAUTHORIZED", 401)
    FORBIDDEN = ("FORBIDDEN", 403)
    NOT_FOUND = ("NOT_FOUND", 404)
    CONFLICT = ("CONFLICT", 409)
    RATE_LIMITED = ("RATE_LIMITED", 429)

    # Server errors (5xx)
    INTERNAL_ERROR = ("INTERNAL_ERROR", 500)
    SERVICE_UNAVAILABLE = ("SERVICE_UNAVAILABLE", 503)
    DEPENDENCY_FAILURE = ("DEPENDENCY_FAILURE", 503)
    TIMEOUT = ("TIMEOUT", 504)

    def __init__(self, code: str, status: int):
        self.code = code
        self.status = status

class ServiceError(Exception):
    """Base exception for all service errors."""

    def __init__(
        self,
        error_code: ErrorCode,
        message: str,
        details: Optional[Dict[str, Any]] = None,
        retryable: bool = False
    ):
        self.error_code = error_code
        self.message = message
        self.details = details or {}
        self.retryable = retryable
        super().__init__(message)

    def to_json(self) -> dict:
        """Convert to JSON response."""
        return {
            "error": {
                "code": self.error_code.code,
                "message": self.message,
                "details": self.details,
                "retryable": self.retryable
            }
        }

@web.middleware
async def error_handling_middleware(request, handler):
    """
    Global error handling middleware.
    Catches all exceptions and returns standardized error responses.
    """
    try:
        return await handler(request)

    except ServiceError as e:
        # Known service error
        logger.warning(
            "service_error",
            error_code=e.error_code.code,
            message=e.message,
            details=e.details,
            path=request.path,
            method=request.method
        )
        return web.json_response(
            e.to_json(),
            status=e.error_code.status
        )

    except CircuitBreakerOpenError as e:
        # Circuit breaker is open
        logger.error(
            "circuit_breaker_open",
            message=str(e),
            path=request.path
        )
        return web.json_response(
            {
                "error": {
                    "code": "SERVICE_UNAVAILABLE",
                    "message": "Service temporarily unavailable",
                    "retryable": True
                }
            },
            status=503
        )

    except asyncio.TimeoutError:
        # Timeout
        logger.error(
            "request_timeout",
            path=request.path,
            method=request.method
        )
        return web.json_response(
            {
                "error": {
                    "code": "TIMEOUT",
                    "message": "Request timeout",
                    "retryable": True
                }
            },
            status=504
        )

    except Exception as e:
        # Unexpected error
        logger.exception(
            "unexpected_error",
            error=str(e),
            path=request.path,
            method=request.method
        )
        return web.json_response(
            {
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "Internal server error",
                    "retryable": False
                }
            },
            status=500
        )
```

**Day 8-10: Apply to All Services**

Update each service to use:
1. Circuit breakers for all inter-service HTTP calls
2. Retry logic for transient failures
3. Standardized error handling middleware
4. Graceful degradation (return cached/default values when dependencies fail)

Example service update (`services/meta_planner_service/planner.py`):

```python
from shared.utils.python import (
    retry_with_circuit_breaker,
    ServiceError,
    ErrorCode
)

class MemoryRetriever:
    @retry_with_circuit_breaker(
        "episodic_memory",
        retry_config=RetryConfig(max_attempts=3),
        circuit_config=CircuitBreakerConfig(failure_threshold=5)
    )
    async def retrieve_episodes(self, query: str, top_k: int = 5):
        """Retrieve episodes with circuit breaker protection."""
        try:
            response = await self.client.post(url, json=request_data, timeout=10.0)
            response.raise_for_status()
            return response.json().get("results", [])
        except httpx.HTTPError as e:
            logger.error("failed_to_retrieve_episodes", error=str(e))
            # Return empty list (graceful degradation)
            return []
```

### Deliverables

- ✅ Circuit breakers on all inter-service calls
- ✅ Retry logic with exponential backoff
- ✅ Standardized error handling middleware
- ✅ Graceful degradation patterns
- ✅ Enhanced health checks with dependency status
- ✅ 40+ integration tests for failure scenarios

### Testing Checklist

```bash
# Circuit breaker tests
pytest shared/utils/python/tests/test_circuit_breaker.py -v

# Retry logic tests
pytest shared/utils/python/tests/test_retry.py -v

# Failure injection tests (chaos engineering)
pytest tests/integration/test_failure_scenarios.py -v

# Load test with simulated failures
locust -f tests/load/test_resilience.py --host=http://localhost:8080
```

---

## Phase 11: Performance Optimization

**Duration**: 2 weeks (Weeks 21-22, Dec 30, 2025 - Jan 10, 2026)
**Prerequisites**: Phase 10 complete
**Team**: 1-2 developers

### Objectives

Optimize system performance through batch operations, caching improvements, query optimization, and profiling.

### Detailed Task Breakdown

#### Week 1: Batch Operations and Caching

**Day 1-3: Batch Embedding Optimization**

**File**: `services/embedding_service/embedder.py` (UPDATE)

```python
class Embedder:
    def __init__(self, config: ServiceConfig):
        self.config = config
        self.model = None
        self.tokenizer = None
        # Add batch queue
        self.batch_queue: asyncio.Queue = asyncio.Queue(maxsize=1000)
        self.batch_processor_task = None

    async def start_batch_processor(self):
        """Start background batch processor."""
        self.batch_processor_task = asyncio.create_task(self._process_batches())

    async def _process_batches(self):
        """Process embedding requests in batches."""
        while True:
            batch = []
            futures = []

            try:
                # Collect batch
                timeout = 0.1  # 100ms batching window
                deadline = asyncio.get_event_loop().time() + timeout

                while len(batch) < self.config.embedding.max_batch_size:
                    remaining = deadline - asyncio.get_event_loop().time()
                    if remaining <= 0:
                        break

                    try:
                        text, future = await asyncio.wait_for(
                            self.batch_queue.get(),
                            timeout=remaining
                        )
                        batch.append(text)
                        futures.append(future)
                    except asyncio.TimeoutError:
                        break

                if not batch:
                    continue

                # Process batch
                embeddings = self._encode_batch(batch)

                # Return results
                for future, embedding in zip(futures, embeddings):
                    future.set_result(embedding)

                logger.info(
                    "batch_processed",
                    batch_size=len(batch),
                    avg_latency=time.time() - start
                )

            except Exception as e:
                logger.error("batch_processing_error", error=str(e))
                # Fail all futures
                for future in futures:
                    if not future.done():
                        future.set_exception(e)

    async def encode_async(self, text: str) -> list[float]:
        """
        Encode text with automatic batching.
        Significantly faster for concurrent requests.
        """
        future = asyncio.Future()
        await self.batch_queue.put((text, future))
        return await future
```

**Day 4-5: Redis Pipeline Optimization**

**File**: `services/caching_service/cache.py` (UPDATE)

```python
class MultiLayerCache:
    async def mget_many(self, keys: list[str]) -> dict[str, Optional[bytes]]:
        """
        Batch get multiple keys using Redis pipeline.
        10x faster than individual gets.
        """
        if not keys:
            return {}

        # Try L1 cache first
        results = {}
        missing_keys = []

        for key in keys:
            if key in self.l1_cache:
                results[key] = self.l1_cache[key]
            else:
                missing_keys.append(key)

        if not missing_keys:
            return results

        # Batch get from L2 (Redis) using pipeline
        async with self.redis_pool.get_connection() as conn:
            pipe = conn.pipeline()
            for key in missing_keys:
                pipe.get(self._l2_key(key))

            l2_results = await pipe.execute()

            for key, value in zip(missing_keys, l2_results):
                results[key] = value
                if value is not None:
                    # Populate L1
                    self.l1_cache[key] = value

        return results

    async def mset_many(self, items: dict[str, bytes], ttl: int = 3600):
        """Batch set multiple keys."""
        if not items:
            return

        # Update L1
        for key, value in items.items():
            self.l1_cache[key] = value

        # Batch set to L2 using pipeline
        async with self.redis_pool.get_connection() as conn:
            pipe = conn.pipeline()
            for key, value in items.items():
                pipe.setex(self._l2_key(key), ttl, value)
            await pipe.execute()
```

#### Week 2: Query Optimization and Profiling

**Day 6-7: Milvus Index Optimization**

**File**: `services/vector_store_service/vector_store.py` (UPDATE)

```python
class VectorStore:
    async def create_collection_optimized(
        self,
        collection_name: str,
        dimension: int,
        metric_type: str = "COSINE",
        index_type: str = "HNSW"  # Changed from IVF_FLAT
    ):
        """
        Create collection with optimized index configuration.
        HNSW provides better query performance than IVF_FLAT.
        """
        # Create collection
        collection = await self._create_collection(collection_name, dimension)

        # Create optimized index
        index_params = {
            "metric_type": metric_type,
            "index_type": index_type,
            "params": {
                "M": 16,  # Max connections per layer
                "efConstruction": 200  # Build-time search depth
            }
        }

        await collection.create_index(
            field_name="embedding",
            index_params=index_params
        )

        await collection.load()  # Load to memory

        logger.info(
            "collection_created_with_optimized_index",
            collection=collection_name,
            index_type=index_type
        )

    async def search_optimized(
        self,
        collection_name: str,
        query_vector: list[float],
        top_k: int = 10,
        search_params: Optional[dict] = None
    ):
        """
        Optimized vector search with tuned parameters.
        """
        collection = await self._get_collection(collection_name)

        # Optimized search parameters for HNSW
        if search_params is None:
            search_params = {
                "metric_type": "COSINE",
                "params": {
                    "ef": max(top_k * 2, 64)  # Search-time depth
                }
            }

        results = await collection.search(
            data=[query_vector],
            anns_field="embedding",
            param=search_params,
            limit=top_k
        )

        return results[0]
```

**Day 8-10: Performance Profiling and Benchmarking**

Create comprehensive performance test suite:

**File**: `tests/performance/benchmark_suite.py` (NEW)

```python
import asyncio
import time
from statistics import mean, median, stdev
import httpx

class PerformanceBenchmark:
    """Benchmark suite for O-RAG services."""

    async def benchmark_endpoint(
        self,
        url: str,
        method: str = "GET",
        json_data: Optional[dict] = None,
        num_requests: int = 100,
        concurrency: int = 10
    ) -> dict:
        """Benchmark endpoint with concurrent requests."""

        async def single_request():
            start = time.time()
            async with httpx.AsyncClient() as client:
                if method == "GET":
                    response = await client.get(url)
                else:
                    response = await client.post(url, json=json_data)
                response.raise_for_status()
            return time.time() - start

        # Run concurrent batches
        latencies = []
        batch_size = concurrency
        num_batches = num_requests // batch_size

        for _ in range(num_batches):
            batch = [single_request() for _ in range(batch_size)]
            batch_latencies = await asyncio.gather(*batch)
            latencies.extend(batch_latencies)

        # Calculate statistics
        latencies.sort()
        return {
            "num_requests": len(latencies),
            "concurrency": concurrency,
            "mean_latency": mean(latencies),
            "median_latency": median(latencies),
            "p95_latency": latencies[int(len(latencies) * 0.95)],
            "p99_latency": latencies[int(len(latencies) * 0.99)],
            "min_latency": min(latencies),
            "max_latency": max(latencies),
            "stdev": stdev(latencies) if len(latencies) > 1 else 0,
            "throughput": len(latencies) / sum(latencies)
        }

# Run benchmarks
async def run_all_benchmarks():
    benchmark = PerformanceBenchmark()

    results = {}

    # Benchmark embedding service
    results["embedding_single"] = await benchmark.benchmark_endpoint(
        "http://localhost:8002/api/v1/embed",
        method="POST",
        json_data={"text": "Hello world"},
        num_requests=100
    )

    # Benchmark vector search
    results["vector_search"] = await benchmark.benchmark_endpoint(
        "http://localhost:8001/api/v1/search",
        method="POST",
        json_data={
            "collection": "episodes",
            "vector": [0.1] * 768,
            "top_k": 10
        },
        num_requests=100
    )

    # Print results
    for endpoint, stats in results.items():
        print(f"\n=== {endpoint} ===")
        print(f"P50 latency: {stats['median_latency']*1000:.2f}ms")
        print(f"P95 latency: {stats['p95_latency']*1000:.2f}ms")
        print(f"P99 latency: {stats['p99_latency']*1000:.2f}ms")
        print(f"Throughput: {stats['throughput']:.2f} req/s")

if __name__ == "__main__":
    asyncio.run(run_all_benchmarks())
```

Create performance baseline documentation:

**File**: `documentation/PERFORMANCE_BASELINES.md` (NEW)

Document current performance metrics and targets:
- Embedding generation: < 100ms p95
- Vector search: < 50ms p95
- Episode retrieval: < 200ms p95
- Plan generation: < 2s p95
- End-to-end workflow: < 5s p95

### Deliverables

- ✅ Batch embedding processing (10x throughput improvement)
- ✅ Redis pipeline usage for batch operations
- ✅ HNSW index optimization for Milvus
- ✅ Connection pool tuning
- ✅ Performance benchmark suite
- ✅ Performance baselines documented
- ✅ Memory profiling and leak fixes

### Testing Checklist

```bash
# Run performance benchmarks
python tests/performance/benchmark_suite.py

# Memory profiling
python -m memory_profiler tests/performance/profile_memory.py

# Load testing
locust -f tests/load/locustfile.py --host=http://localhost:8080

# Verify performance targets
pytest tests/performance/test_sla_compliance.py -v
```

---

## Phase 12: Kubernetes Deployment

**Duration**: 2 weeks (Weeks 23-24, Jan 13-24, 2026)
**Prerequisites**: Phases 9-11 complete
**Team**: 1-2 developers

### Objectives

Deploy O-RAG system to Kubernetes with proper configurations, secrets management, and service discovery.

### Detailed Task Breakdown

#### Week 1: Core Kubernetes Manifests

**Day 1-2: Namespace and Base Configurations**

**File**: `infrastructure/kubernetes/base/namespace.yaml` (NEW)

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: omrag-prod
  labels:
    name: omrag-prod
    environment: production
---
apiVersion: v1
kind: Namespace
metadata:
  name: omrag-staging
  labels:
    name: omrag-staging
    environment: staging
---
apiVersion: v1
kind: Namespace
metadata:
  name: omrag-dev
  labels:
    name: omrag-dev
    environment: development
```

**File**: `infrastructure/kubernetes/base/configmap.yaml` (NEW)

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: omrag-config
  namespace: omrag-prod
data:
  # Service URLs (internal cluster DNS)
  VECTOR_STORE_URL: "http://vector-store-service:8001"
  EMBEDDING_URL: "http://embedding-service:8002"
  WORKING_MEMORY_URL: "http://working-memory-service:8003"
  EPISODIC_MEMORY_URL: "http://episodic-memory-service:8004"
  SEMANTIC_MEMORY_URL: "http://semantic-memory-service:8005"
  CACHING_URL: "http://caching-service:8006"
  MEMORY_MANAGER_URL: "http://memory-manager-service:8007"
  CONSOLIDATION_URL: "http://consolidation-service:8008"
  DISTILLATION_URL: "http://distillation-service:8009"
  META_PLANNER_URL: "http://meta-planner-service:8010"
  EXECUTOR_URL: "http://executor-service:8011"
  MONITORING_AGGREGATOR_URL: "http://monitoring-aggregator-service:8012"
  AUTH_URL: "http://auth-service:8013"

  # Redis
  REDIS_HOST: "redis-service"
  REDIS_PORT: "6379"

  # Milvus
  MILVUS_HOST: "milvus-service"
  MILVUS_PORT: "19530"

  # Prometheus
  PROMETHEUS_URL: "http://prometheus-service:9090"

  # Log level
  LOG_LEVEL: "INFO"
  JSON_LOGS: "true"
```

**Day 3-5: Service Deployments**

Create deployment for each service. Example:

**File**: `infrastructure/kubernetes/services/meta-planner-service.yaml` (NEW)

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: meta-planner-service
  namespace: omrag-prod
  labels:
    app: meta-planner-service
    tier: orchestration
spec:
  replicas: 3  # Start with 3 replicas
  selector:
    matchLabels:
      app: meta-planner-service
  template:
    metadata:
      labels:
        app: meta-planner-service
        tier: orchestration
      annotations:
        prometheus.io/scrape: "true"
        prometheus.io/port: "8010"
        prometheus.io/path: "/metrics"
    spec:
      containers:
      - name: meta-planner
        image: omrag/meta-planner-service:latest
        imagePullPolicy: Always
        ports:
        - containerPort: 8010
          name: http
          protocol: TCP
        env:
        - name: SERVICE_NAME
          value: "meta-planner-service"
        - name: SERVICE_PORT
          value: "8010"
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: omrag-secrets
              key: openai-api-key
        envFrom:
        - configMapRef:
            name: omrag-config
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "2000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8010
          initialDelaySeconds: 30
          periodSeconds: 10
          timeoutSeconds: 5
          failureThreshold: 3
        readinessProbe:
          httpGet:
            path: /health
            port: 8010
          initialDelaySeconds: 10
          periodSeconds: 5
          timeoutSeconds: 3
          failureThreshold: 3
---
apiVersion: v1
kind: Service
metadata:
  name: meta-planner-service
  namespace: omrag-prod
  labels:
    app: meta-planner-service
spec:
  type: ClusterIP
  ports:
  - port: 8010
    targetPort: 8010
    protocol: TCP
    name: http
  selector:
    app: meta-planner-service
```

Repeat for all 13 services with appropriate resource limits.

#### Week 2: StatefulSets, Secrets, and Ingress

**Day 6-7: StatefulSets for Stateful Services**

**File**: `infrastructure/kubernetes/stateful/redis.yaml` (NEW)

```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: redis
  namespace: omrag-prod
spec:
  serviceName: redis
  replicas: 1
  selector:
    matchLabels:
      app: redis
  template:
    metadata:
      labels:
        app: redis
    spec:
      containers:
      - name: redis
        image: redis:7-alpine
        ports:
        - containerPort: 6379
          name: redis
        volumeMounts:
        - name: redis-data
          mountPath: /data
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
  volumeClaimTemplates:
  - metadata:
      name: redis-data
    spec:
      accessModes: ["ReadWriteOnce"]
      storageClassName: fast-ssd
      resources:
        requests:
          storage: 50Gi
---
apiVersion: v1
kind: Service
metadata:
  name: redis-service
  namespace: omrag-prod
spec:
  clusterIP: None  # Headless service
  ports:
  - port: 6379
    targetPort: 6379
  selector:
    app: redis
```

**File**: `infrastructure/kubernetes/stateful/milvus.yaml` (NEW)

Similar StatefulSet for Milvus with persistent volumes.

**Day 8: Secrets Management**

**File**: `infrastructure/kubernetes/base/secrets.yaml.example` (NEW)

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: omrag-secrets
  namespace: omrag-prod
type: Opaque
stringData:
  openai-api-key: "sk-your-key-here"
  anthropic-api-key: "sk-ant-your-key-here"
  service-secret: "CHANGE_THIS_SERVICE_SECRET"
  jwt-secret: "CHANGE_THIS_JWT_SECRET"
  google-oauth-client-id: "your-client-id"
  google-oauth-client-secret: "your-client-secret"
  github-oauth-client-id: "your-client-id"
  github-oauth-client-secret: "your-client-secret"
```

**Day 9-10: Ingress Configuration**

**File**: `infrastructure/kubernetes/ingress/nginx-ingress.yaml` (NEW)

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: omrag-ingress
  namespace: omrag-prod
  annotations:
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
    nginx.ingress.kubernetes.io/rate-limit: "100"
    nginx.ingress.kubernetes.io/ssl-redirect: "true"
spec:
  tls:
  - hosts:
    - api.omrag.io
    secretName: omrag-tls
  rules:
  - host: api.omrag.io
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: api-gateway
            port:
              number: 8080
```

### Deliverables

- ✅ Kubernetes manifests for all 13 services
- ✅ StatefulSets for Redis and Milvus
- ✅ ConfigMaps for service configuration
- ✅ Secrets management (external secrets operator)
- ✅ Ingress with TLS termination
- ✅ Service discovery via cluster DNS
- ✅ Persistent volume claims
- ✅ Deployment documentation

### Testing Checklist

```bash
# Deploy to dev namespace
kubectl apply -f infrastructure/kubernetes/base/ -n omrag-dev
kubectl apply -f infrastructure/kubernetes/services/ -n omrag-dev

# Check deployment status
kubectl get pods -n omrag-dev
kubectl get services -n omrag-dev

# Test service connectivity
kubectl run test-pod --rm -it --image=curlimages/curl -n omrag-dev -- sh
# Inside pod:
curl http://meta-planner-service:8010/health

# Deploy to staging
kubectl apply -f infrastructure/kubernetes/ -n omrag-staging

# Deploy to production
kubectl apply -f infrastructure/kubernetes/ -n omrag-prod
```

---

## Phase 13: Horizontal Scaling

**Duration**: 2 weeks (Weeks 25-26, Jan 27 - Feb 7, 2026)
**Prerequisites**: Phase 12 complete
**Team**: 1-2 developers

### Objectives

Implement horizontal pod autoscaling, load balancing, and read replicas for databases.

### Detailed Task Breakdown

#### Week 1: Horizontal Pod Autoscaling

**Day 1-3: HPA Configuration**

**File**: `infrastructure/kubernetes/autoscaling/hpa-meta-planner.yaml` (NEW)

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: meta-planner-hpa
  namespace: omrag-prod
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: meta-planner-service
  minReplicas: 3
  maxReplicas: 20
  metrics:
  # CPU-based scaling
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  # Memory-based scaling
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
  # Custom metric: request rate
  - type: Pods
    pods:
      metric:
        name: http_requests_per_second
      target:
        type: AverageValue
        averageValue: "100"
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300  # 5 min cooldown
      policies:
      - type: Percent
        value: 50  # Scale down max 50% at a time
        periodSeconds: 60
    scaleUp:
      stabilizationWindowSeconds: 60  # 1 min cooldown
      policies:
      - type: Percent
        value: 100  # Double capacity if needed
        periodSeconds: 60
      - type: Pods
        value: 4  # Or add 4 pods
        periodSeconds: 60
      selectPolicy: Max
```

Create HPA for each compute service (skip stateful services).

**Day 4-5: Load Balancing Strategy**

**File**: `infrastructure/kubernetes/services/api-gateway-lb.yaml` (UPDATE)

```yaml
apiVersion: v1
kind: Service
metadata:
  name: api-gateway
  namespace: omrag-prod
  annotations:
    service.beta.kubernetes.io/aws-load-balancer-type: "nlb"
    service.beta.kubernetes.io/aws-load-balancer-cross-zone-load-balancing-enabled: "true"
    service.beta.kubernetes.io/aws-load-balancer-backend-protocol: "tcp"
spec:
  type: LoadBalancer
  sessionAffinity: ClientIP  # Sticky sessions
  sessionAffinityConfig:
    clientIP:
      timeoutSeconds: 10800  # 3 hours
  ports:
  - port: 80
    targetPort: 8080
    protocol: TCP
    name: http
  - port: 443
    targetPort: 8080
    protocol: TCP
    name: https
  selector:
    app: api-gateway
```

#### Week 2: Database Scaling and Monitoring

**Day 6-7: Redis Cluster Configuration**

**File**: `infrastructure/kubernetes/stateful/redis-cluster.yaml` (NEW)

```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: redis-cluster
  namespace: omrag-prod
spec:
  serviceName: redis-cluster
  replicas: 6  # 3 masters + 3 replicas
  selector:
    matchLabels:
      app: redis-cluster
  template:
    metadata:
      labels:
        app: redis-cluster
    spec:
      containers:
      - name: redis
        image: redis:7-alpine
        command: ["redis-server"]
        args:
        - "--cluster-enabled"
        - "yes"
        - "--cluster-config-file"
        - "/data/nodes.conf"
        - "--cluster-node-timeout"
        - "5000"
        - "--appendonly"
        - "yes"
        ports:
        - containerPort: 6379
          name: client
        - containerPort: 16379
          name: gossip
        volumeMounts:
        - name: data
          mountPath: /data
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
  volumeClaimTemplates:
  - metadata:
      name: data
    spec:
      accessModes: ["ReadWriteOnce"]
      storageClassName: fast-ssd
      resources:
        requests:
          storage: 50Gi
```

**Day 8: Milvus Read Replicas**

Configure Milvus with query nodes for read scaling:

```yaml
# Increase query node replicas
queryNode:
  replicas: 4  # Scale read capacity
  resources:
    requests:
      memory: "8Gi"
      cpu: "4000m"
```

**Day 9-10: Scaling Tests and Documentation**

1. Perform load testing with increasing traffic
2. Verify HPA triggers correctly
3. Test Redis cluster failover
4. Document scaling behavior and limits
5. Create runbook for scaling operations

### Deliverables

- ✅ HPA configured for all compute services
- ✅ Load balancer with session affinity
- ✅ Redis cluster (3 masters + 3 replicas)
- ✅ Milvus read replicas
- ✅ Scaling documentation and runbooks
- ✅ Load test scenarios
- ✅ Grafana dashboards for autoscaling metrics

### Testing Checklist

```bash
# Deploy HPA configurations
kubectl apply -f infrastructure/kubernetes/autoscaling/ -n omrag-prod

# Monitor HPA status
kubectl get hpa -n omrag-prod --watch

# Generate load to trigger scaling
kubectl run load-generator --rm -it --image=busybox -n omrag-prod -- sh
# Inside pod:
while true; do wget -q -O- http://api-gateway/health; done

# Monitor pod scaling
kubectl get pods -n omrag-prod -l app=meta-planner-service --watch

# Check cluster autoscaler logs
kubectl logs -f -n kube-system -l app=cluster-autoscaler

# Verify Redis cluster
kubectl exec -it redis-cluster-0 -n omrag-prod -- redis-cli cluster nodes
```

---

## Dependencies & Critical Path

### Phase Dependencies

```
Phase 9 (Advanced Auth)
  ↓
Phase 10 (Production Hardening)  ← Must complete before K8s
  ↓
Phase 11 (Performance Optimization) ← Must complete before K8s
  ↓
Phase 12 (Kubernetes Deployment)
  ↓
Phase 13 (Horizontal Scaling)
```

**Critical Path**:
- Phases must be completed sequentially
- Phase 10 (hardening) is prerequisite for production deployment
- Phase 11 (performance) ensures system meets SLAs before scaling
- Phases 12-13 can have some parallel work (manifests vs HPA config)

---

## Testing Strategy

### Phase 9 Testing
- **Unit Tests**: OAuth provider logic, API key hashing, TOTP generation
- **Integration Tests**: OAuth flow end-to-end, API key authentication, MFA enrollment
- **Security Tests**: Token validation, state parameter CSRF protection, key revocation

### Phase 10 Testing
- **Failure Injection**: Circuit breaker triggering, retry exhaustion
- **Chaos Engineering**: Random service failures, network delays
- **Load Tests**: Performance under degraded conditions

### Phase 11 Testing
- **Benchmark Suite**: Latency percentiles for all endpoints
- **Load Tests**: Sustained high traffic, spike testing
- **Memory Profiling**: Leak detection, allocation patterns
- **Regression Tests**: Ensure optimizations don't break functionality

### Phase 12 Testing
- **Deployment Tests**: Rolling updates, zero-downtime deploys
- **Smoke Tests**: All services healthy after K8s deployment
- **Integration Tests**: Inter-service communication via cluster DNS
- **Persistent Volume Tests**: Data survives pod restarts

### Phase 13 Testing
- **Scaling Tests**: Load increases → HPA triggers → capacity increases
- **Failover Tests**: Redis node failure → cluster recovery
- **Load Balancer Tests**: Session affinity, even distribution

---

## Success Criteria

### Phase 9 Completion Criteria
- ✅ OAuth2 working with Google and GitHub
- ✅ API keys can be created, listed, revoked
- ✅ MFA enrollment and verification working
- ✅ Rate limiting enforced per user/API key
- ✅ 90%+ integration test pass rate
- ✅ Documentation complete

### Phase 10 Completion Criteria
- ✅ All inter-service calls have circuit breakers
- ✅ Retry logic with exponential backoff implemented
- ✅ Standardized error responses
- ✅ Services degrade gracefully when dependencies fail
- ✅ 95%+ integration test pass rate
- ✅ Chaos tests pass (90% scenarios handled)

### Phase 11 Completion Criteria
- ✅ P95 latency < 500ms for all endpoints
- ✅ Embedding throughput > 1000 req/s (batch mode)
- ✅ Vector search P95 < 50ms
- ✅ Zero memory leaks
- ✅ Performance baselines documented
- ✅ Regression test suite

### Phase 12 Completion Criteria
- ✅ All services deployed to K8s
- ✅ StatefulSets for Redis and Milvus
- ✅ ConfigMaps and Secrets configured
- ✅ Ingress with TLS working
- ✅ Rolling updates without downtime
- ✅ Data persists across pod restarts

### Phase 13 Completion Criteria
- ✅ HPA scales up/down based on load
- ✅ Redis cluster handles node failures
- ✅ Milvus read replicas distribute load
- ✅ Load balancer distributes traffic evenly
- ✅ System handles 10x traffic spike
- ✅ Scaling runbooks documented

---

## Risk Mitigation

### Technical Risks

**Risk: OAuth Integration Complexity**
- **Mitigation**: Start with well-documented providers (Google), use libraries (authlib)
- **Contingency**: Prioritize basic JWT auth, OAuth as optional enhancement

**Risk: Circuit Breaker Tuning**
- **Mitigation**: Conservative thresholds initially, tune based on production metrics
- **Contingency**: Manual fallback mechanisms

**Risk: Performance Regression**
- **Mitigation**: Comprehensive benchmark suite, automated regression tests
- **Contingency**: Rollback optimizations if issues arise

**Risk: K8s Complexity**
- **Mitigation**: Incremental deployment (dev → staging → prod), extensive testing
- **Contingency**: Maintain Docker Compose for fallback

**Risk: Scaling Issues**
- **Mitigation**: Load testing before production, gradual traffic ramp-up
- **Contingency**: Manual scaling, HPA disable if needed

### Schedule Risks

**Risk: Phase Overruns**
- **Mitigation**: Weekly progress reviews, adjust scope if needed
- **Contingency**: De-scope non-critical features (e.g., skip GitHub OAuth)

**Risk: Resource Constraints**
- **Mitigation**: Clear task breakdown, parallel work where possible
- **Contingency**: Extend timeline, prioritize critical path items

---

## Documentation Requirements

### Per-Phase Documentation

**Phase 9**:
- OAuth setup guide (with provider registration steps)
- API key usage guide for developers
- MFA user guide
- Rate limit documentation

**Phase 10**:
- Circuit breaker configuration guide
- Retry policy best practices
- Error handling guide for service developers
- Graceful degradation patterns

**Phase 11**:
- Performance tuning guide
- Benchmark results
- Optimization techniques applied
- Resource sizing recommendations

**Phase 12**:
- Kubernetes deployment guide
- Secrets management guide
- Troubleshooting guide
- Scaling guide

**Phase 13**:
- HPA configuration guide
- Load balancing strategy
- Database scaling procedures
- Runbooks for scaling operations

### Updated Documentation Files

After each phase, update:
- `PROJECT_STATE.md` - Current phase completion
- `DEVELOPMENT_ROADMAP.md` - Progress tracking
- `COMPREHENSIVE_REFERENCE.md` - API changes
- Service READMEs - New features
- `ARCHITECTURE.md` - Architectural changes

---

## Summary

This comprehensive plan provides a **10-week roadmap** to transform O-RAG from a development system to a **production-ready, scalable platform**. Each phase builds on the previous, with clear deliverables, testing strategies, and success criteria.

**Key Milestones**:
- **Week 18**: Advanced authentication complete
- **Week 20**: Production hardening complete
- **Week 22**: Performance optimized
- **Week 24**: Kubernetes deployed
- **Week 26**: Horizontal scaling operational

**Expected Outcomes**:
- OAuth2, API keys, MFA for enterprise security
- Resilient system with circuit breakers and retry logic
- Optimized performance (P95 < 500ms)
- Kubernetes deployment with zero-downtime updates
- Horizontal scaling to handle 10x traffic

The system will be ready for **beta users** by end of Phase 13, with **full production launch** in Phase 22.

---

**Document Metadata**:
- **Version**: 1.0.0
- **Created**: November 25, 2025
- **Author**: O-RAG Development Team
- **Status**: Active Planning Document
- **Next Review**: December 2, 2025 (Phase 9 kickoff)
