# Auth Service

**JWT-based authentication and authorization for the O-RAG system.**

## Overview

The Auth Service provides comprehensive user authentication, JWT token management, and service-to-service authorization for all O-RAG services. It uses Redis for user storage and token blacklisting, bcrypt for secure password hashing, and JWT for stateless authentication.

## Features

- **User Registration & Login**: Secure user account creation and authentication
- **JWT Token Management**: Access and refresh token generation with automatic expiration
- **Password Security**: Bcrypt hashing with configurable strength requirements
- **Token Blacklisting**: Logout support with Redis-backed token blacklist
- **Role-Based Access Control**: User roles (user, admin) for authorization
- **Service-to-Service Auth**: Special tokens for inter-service communication
- **Token Validation API**: Other services can validate tokens
- **OAuth2 Login**: Google/GitHub provider support (configurable)
- **API Keys**: Create/list/validate/revoke per-user API keys with scoped access
- **Multi-Factor Authentication**: TOTP enrollment/verification with backup codes
- **Rate Limiting**: Sliding-window limiter for users/API keys/services with headers
- **Comprehensive Monitoring**: Structured logging, Prometheus metrics, actionable events

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│              Auth Service (Port 8013)                    │
│                                                          │
│  ┌────────────────┐          ┌────────────────┐        │
│  │   HTTP API     │          │  JWT Manager   │        │
│  │                │◄────────►│                │        │
│  │  - Register    │          │  - Create      │        │
│  │  - Login       │          │  - Verify      │        │
│  │  - Logout      │          │  - Blacklist   │        │
│  │  - Refresh     │          └────────────────┘        │
│  └────────────────┘                                     │
│         │                                                │
│         ▼                                                │
│  ┌────────────────┐          ┌────────────────┐        │
│  │  User Store    │◄────────►│ Password Mgr   │        │
│  │                │          │                │        │
│  │  - CRUD users  │          │  - Hash/verify │        │
│  │  - Roles       │          │  - Strength    │        │
│  │  - Redis       │          │  - Bcrypt      │        │
│  └────────────────┘          └────────────────┘        │
└─────────────┬────────────────────────────────────────

──┘
              │
              ▼
        ┌──────────┐
        │  Redis   │
        │          │
        │  Users   │
        │  Tokens  │
        └──────────┘
```

## Installation

```bash
cd services/auth_service
pip install -r requirements.txt
```

## Configuration

Environment variables:

```bash
# Service
AUTH_HOST=0.0.0.0
AUTH_PORT=8013

# JWT
AUTH_JWT__SECRET_KEY=CHANGE_THIS_IN_PRODUCTION_USE_STRONG_SECRET
AUTH_JWT__ALGORITHM=HS256
AUTH_JWT__ACCESS_TOKEN_EXPIRE_MINUTES=30
AUTH_JWT__REFRESH_TOKEN_EXPIRE_DAYS=7

# Redis
AUTH_REDIS__HOST=localhost
AUTH_REDIS__PORT=6379
AUTH_REDIS__DB=1
AUTH_REDIS__PASSWORD=

# Password requirements
AUTH_PASSWORD__MIN_LENGTH=8
AUTH_PASSWORD__REQUIRE_UPPERCASE=true
AUTH_PASSWORD__REQUIRE_LOWERCASE=true
AUTH_PASSWORD__REQUIRE_DIGIT=true
AUTH_PASSWORD__REQUIRE_SPECIAL=true
AUTH_PASSWORD__BCRYPT_ROUNDS=12

# Features
AUTH_ENABLE_REGISTRATION=true
AUTH_ENABLE_REFRESH_TOKENS=true
AUTH_ENABLE_PASSWORD_RESET=false

# Rate limiting
AUTH_RATE_LIMIT__ENABLED=true
AUTH_RATE_LIMIT__LOGIN_ATTEMPTS_PER_MINUTE=5
AUTH_RATE_LIMIT__REGISTRATION_PER_HOUR=3

