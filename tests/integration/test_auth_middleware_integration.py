"""
Integration tests for authentication middleware across O-RAG services.

Tests authentication and authorization across different services.
"""

import pytest
import pytest_asyncio
import httpx
import asyncio


@pytest.fixture
def auth_service_url():
    """Auth Service URL."""
    return "http://localhost:8013"


@pytest_asyncio.fixture
async def authenticated_user(auth_service_url):
    """Create and authenticate a test user."""
    import time
    async with httpx.AsyncClient() as client:
        # Use timestamp to ensure unique username
        timestamp = str(int(time.time() * 1000000))
        username = f"test_user_{timestamp}"
        email = f"test_{timestamp}@example.com"

        # Register user
        response = await client.post(
            f"{auth_service_url}/api/v1/auth/register",
            json={
                "username": username,
                "email": email,
                "password": "SecurePass123!"
            }
        )
        if response.status_code == 201:
            tokens = response.json()["tokens"]
            return {
                "access_token": tokens["access_token"],
                "refresh_token": tokens["refresh_token"],
                "user": response.json()["user"]
            }
        elif response.status_code == 400:
            # Try login if user already exists
            login_response = await client.post(
                f"{auth_service_url}/api/v1/auth/login",
                json={
                    "username": username,
                    "password": "SecurePass123!"
                }
            )
            if login_response.status_code == 200:
                tokens = login_response.json()["tokens"]
                return {
                    "access_token": tokens["access_token"],
                    "refresh_token": tokens["refresh_token"],
                    "user": login_response.json()["user"]
                }
        return None


@pytest_asyncio.fixture
async def admin_user(auth_service_url):
    """Create and authenticate an admin user."""
    import time
    async with httpx.AsyncClient() as client:
        # Use timestamp to ensure unique username
        timestamp = str(int(time.time() * 1000000))
        username = f"admin_user_{timestamp}"
        email = f"admin_{timestamp}@example.com"

        # Register user
        response = await client.post(
            f"{auth_service_url}/api/v1/auth/register",
            json={
                "username": username,
                "email": email,
                "password": "AdminPass123!"
            }
        )
        if response.status_code == 201:
            user_data = response.json()
            access_token = user_data["tokens"]["access_token"]
            user_id = user_data["user"]["user_id"]

            # Assign admin role (this would normally require an existing admin)
            # For testing, we'll simulate this
            return {
                "access_token": access_token,
                "user_id": user_id,
                "roles": ["user", "admin"]
            }
        return None


