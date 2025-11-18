"""
Integration tests for Auth Service.

Tests user registration, login, token management, and authorization.
"""

import pytest
import httpx
import asyncio
import redis
from datetime import datetime, timedelta
import jwt


@pytest.fixture
def redis_client():
    """Create Redis client for test cleanup."""
    client = redis.Redis(host='localhost', port=6379, db=1, decode_responses=True)
    yield client
    # Cleanup after tests
    client.flushdb()


@pytest.fixture
def auth_service_url():
    """Auth Service URL."""
    return "http://localhost:8013"


class TestHealthAndMetrics:
    """Test health and metrics endpoints."""

    @pytest.mark.asyncio
    async def test_health_endpoint(self, auth_service_url):
        """Test health check endpoint."""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{auth_service_url}/health")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"
            assert data["service"] == "auth-service"
            assert data["redis"] == "connected"

    @pytest.mark.asyncio
    async def test_metrics_endpoint(self, auth_service_url):
        """Test Prometheus metrics endpoint."""
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{auth_service_url}/metrics")
            assert response.status_code == 200
            assert b"http_requests_total" in response.content
            assert b"service_up" in response.content
            assert b'service="auth-service"' in response.content


class TestUserRegistration:
    """Test user registration functionality."""

    @pytest.mark.asyncio
    async def test_successful_registration(self, auth_service_url, redis_client):
        """Test successful user registration."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "test_user_1",
                    "email": "test1@example.com",
                    "password": "SecurePass123!",
                    "full_name": "Test User One"
                }
            )
            assert response.status_code == 201
            data = response.json()

            # Verify user data
            assert "user" in data
            assert data["user"]["username"] == "test_user_1"
            assert data["user"]["email"] == "test1@example.com"
            assert data["user"]["full_name"] == "Test User One"
            assert data["user"]["roles"] == ["user"]
            assert data["user"]["is_active"] is True

            # Verify tokens
            assert "tokens" in data
            assert "access_token" in data["tokens"]
            assert "refresh_token" in data["tokens"]
            assert data["tokens"]["token_type"] == "bearer"
            assert data["tokens"]["expires_in"] == 1800

    @pytest.mark.asyncio
    async def test_duplicate_username(self, auth_service_url, redis_client):
        """Test registration with duplicate username."""
        async with httpx.AsyncClient() as client:
            # First registration
            await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "duplicate_user",
                    "email": "dup1@example.com",
                    "password": "SecurePass123!"
                }
            )

            # Second registration with same username
            response = await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "duplicate_user",
                    "email": "dup2@example.com",
                    "password": "SecurePass123!"
                }
            )
            assert response.status_code == 400
            assert "already exists" in response.json()["error"]

    @pytest.mark.asyncio
    async def test_duplicate_email(self, auth_service_url, redis_client):
        """Test registration with duplicate email."""
        async with httpx.AsyncClient() as client:
            # First registration
            await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "user1",
                    "email": "duplicate@example.com",
                    "password": "SecurePass123!"
                }
            )

            # Second registration with same email
            response = await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "user2",
                    "email": "duplicate@example.com",
                    "password": "SecurePass123!"
                }
            )
            assert response.status_code == 400
            assert "already exists" in response.json()["error"]

    @pytest.mark.asyncio
    async def test_weak_password(self, auth_service_url):
        """Test registration with weak password."""
        async with httpx.AsyncClient() as client:
            # No uppercase
            response = await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "weak_pass_user",
                    "email": "weak@example.com",
                    "password": "weakpass123!"
                }
            )
            assert response.status_code == 400
            assert "uppercase" in response.json()["error"].lower()

    @pytest.mark.asyncio
    async def test_invalid_email(self, auth_service_url):
        """Test registration with invalid email."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "invalid_email_user",
                    "email": "not-an-email",
                    "password": "SecurePass123!"
                }
            )
            assert response.status_code == 422  # Validation error


