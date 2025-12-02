"""
Integration tests for Phase 9 auth features: OAuth endpoints, API keys, MFA, and rate limiting.

These tests assume the auth service is running locally on port 8013 and Redis is available.
"""

import time
import pytest
import pytest_asyncio
import httpx

pyotp = pytest.importorskip("pyotp", reason="pyotp not installed; skipping Phase 9 auth tests")


AUTH_URL = "http://localhost:8013"


@pytest_asyncio.fixture
async def auth_client():
    """Async HTTP client that skips tests if auth service is not running."""
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            health = await client.get(f"{AUTH_URL}/health")
        except httpx.RequestError:
            pytest.skip("auth service is not running on http://localhost:8013")
        if health.status_code != 200:
            pytest.skip("auth service is not running on http://localhost:8013")
        yield client


async def _register_user(client: httpx.AsyncClient, suffix: str):
    """Register a user and return (access_token, refresh_token, user_id, email)."""
    email = f"phase9_{suffix}@example.com"
    username = f"phase9_user_{suffix}"
    response = await client.post(
        f"{AUTH_URL}/api/v1/auth/register",
        json={
            "username": username,
            "email": email,
            "password": "SecurePass123!",
            "full_name": "Phase9 User"
        }
    )
    assert response.status_code == 201, response.text
    data = response.json()
    tokens = data["tokens"]

    me = await client.get(
        f"{AUTH_URL}/api/v1/users/me",
        headers={"Authorization": f"Bearer {tokens['access_token']}"}
    )
    assert me.status_code == 200, me.text
    user_id = me.json()["user_id"]
    return tokens["access_token"], tokens["refresh_token"], user_id, email


@pytest.mark.asyncio
async def test_oauth_endpoints_require_config(auth_client):
    """OAuth endpoints should reject when providers are not configured."""
    # When providers are disabled/unconfigured, the service returns 400 with a helpful error.
    authorize = await auth_client.get(f"{AUTH_URL}/api/v1/auth/oauth/google", follow_redirects=False)
    assert authorize.status_code == 400
    assert "not configured" in authorize.json()["error"].lower()

    callback = await auth_client.get(
        f"{AUTH_URL}/api/v1/auth/oauth/callback/google",
        params={"code": "test", "state": "invalid"}
    )
    assert callback.status_code == 400
    assert "not configured" in callback.json()["error"].lower()


@pytest.mark.asyncio
async def test_api_key_lifecycle(auth_client):
    """Create, list, validate, and delete an API key."""
    suffix = str(int(time.time() * 1000))
    access_token, _, user_id, _ = await _register_user(auth_client, f"apikey_{suffix}")
    headers = {"Authorization": f"Bearer {access_token}"}

    # Create API key
    create_resp = await auth_client.post(
        f"{AUTH_URL}/api/v1/api-keys",
        headers=headers,
        json={"name": "integration-key", "scopes": ["read"], "expires_in_days": 1}
    )
    assert create_resp.status_code == 201, create_resp.text
    api_key_data = create_resp.json()
    plain_key = api_key_data["api_key"]
    key_id = api_key_data["key_id"]

    # List keys and confirm presence
    list_resp = await auth_client.get(f"{AUTH_URL}/api/v1/api-keys", headers=headers)
    assert list_resp.status_code == 200, list_resp.text
    keys = list_resp.json()["api_keys"]
    assert any(k["key_id"] == key_id for k in keys)

    # Validate key
    validate_resp = await auth_client.post(
        f"{AUTH_URL}/api/v1/auth/validate-api-key",
        json={"api_key": plain_key}
    )
    assert validate_resp.status_code == 200, validate_resp.text
    validate_data = validate_resp.json()
    assert validate_data["valid"] is True
    assert validate_data["user_id"] == user_id
    assert validate_data["key_id"] == key_id
    assert "read" in validate_data["scopes"]

    # Delete key
    delete_resp = await auth_client.delete(
        f"{AUTH_URL}/api/v1/api-keys/{key_id}",
        headers=headers
    )
    assert delete_resp.status_code == 200, delete_resp.text

    # Validation should now fail
    post_delete_validate = await auth_client.post(
        f"{AUTH_URL}/api/v1/auth/validate-api-key",
        json={"api_key": plain_key}
    )
    assert post_delete_validate.status_code == 200, post_delete_validate.text
    assert post_delete_validate.json()["valid"] is False


@pytest.mark.asyncio
async def test_mfa_enrollment_and_verification(auth_client):
    """Enroll MFA, verify with TOTP, check status, and disable."""
    suffix = str(int(time.time() * 1000))
    access_token, _, user_id, email = await _register_user(auth_client, f"mfa_{suffix}")
    headers = {"Authorization": f"Bearer {access_token}"}

    enroll_resp = await auth_client.post(f"{AUTH_URL}/api/v1/mfa/enroll", headers=headers)
    assert enroll_resp.status_code == 200, enroll_resp.text
    enroll_data = enroll_resp.json()
    secret = enroll_data["secret"]
    backup_codes = enroll_data["backup_codes"]
    assert len(backup_codes) > 0

    totp = pyotp.TOTP(secret)
    code = totp.now()

    verify_enroll = await auth_client.post(
        f"{AUTH_URL}/api/v1/mfa/verify-enrollment",
        headers=headers,
        json={"code": code}
    )
    assert verify_enroll.status_code == 200, verify_enroll.text
    assert verify_enroll.json()["success"] is True

    status_resp = await auth_client.get(f"{AUTH_URL}/api/v1/mfa/status", headers=headers)
    assert status_resp.status_code == 200, status_resp.text
    status_data = status_resp.json()
    assert status_data["is_enabled"] is True
    assert status_data["remaining_backup_codes"] >= 0

    # Verify login code (fresh TOTP)
    verify_login = await auth_client.post(
        f"{AUTH_URL}/api/v1/mfa/verify",
        headers=headers,
        json={"code": totp.now(), "is_backup_code": False}
    )
    assert verify_login.status_code == 200, verify_login.text
    assert verify_login.json()["success"] is True

    # Disable MFA and confirm status
    disable_resp = await auth_client.delete(f"{AUTH_URL}/api/v1/mfa", headers=headers)
    assert disable_resp.status_code == 200, disable_resp.text
    assert disable_resp.json()["success"] is True

    status_after_disable = await auth_client.get(f"{AUTH_URL}/api/v1/mfa/status", headers=headers)
    assert status_after_disable.status_code == 200, status_after_disable.text
    assert status_after_disable.json()["is_enabled"] is False


@pytest.mark.asyncio
async def test_rate_limit_internal_endpoint(auth_client):
    """Hit the internal rate-limit endpoint until a block occurs."""
    identifier = f"rate-test-{int(time.time() * 1000)}"
    allowed_count = 0
    blocked_at = None

    for attempt in range(70):
        resp = await auth_client.post(
            f"{AUTH_URL}/api/v1/internal/rate-limit",
            json={"user_id": identifier, "roles": ["user"]}
        )
        assert resp.status_code == 200, resp.text
        data = resp.json()

        if data["allowed"]:
            allowed_count += 1
        else:
            blocked_at = attempt + 1
            assert data["remaining"] == 0
            assert data["retry_after"] is not None
            break

    assert allowed_count > 0  # We allowed some requests first
    assert blocked_at is not None  # Eventually hit the limit