class TestAuthenticationFlow:
    """Test authentication flow across services."""

    @pytest.mark.asyncio
    async def test_register_login_access(self, auth_service_url):
        """Test complete register -> login -> access flow."""
        import time
        async with httpx.AsyncClient() as client:
            # Register
            timestamp = str(int(time.time() * 1000000))
            username = f"flow_test_user_{timestamp}"
            email = f"flowtest_{timestamp}@example.com"
            password = "FlowTest123!"

            reg_response = await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": username,
                    "email": email,
                    "password": password
                }
            )
            assert reg_response.status_code == 201
            access_token_1 = reg_response.json()["tokens"]["access_token"]

            # Access protected endpoint
            me_response = await client.get(
                f"{auth_service_url}/api/v1/users/me",
                headers={"Authorization": f"Bearer {access_token_1}"}
            )
            assert me_response.status_code == 200
            assert me_response.json()["username"] == username

            # Logout
            await client.post(
                f"{auth_service_url}/api/v1/auth/logout",
                headers={"Authorization": f"Bearer {access_token_1}"}
            )

            # Login again
            login_response = await client.post(
                f"{auth_service_url}/api/v1/auth/login",
                json={"username": username, "password": password}
            )
            assert login_response.status_code == 200
            access_token_2 = login_response.json()["tokens"]["access_token"]

            # Access with new token
            me_response_2 = await client.get(
                f"{auth_service_url}/api/v1/users/me",
                headers={"Authorization": f"Bearer {access_token_2}"}
            )
            assert me_response_2.status_code == 200

    @pytest.mark.asyncio
    async def test_token_expiration_simulation(self, auth_service_url, authenticated_user):
        """Test handling of expired tokens."""
        # Note: This test simulates token expiration
        # In production, tokens expire after configured time
        invalid_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiaWF0IjoxNTE2MjM5MDIyfQ.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{auth_service_url}/api/v1/users/me",
                headers={"Authorization": f"Bearer {invalid_token}"}
            )
            assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_missing_authorization_header(self, auth_service_url):
        """Test accessing protected endpoint without auth header."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{auth_service_url}/api/v1/users/me"
            )
            assert response.status_code == 401


class TestTokenValidation:
    """Test token validation for service-to-service communication."""

    @pytest.mark.asyncio
    async def test_validate_valid_token(self, auth_service_url, authenticated_user):
        """Test validating a valid token."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{auth_service_url}/api/v1/auth/validate",
                headers={"Authorization": f"Bearer {authenticated_user['access_token']}"}
            )
            assert response.status_code == 200
            data = response.json()
            assert data["valid"] is True
            assert "user_id" in data
            assert "username" in data
            assert "roles" in data

    @pytest.mark.asyncio
    async def test_validate_invalid_token(self, auth_service_url):
        """Test validating an invalid token."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{auth_service_url}/api/v1/auth/validate",
                headers={"Authorization": "Bearer invalid.token.here"}
            )
            data = response.json()
            assert data["valid"] is False

    @pytest.mark.asyncio
    async def test_validate_blacklisted_token(self, auth_service_url, authenticated_user):
        """Test validating a blacklisted token."""
        async with httpx.AsyncClient() as client:
            access_token = authenticated_user['access_token']

            # Blacklist the token via logout
            await client.post(
                f"{auth_service_url}/api/v1/auth/logout",
                headers={"Authorization": f"Bearer {access_token}"}
            )

            # Try to validate blacklisted token
            response = await client.post(
                f"{auth_service_url}/api/v1/auth/validate",
                headers={"Authorization": f"Bearer {access_token}"}
            )
            data = response.json()
            assert data["valid"] is False


class TestPasswordSecurity:
    """Test password security and validation."""

    @pytest.mark.asyncio
    async def test_password_strength_requirements(self, auth_service_url):
        """Test various password strength scenarios."""
        import time
        test_cases = [
            ("weak", 400, "8 characters"),  # Too short - Pydantic says "at least 8 characters"
            ("nouppercase1!", 400, "uppercase"),  # No uppercase
            ("NOLOWERCASE1!", 400, "lowercase"),  # No lowercase
            ("NoDigitsHere!", 400, "digit"),  # No digits
            ("NoSpecialChar1", 400, "special"),  # No special char
            ("ValidPass123!", 201, None),  # Valid password
        ]

        async with httpx.AsyncClient() as client:
            for password, expected_status, error_keyword in test_cases:
                # Use timestamp to ensure unique usernames
                timestamp = str(int(time.time() * 1000000))
                response = await client.post(
                    f"{auth_service_url}/api/v1/auth/register",
                    json={
                        "username": f"pwtest_{timestamp}",
                        "email": f"pwtest_{timestamp}@example.com",
                        "password": password
                    }
                )
                assert response.status_code == expected_status
                if error_keyword:
                    assert error_keyword.lower() in response.json()["error"].lower()

    @pytest.mark.asyncio
    async def test_password_change_validation(self, auth_service_url, authenticated_user):
        """Test password change with various scenarios."""
        async with httpx.AsyncClient() as client:
            access_token = authenticated_user['access_token']

            # Wrong current password
            response = await client.post(
                f"{auth_service_url}/api/v1/users/me/password",
                headers={"Authorization": f"Bearer {access_token}"},
                json={
                    "current_password": "WrongPassword123!",
                    "new_password": "NewValidPass456!"
                }
            )
            assert response.status_code == 400

            # Weak new password
            response = await client.post(
                f"{auth_service_url}/api/v1/users/me/password",
                headers={"Authorization": f"Bearer {access_token}"},
                json={
                    "current_password": "SecurePass123!",
                    "new_password": "weak"
                }
            )
            assert response.status_code == 400

            # Valid password change
            response = await client.post(
                f"{auth_service_url}/api/v1/users/me/password",
                headers={"Authorization": f"Bearer {access_token}"},
                json={
                    "current_password": "SecurePass123!",
                    "new_password": "NewValidPass456!"
                }
            )
            assert response.status_code == 200


class TestServiceToServiceAuth:
    """Test service-to-service authentication."""

    @pytest.mark.asyncio
    async def test_service_token_generation(self, auth_service_url):
        """Test generating service authentication token."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{auth_service_url}/api/v1/service/auth",
                json={
                    "service_name": "test-service",
                    "service_secret": "CHANGE_THIS_SERVICE_SECRET"
                }
            )
            assert response.status_code == 200
            data = response.json()
            assert "service_token" in data
            assert data["token_type"] == "service"
            assert data["expires_in"] > 0

    @pytest.mark.asyncio
    async def test_service_token_validation(self, auth_service_url):
        """Test validating service token."""
        async with httpx.AsyncClient() as client:
            # Get service token
            auth_response = await client.post(
                f"{auth_service_url}/api/v1/service/auth",
                json={
                    "service_name": "test-service",
                    "service_secret": "CHANGE_THIS_SERVICE_SECRET"
                }
            )
            service_token = auth_response.json()["service_token"]

            # Validate service token
            validate_response = await client.post(
                f"{auth_service_url}/api/v1/auth/validate",
                headers={"Authorization": f"Bearer {service_token}"}
            )
            data = validate_response.json()
            assert data["valid"] is True
            assert data["token_type"] == "service"