class TestUserLogin:
    """Test user login functionality."""

    @pytest.mark.asyncio
    async def test_successful_login(self, auth_service_url, redis_client):
        """Test successful user login."""
        async with httpx.AsyncClient() as client:
            # Register user
            await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "login_user",
                    "email": "login@example.com",
                    "password": "SecurePass123!"
                }
            )

            # Login
            response = await client.post(
                f"{auth_service_url}/api/v1/auth/login",
                json={
                    "username": "login_user",
                    "password": "SecurePass123!"
                }
            )
            assert response.status_code == 200
            data = response.json()

            assert "user" in data
            assert data["user"]["username"] == "login_user"
            assert "tokens" in data
            assert "access_token" in data["tokens"]
            assert "refresh_token" in data["tokens"]

    @pytest.mark.asyncio
    async def test_invalid_credentials(self, auth_service_url, redis_client):
        """Test login with invalid credentials."""
        async with httpx.AsyncClient() as client:
            # Register user
            await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "cred_user",
                    "email": "cred@example.com",
                    "password": "SecurePass123!"
                }
            )

            # Login with wrong password
            response = await client.post(
                f"{auth_service_url}/api/v1/auth/login",
                json={
                    "username": "cred_user",
                    "password": "WrongPassword123!"
                }
            )
            assert response.status_code == 401
            assert "Invalid credentials" in response.json()["error"]

    @pytest.mark.asyncio
    async def test_nonexistent_user(self, auth_service_url):
        """Test login with nonexistent user."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{auth_service_url}/api/v1/auth/login",
                json={
                    "username": "nonexistent",
                    "password": "SecurePass123!"
                }
            )
            assert response.status_code == 401
            assert "Invalid credentials" in response.json()["error"]


class TestTokenManagement:
    """Test JWT token management."""

    @pytest.mark.asyncio
    async def test_token_refresh(self, auth_service_url, redis_client):
        """Test refreshing access token."""
        async with httpx.AsyncClient() as client:
            # Register and get tokens
            reg_response = await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "refresh_user",
                    "email": "refresh@example.com",
                    "password": "SecurePass123!"
                }
            )
            refresh_token = reg_response.json()["tokens"]["refresh_token"]

            # Refresh token
            response = await client.post(
                f"{auth_service_url}/api/v1/auth/refresh",
                json={"refresh_token": refresh_token}
            )
            assert response.status_code == 200
            data = response.json()
            assert "access_token" in data
            assert "refresh_token" in data
            assert data["token_type"] == "bearer"

    @pytest.mark.asyncio
    async def test_invalid_refresh_token(self, auth_service_url):
        """Test refresh with invalid token."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{auth_service_url}/api/v1/auth/refresh",
                json={"refresh_token": "invalid.token.here"}
            )
            assert response.status_code == 401
            assert "Invalid or expired" in response.json()["error"]

    @pytest.mark.asyncio
    async def test_logout(self, auth_service_url, redis_client):
        """Test user logout (token blacklisting)."""
        async with httpx.AsyncClient() as client:
            # Register and get tokens
            reg_response = await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "logout_user",
                    "email": "logout@example.com",
                    "password": "SecurePass123!"
                }
            )
            access_token = reg_response.json()["tokens"]["access_token"]

            # Logout
            response = await client.post(
                f"{auth_service_url}/api/v1/auth/logout",
                headers={"Authorization": f"Bearer {access_token}"}
            )
            assert response.status_code == 200
            assert "Logged out successfully" in response.json()["message"]

            # Try to use blacklisted token
            response = await client.post(
                f"{auth_service_url}/api/v1/auth/validate",
                headers={"Authorization": f"Bearer {access_token}"}
            )
            data = response.json()
            assert data["valid"] is False

    @pytest.mark.asyncio
    async def test_token_validation(self, auth_service_url, redis_client):
        """Test token validation endpoint."""
        async with httpx.AsyncClient() as client:
            # Register and get token
            reg_response = await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "validate_user",
                    "email": "validate@example.com",
                    "password": "SecurePass123!"
                }
            )
            access_token = reg_response.json()["tokens"]["access_token"]

            # Validate token
            response = await client.post(
                f"{auth_service_url}/api/v1/auth/validate",
                headers={"Authorization": f"Bearer {access_token}"}
            )
            assert response.status_code == 200
            data = response.json()
            assert data["valid"] is True
            assert data["username"] == "validate_user"
            assert data["roles"] == ["user"]
            assert data["token_type"] == "access"