# OAuth (see documentation/OAUTH_SETUP_GUIDE.md)
AUTH_OAUTH__GOOGLE_ENABLED=false
AUTH_OAUTH__GOOGLE_CLIENT_ID=
AUTH_OAUTH__GOOGLE_CLIENT_SECRET=
AUTH_OAUTH__GOOGLE_REDIRECT_URI=http://localhost:8013/api/v1/auth/oauth/callback/google
AUTH_OAUTH__GOOGLE_SCOPE="openid email profile"

AUTH_OAUTH__GITHUB_ENABLED=false
AUTH_OAUTH__GITHUB_CLIENT_ID=
AUTH_OAUTH__GITHUB_CLIENT_SECRET=
AUTH_OAUTH__GITHUB_REDIRECT_URI=http://localhost:8013/api/v1/auth/oauth/callback/github
AUTH_OAUTH__GITHUB_SCOPE="user:email"
```

**IMPORTANT**: Change `AUTH_JWT__SECRET_KEY` in production to a strong random string!

## Running

```bash
# Start Redis first
docker run -d -p 6379:6379 redis:7-alpine

# Start the service
python main.py
```

## API Endpoints

### Health & Metrics

```http
GET /health
GET /metrics
```

### Authentication

#### Register User

```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePass123!",
  "full_name": "John Doe"
}
```

**Response** (201):
```json
{
  "user": {
    "user_id": "550e8400-e29b-41d4-a716-446655440000",
    "username": "john_doe",
    "email": "john@example.com",
    "full_name": "John Doe",
    "roles": ["user"],
    "is_active": true,
    "created_at": "2025-11-16T12:00:00Z",
    "last_login": null
  },
  "tokens": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "expires_in": 1800
  }
}
```

#### Login

```http
POST /api/v1/auth/login
Content-Type: application/json

{
  "username": "john_doe",
  "password": "SecurePass123!"
}
```

**Response** (200):
```json
{
  "user": {...},
  "tokens": {...}
}
```

#### Logout

```http
POST /api/v1/auth/logout
Authorization: Bearer <access_token>
```

**Response** (200):
```json
{
  "message": "Logged out successfully"
}
```

#### Refresh Token

```http
POST /api/v1/auth/refresh
Content-Type: application/json