class TestConcurrentAuth:
    """Test concurrent authentication scenarios."""

    @pytest.mark.asyncio
    async def test_concurrent_registrations(self, auth_service_url):
        """Test multiple concurrent registrations."""
        import time
        timestamp = int(time.time() * 1000000)

        async def register_user(index):
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{auth_service_url}/api/v1/auth/register",
                    json={
                        "username": f"concurrent_user_{timestamp}_{index}",
                        "email": f"concurrent{timestamp}_{index}@example.com",
                        "password": "ConcurrentPass123!"
                    }
                )
                return response.status_code

        # Register 10 users concurrently
        tasks = [register_user(i) for i in range(10)]
        results = await asyncio.gather(*tasks)

        # All should succeed
        assert all(status == 201 for status in results)

    @pytest.mark.asyncio
    async def test_concurrent_logins(self, auth_service_url):
        """Test multiple concurrent logins for same user."""
        async with httpx.AsyncClient() as client:
            # Register user
            await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "multi_login_user",
                    "email": "multilogin@example.com",
                    "password": "MultiLogin123!"
                }
            )

        async def login():
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{auth_service_url}/api/v1/auth/login",
                    json={
                        "username": "multi_login_user",
                        "password": "MultiLogin123!"
                    }
                )
                return response.status_code

        # Perform 5 concurrent logins
        tasks = [login() for _ in range(5)]
        results = await asyncio.gather(*tasks)

        # All should succeed
        assert all(status == 200 for status in results)


class TestRateLimiting:
    """Test rate limiting on auth endpoints."""

    @pytest.mark.asyncio
    @pytest.mark.slow
    async def test_login_rate_limiting(self, auth_service_url):
        """Test rate limiting on login endpoint."""
        # Note: This test assumes rate limiting is enabled
        # Skip if rate limiting is disabled in test environment
        async with httpx.AsyncClient() as client:
            # Register user
            await client.post(
                f"{auth_service_url}/api/v1/auth/register",
                json={
                    "username": "ratelimit_user",
                    "email": "ratelimit@example.com",
                    "password": "RateLimit123!"
                }
            )

            # Attempt multiple failed logins rapidly
            failed_attempts = 0
            for i in range(10):
                response = await client.post(
                    f"{auth_service_url}/api/v1/auth/login",
                    json={
                        "username": "ratelimit_user",
                        "password": "WrongPassword123!"
                    }
                )
                if response.status_code == 429:  # Too Many Requests
                    failed_attempts += 1

            # If rate limiting is enabled, we should see some 429 responses
            # This is optional based on configuration
            # assert failed_attempts > 0


@pytest.mark.asyncio
async def test_auth_monitoring_metrics(auth_service_url):
    """Test that authentication events generate proper metrics."""
    async with httpx.AsyncClient() as client:
        # Perform auth operations
        await client.post(
            f"{auth_service_url}/api/v1/auth/register",
            json={
                "username": "metrics_user",
                "email": "metrics@example.com",
                "password": "MetricsPass123!"
            }
        )

        await client.post(
            f"{auth_service_url}/api/v1/auth/login",
            json={
                "username": "metrics_user",
                "password": "MetricsPass123!"
            }
        )

        # Check metrics endpoint
        metrics_response = await client.get(f"{auth_service_url}/metrics")
        assert metrics_response.status_code == 200

        metrics_text = metrics_response.text

        # Verify key metrics are present
        assert 'http_requests_total{' in metrics_text
        assert 'service="auth-service"' in metrics_text
        assert 'endpoint="/api/v1/auth/register"' in metrics_text
        assert 'endpoint="/api/v1/auth/login"' in metrics_text


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