class TestUserManagement:
    """Test user management endpoints."""

    @pytest.mark.asyncio
    async def test_get_current_user(self, auth_service_url, redis_client):
        """Test getting current user info."""
        async with httpx.AsyncClient() as client:
            # Register
            reg_response = await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "current_user",
                    "email": "current@example.com",
                    "password": "SecurePass123!",
                    "full_name": "Current User"
                }
            )
            access_token = reg_response.json()["tokens"]["access_token"]

            # Get current user
            response = await client.get(
                f"{auth_service_url}/api/v1/users/me",
                headers={"Authorization": f"Bearer {access_token}"}
            )
            assert response.status_code == 200
            data = response.json()
            assert data["username"] == "current_user"
            assert data["email"] == "current@example.com"
            assert data["full_name"] == "Current User"

    @pytest.mark.asyncio
    async def test_change_password(self, auth_service_url, redis_client):
        """Test password change."""
        async with httpx.AsyncClient() as client:
            # Register
            reg_response = await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "password_user",
                    "email": "password@example.com",
                    "password": "OldPass123!"
                }
            )
            access_token = reg_response.json()["tokens"]["access_token"]

            # Change password
            response = await client.post(
                f"{auth_service_url}/api/v1/users/me/password",
                headers={"Authorization": f"Bearer {access_token}"},
                json={
                    "current_password": "OldPass123!",
                    "new_password": "NewPass456!"
                }
            )
            assert response.status_code == 200
            assert "changed successfully" in response.json()["message"]

            # Login with new password
            login_response = await client.post(
                f"{auth_service_url}/api/v1/auth/login",
                json={
                    "username": "password_user",
                    "password": "NewPass456!"
                }
            )
            assert login_response.status_code == 200

    @pytest.mark.asyncio
    async def test_unauthorized_access(self, auth_service_url):
        """Test accessing protected endpoint without token."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{auth_service_url}/api/v1/users/me"
            )
            assert response.status_code == 401


class TestServiceAuth:
    """Test service-to-service authentication."""

    @pytest.mark.asyncio
    async def test_service_authentication(self, auth_service_url):
        """Test service authentication."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{auth_service_url}/api/v1/service/auth",
                json={
                    "service_name": "episodic-memory",
                    "service_secret": "CHANGE_THIS_SERVICE_SECRET"
                }
            )
            assert response.status_code == 200
            data = response.json()
            assert "service_token" in data
            assert data["token_type"] == "service"
            assert data["expires_in"] == 86400

    @pytest.mark.asyncio
    async def test_invalid_service_secret(self, auth_service_url):
        """Test service auth with invalid secret."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{auth_service_url}/api/v1/service/auth",
                json={
                    "service_name": "episodic-memory",
                    "service_secret": "wrong_secret"
                }
            )
            assert response.status_code == 401
            assert "Invalid service credentials" in response.json()["error"]


class TestJWTTokens:
    """Test JWT token structure and validation."""

    @pytest.mark.asyncio
    async def test_access_token_structure(self, auth_service_url, redis_client):
        """Test access token contains correct claims."""
        async with httpx.AsyncClient() as client:
            # Register
            reg_response = await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "jwt_user",
                    "email": "jwt@example.com",
                    "password": "SecurePass123!"
                }
            )
            access_token = reg_response.json()["tokens"]["access_token"]

            # Decode token (without verification for testing)
            payload = jwt.decode(access_token, options={"verify_signature": False})

            assert "sub" in payload  # user_id
            assert payload["username"] == "jwt_user"
            assert payload["roles"] == ["user"]
            assert payload["token_type"] == "access"
            assert "exp" in payload
            assert "iat" in payload
            assert "jti" in payload

    @pytest.mark.asyncio
    async def test_refresh_token_structure(self, auth_service_url, redis_client):
        """Test refresh token contains correct claims."""
        async with httpx.AsyncClient() as client:
            # Register
            reg_response = await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "refresh_jwt_user",
                    "email": "refreshjwt@example.com",
                    "password": "SecurePass123!"
                }
            )
            refresh_token = reg_response.json()["tokens"]["refresh_token"]

            # Decode token
            payload = jwt.decode(refresh_token, options={"verify_signature": False})

            assert payload["token_type"] == "refresh"
            assert "exp" in payload
            assert "iat" in payload


@pytest.mark.asyncio
async def test_end_to_end_auth_flow(auth_service_url, redis_client):
    """Test complete authentication flow."""
    async with httpx.AsyncClient() as client:
        # 1. Register
        reg_response = await client.post(
            f"{auth_service_url}/api/v1/auth/register",
            json={
                "username": "e2e_user",
                "email": "e2e@example.com",
                "password": "SecurePass123!",
                "full_name": "E2E User"
            }
        )
        assert reg_response.status_code == 201
        access_token = reg_response.json()["tokens"]["access_token"]
        refresh_token = reg_response.json()["tokens"]["refresh_token"]

        # 2. Access protected endpoint
        me_response = await client.get(
            f"{auth_service_url}/api/v1/users/me",
            headers={"Authorization": f"Bearer {access_token}"}
        )
        assert me_response.status_code == 200
        assert me_response.json()["username"] == "e2e_user"

        # 3. Refresh token
        refresh_response = await client.post(
            f"{auth_service_url}/api/v1/auth/refresh",
            json={"refresh_token": refresh_token}
        )
        assert refresh_response.status_code == 200
        new_access_token = refresh_response.json()["access_token"]

        # 4. Use new token
        me_response2 = await client.get(
            f"{auth_service_url}/api/v1/users/me",
            headers={"Authorization": f"Bearer {new_access_token}"}
        )
        assert me_response2.status_code == 200

        # 5. Change password
        password_response = await client.post(
            f"{auth_service_url}/api/v1/users/me/password",
            headers={"Authorization": f"Bearer {new_access_token}"},
            json={
                "current_password": "SecurePass123!",
                "new_password": "NewSecurePass456!"
            }
        )
        assert password_response.status_code == 200

        # 6. Login with new password
        login_response = await client.post(
            f"{auth_service_url}/api/v1/auth/login",
            json={
                "username": "e2e_user",
                "password": "NewSecurePass456!"
            }
        )
        assert login_response.status_code == 200

        # 7. Logout
        logout_response = await client.post(
            f"{auth_service_url}/api/v1/auth/logout",
            headers={"Authorization": f"Bearer {new_access_token}"}
        )
        assert logout_response.status_code == 200

        # 8. Verify token is blacklisted
        validate_response = await client.post(
            f"{auth_service_url}/api/v1/auth/validate",
            headers={"Authorization": f"Bearer {new_access_token}"}
        )
        assert validate_response.json()["valid"] is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
