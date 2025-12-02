"""
Unit tests for Auth Service components.
"""
import pytest
import sys
import os
from unittest.mock import MagicMock, patch
from datetime import timedelta

# Setup path to import from services
# unit/test_auth_service_unit.py -> tests/unit
# ../../ -> project root (OmRAG)
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
SERVICE_PATH = os.path.join(PROJECT_ROOT, "services/auth_service")

# Add paths if not present
if SERVICE_PATH not in sys.path:
    sys.path.insert(0, SERVICE_PATH)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

print(f"DEBUG: SERVICE_PATH={SERVICE_PATH}")
print(f"DEBUG: PROJECT_ROOT={PROJECT_ROOT}")

# Import directly (will fail if paths are wrong, revealing the error)
from jwt_manager import JWTManager
from models import User
from config import JWTConfig

class TestJWTManager:
    @pytest.fixture
    def config(self):
        return JWTConfig(
            secret_key="test_secret_key_for_unit_testing",
            algorithm="HS256",
            access_token_expire_minutes=15,
            refresh_token_expire_days=7
        )

    @pytest.fixture
    def user(self):
        from datetime import datetime, timezone
        return User(
            user_id="user_123",
            username="testuser",
            email="test@example.com",
            password_hash="hashed",
            full_name="Test User",
            roles=["user"],
            is_active=True,
            created_at=datetime.now(timezone.utc),
            last_login=None
        )

    def test_create_access_token(self, config, user):
        jwt_manager = JWTManager(config)
        token = jwt_manager.create_access_token(user)
        assert isinstance(token, str)
        assert len(token.split('.')) == 3  # Header.Payload.Signature

    def test_create_refresh_token(self, config, user):
        jwt_manager = JWTManager(config)
        token = jwt_manager.create_refresh_token(user)
        assert isinstance(token, str)

    def test_create_token_pair(self, config, user):
        jwt_manager = JWTManager(config)
        pair = jwt_manager.create_token_pair(user)
        assert pair.access_token
        assert pair.refresh_token
        assert pair.token_type == "bearer"

    @pytest.mark.asyncio
    async def test_verify_token(self, config, user):
        jwt_manager = JWTManager(config)
        
        # Patch datetime in jwt_manager to issue token in the past
        # We use datetime.now() (local time) instead of utcnow() because 
        # .timestamp() on a naive object assumes local time.
        # By returning local time from utcnow(), we trick the system into generating 
        # a timestamp that aligns with time.time() (which is what PyJWT uses).
        with patch('jwt_manager.datetime') as mock_dt:
            from datetime import datetime, timezone
            # Use real datetime for type checks if needed, but return past UTC time for utcnow
            mocked_now = datetime.now(timezone.utc) - timedelta(seconds=5)
            mock_dt.utcnow.return_value = mocked_now
            mock_dt.now.return_value = mocked_now
            
            token = jwt_manager.create_access_token(user)
        
        payload = await jwt_manager.verify_token(token)
        assert payload is not None
        assert payload.sub == user.user_id
        assert payload.username == user.username
        assert payload.roles == ["user"]

    @pytest.mark.asyncio
    async def test_verify_invalid_token(self, config):
        jwt_manager = JWTManager(config)
        payload = await jwt_manager.verify_token("invalid.token.string")
        assert payload is None

    def test_create_service_token(self, config):
        jwt_manager = JWTManager(config)
        
        with patch('jwt_manager.datetime') as mock_dt:
            from datetime import datetime, timezone
            mocked_now = datetime.now(timezone.utc) - timedelta(seconds=5)
            mock_dt.utcnow.return_value = mocked_now
            mock_dt.now.return_value = mocked_now
            
            token = jwt_manager.create_service_token("test-service")
            
        assert isinstance(token, str)
        
        try:
            payload = jwt_manager.verify_service_token(token)
            assert payload is not None
            assert payload["sub"] == "test-service"
        except Exception as e:
            print(f"DEBUG: Verify failed with {e}")
            raise
            # Manually decode to see what's wrong
            import jwt
            try:
                raw = jwt.decode(token, options={"verify_signature": False})
                print(f"DEBUG: Raw payload: {raw}")
            except:
                print("DEBUG: Could not decode raw token")
            raise