{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response** (200):
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

#### Validate Token (for other services)

```http
POST /api/v1/auth/validate
Authorization: Bearer <token_to_validate>
```

**Response** (200):
```json
{
  "valid": true,
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "john_doe",
  "roles": ["user"],
  "token_type": "access"
}
```

### User Management

#### Get Current User

```http
GET /api/v1/users/me
Authorization: Bearer <access_token>
```

**Response** (200):
```json
{
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "john_doe",
  "email": "john@example.com",
  "full_name": "John Doe",
  "roles": ["user"],
  "is_active": true,
  "created_at": "2025-11-16T12:00:00Z",
  "last_login": "2025-11-16T13:00:00Z"
}
```

#### Change Password

```http
POST /api/v1/users/me/password
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "current_password": "SecurePass123!",
  "new_password": "NewSecurePass456!"
}
```

**Response** (200):
```json
{
  "message": "Password changed successfully"
}
```

### Admin Endpoints

#### List Users (Admin only)

```http
GET /api/v1/users?limit=100&offset=0
Authorization: Bearer <admin_access_token>
```

**Response** (200):
```json
{
  "users": [{...}, {...}],
  "total": 42,
  "limit": 100,
  "offset": 0
}
```

#### Get User (Admin only)

```http
GET /api/v1/users/{user_id}
Authorization: Bearer <admin_access_token>
```

#### Assign Roles (Admin only)

```http
POST /api/v1/admin/users/{user_id}/roles
Authorization: Bearer <admin_access_token>
Content-Type: application/json

{
  "roles": ["user", "admin"]
}
```

#### Delete User (Admin only)

```http
DELETE /api/v1/admin/users/{user_id}
Authorization: Bearer <admin_access_token>
```

### Service-to-Service Authentication

#### Get Service Token

```http
POST /api/v1/service/auth
Content-Type: application/json

{
  "service_name": "episodic-memory",
  "service_secret": "CHANGE_THIS_SERVICE_SECRET"
}
```

**Response** (200):
```json
{
  "service_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "service",
  "expires_in": 86400
}
```

## Password Requirements

By default, passwords must:
- Be at least 8 characters long
- Contain at least one uppercase letter
- Contain at least one lowercase letter
- Contain at least one digit
- Contain at least one special character (`!@#$%^&*(),.?":{}|<>`)

These can be configured via environment variables.

## JWT Token Structure

### Access Token Payload

```json
{
  "sub": "550e8400-e29b-41d4-a716-446655440000",
  "username": "john_doe",
  "roles": ["user"],
  "exp": 1700140800,
  "iat": 1700139000,
  "jti": "a3d5e2f1-...",
  "token_type": "access"
}
```

### Refresh Token Payload

```json
{
  "sub": "550e8400-e29b-41d4-a716-446655440000",
  "username": "john_doe",
  "roles": ["user"],
  "exp": 1700745000,
  "iat": 1700139000,
  "jti": "b4e6f3g2-...",
  "token_type": "refresh"
}
```

### Service Token Payload

```json
{
  "sub": "episodic-memory",
  "service": "episodic-memory",
  "exp": 1700225400,
  "iat": 1700139000,
  "jti": "c5f7g4h3-...",
  "token_type": "service"
}
```

## Usage Examples

### Python Client

```python
import httpx
import asyncio

class AuthClient:
    def __init__(self, base_url="http://localhost:8013"):
        self.base_url = base_url
        self.access_token = None
        self.refresh_token = None

    async def register(self, username, email, password, full_name=None):
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/v1/auth/register",
                json={
                    "username": username,
                    "email": email,
                    "password": password,
                    "full_name": full_name
                }
            )
            if response.status_code == 201:
                data = response.json()
                self.access_token = data["tokens"]["access_token"]
                self.refresh_token = data["tokens"]["refresh_token"]
                return data["user"]
            else:
                raise Exception(response.json()["error"])

    async def login(self, username, password):
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/v1/auth/login",
                json={"username": username, "password": password}
            )
            if response.status_code == 200:
                data = response.json()
                self.access_token = data["tokens"]["access_token"]
                self.refresh_token = data["tokens"]["refresh_token"]
                return data["user"]
            else:
                raise Exception(response.json()["error"])

    async def get_current_user(self):
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.base_url}/api/v1/users/me",
                headers={"Authorization": f"Bearer {self.access_token}"}
            )
            return response.json()

    async def refresh_access_token(self):
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/v1/auth/refresh",
                json={"refresh_token": self.refresh_token}
            )
            if response.status_code == 200:
                data = response.json()
                self.access_token = data["access_token"]
                self.refresh_token = data["refresh_token"]

# Usage
async def main():
    auth = AuthClient()

    # Register
    user = await auth.register(
        username="test_user",
        email="test@example.com",
        password="SecurePass123!",
        full_name="Test User"
    )
    print(f"Registered: {user['username']}")

    # Get current user
    current = await auth.get_current_user()
    print(f"Current user: {current['username']}")

asyncio.run(main())
```

### Using Tokens in Other Services

```python
import httpx

async def call_protected_endpoint(access_token):
    async with httpx.AsyncClient() as client:
        # Call any O-RAG service with the token
        response = await client.get(
            "http://episodic-memory:8004/api/v1/episodes/my-episode",
            headers={"Authorization": f"Bearer {access_token}"}
        )
        return response.json()
```

### Service-to-Service Authentication

```python
async def authenticate_service():
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://auth-service:8013/api/v1/service/auth",
            json={
                "service_name": "episodic-memory",
                "service_secret": os.getenv("SERVICE_SECRET")
            }
        )
        data = response.json()
        return data["service_token"]

# Use service token
service_token = await authenticate_service()
```

## Monitoring

The Auth Service includes comprehensive monitoring integration.

### Metrics Endpoint

```http
GET /metrics
```

Exposes Prometheus-formatted metrics including:

**Standard HTTP Metrics**:
- `http_requests_total{service="auth-service",method,endpoint,status}` - Total requests
- `http_request_duration_seconds{service="auth-service",method,endpoint}` - Request latency histogram
- `http_requests_in_progress{service="auth-service",method,endpoint}` - In-progress requests

**Service Health**:
- `service_up{service="auth-service"}` - Health status (1=healthy, 0=unhealthy)
- `service_info{service="auth-service",version="1.0.0",tier="security"}` - Service metadata

### Structured Logging

All logs are emitted in JSON format using `structlog`:

```json
{
  "timestamp": "2025-11-16T12:00:00.123456Z",
  "level": "INFO",
  "service": "auth-service",
  "event": "user_login",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "username": "john_doe"
}
```

### Actionable Events

Critical security events are logged with `actionable=true`:

```json
{
  "timestamp": "2025-11-16T12:00:00.123456Z",
  "level": "WARNING",
  "service": "auth-service",
  "event": "login_failed",
  "category": "security",
  "actionable": true,
  "severity": "medium",
  "user_id": "550e8400-e29b-41d4-a716-446655440000",
  "reason": "invalid_password"
}
```

Retrieve via Monitoring Aggregator:
```bash
curl "http://localhost:8012/api/v1/events/actionable?window_minutes=60"
```

### Viewing Metrics

**Prometheus**: `http://localhost:9090`
```promql
# Login attempts
rate(http_requests_total{service="auth-service",endpoint="/api/v1/auth/login"}[5m])

# Failed logins
rate(http_requests_total{service="auth-service",endpoint="/api/v1/auth/login",status="401"}[5m])

# Registration rate
rate(http_requests_total{service="auth-service",endpoint="/api/v1/auth/register"}[5m])
```

**Grafana**: `http://localhost:3000` (admin/admin)
- Pre-configured dashboard for Auth Service
- Security tier overview dashboard
- System-wide overview

**Monitoring Aggregator**: `http://localhost:8012`
```bash
# Get auth service metrics
curl http://localhost:8012/api/v1/services/auth-service

# Get security tier overview
curl http://localhost:8012/api/v1/tiers/security
```

### Log Queries

**Loki/Grafana**: Query logs with LogQL
```logql
# All auth service logs
{service="auth-service"}

# Failed login attempts
{service="auth-service"} | json | event="login_failed"

# User registrations
{service="auth-service"} | json | event="user_registered"

# Admin actions
{service="auth-service"} | json | event=~"user_deleted|roles_assigned"
```

See `documentation/MONITORING_GUIDE.md` for comprehensive monitoring documentation.

## Security Considerations

1. **JWT Secret**: Always use a strong, random secret key in production
2. **HTTPS**: Always use HTTPS in production to protect tokens in transit
3. **Token Expiration**: Short-lived access tokens (30 min) with longer refresh tokens (7 days)
4. **Password Hashing**: Bcrypt with 12 rounds (configurable)
5. **Token Blacklist**: Logout invalidates tokens via Redis blacklist
6. **Rate Limiting**: Protect against brute force attacks (configurable)
7. **Service Secrets**: Store service secrets securely (environment variables, secrets manager)

## Phase 9 Features

- **OAuth2 Login**: `GET /api/v1/auth/oauth/{provider}` and `/api/v1/auth/oauth/callback/{provider}` (google|github). Configure credentials via `AUTH_OAUTH__*` env vars; see `documentation/OAUTH_SETUP_GUIDE.md`. Tested end-to-end in Phase 9.
- **API Keys**:
  - `POST /api/v1/api-keys` (auth required) to create (plain key shown once)
  - `GET /api/v1/api-keys` / `GET /api/v1/api-keys/{key_id}` / `DELETE /api/v1/api-keys/{key_id}`
  - `POST /api/v1/auth/validate-api-key` to validate and return user/scopes
- **Multi-Factor Authentication (TOTP)**:
  - `POST /api/v1/mfa/enroll` → secret + QR (base64 PNG) + backup codes
  - `POST /api/v1/mfa/verify-enrollment` to enable MFA
  - `POST /api/v1/mfa/verify` to verify TOTP/backup during login
  - `GET /api/v1/mfa/status`, `DELETE /api/v1/mfa` for status/disable
- **Rate Limiting**:
  - Sliding-window Redis + Lua with tiers: free (60/min), premium (300/min), admin (1000/min), service (5000/min)
  - Middleware emits `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `X-RateLimit-Reset`; 429 includes `Retry-After`
  - `POST /api/v1/internal/rate-limit` for internal checks (user_id/api_key_id/service_name)

## Integration with Other Services

### Protecting Service Endpoints

Other services can validate tokens by calling the Auth Service:

```python
async def require_auth(request):
    """Middleware to require authentication."""
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        raise web.HTTPUnauthorized()

    # Validate token with Auth Service
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://auth-service:8013/api/v1/auth/validate",
            headers={"Authorization": auth_header}
        )
        data = response.json()

        if not data.get("valid"):
            raise web.HTTPUnauthorized()

        # Attach user info to request
        request["user_id"] = data["user_id"]
        request["username"] = data["username"]
        request["roles"] = data["roles"]
```

### Role-Based Authorization

```python
def require_role(role):
    """Decorator to require specific role."""
    def decorator(handler):
        async def wrapped(self, request):
            if role not in request.get("roles", []):
                raise web.HTTPForbidden()
            return await handler(self, request)
        return wrapped
    return decorator

# Usage
@require_role("admin")
async def admin_endpoint(self, request):
    """Admin-only endpoint."""
    pass
```

## Deployment

### Docker Compose

```yaml
auth-service:
  build:
    context: .
    dockerfile: services/auth_service/Dockerfile
  container_name: orag-auth
  depends_on:
    redis:
      condition: service_healthy
  environment:
    - AUTH_HOST=0.0.0.0
    - AUTH_PORT=8013
    - AUTH_REDIS__HOST=redis
    - AUTH_REDIS__PORT=6379
    - AUTH_JWT__SECRET_KEY=${JWT_SECRET_KEY}
  ports:
    - "8013:8013"
  networks:
    - orag-network
  restart: unless-stopped
```

### Standalone

```bash
# Set environment variables
export AUTH_REDIS__HOST=localhost
export AUTH_JWT__SECRET_KEY=your-secret-key

# Install dependencies
pip install -r requirements.txt

# Run service
python main.py
```

## Troubleshooting

### Service won't start

```bash
# Check Redis connectivity
redis-cli ping

# Check logs
docker logs orag-auth --tail 50

# Verify configuration
curl http://localhost:8013/health
```

### Token validation failing

```bash
# Verify token hasn't expired
# Decode JWT at https://jwt.io

# Check Redis blacklist
redis-cli keys "blacklist:*"

# Verify JWT secret matches across services
```

### Password validation failing

Check password meets requirements:
- Minimum length (default: 8)
- Contains uppercase, lowercase, digit, special character

Adjust requirements via environment variables.

## Future Enhancements

- [ ] Email verification for registration
- [ ] Password reset via email
- [ ] Session management
- [ ] Account lockout after failed attempts
- [ ] Password history
- [ ] Audit log
- [ ] Session management
- [ ] Account lockout after failed attempts
- [ ] Password history
- [ ] Audit log

## License

Part of the Omega-RAG (O-RAG) project.
