"""
JWT token generation and validation.

Handles access tokens, refresh tokens, and token blacklisting.
"""

import jwt
import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from .config import JWTConfig
from .models import TokenPair, TokenPayload, User


class JWTManager:
    """Manages JWT token creation and validation."""

    def __init__(self, config: JWTConfig, redis_client=None):
        """
        Initialize JWT manager.

        Args:
            config: JWT configuration
            redis_client: Redis client for token blacklist
        """
        self.config = config
        self.redis = redis_client

    def create_access_token(
        self,
        user: User,
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """
        Create an access token for a user.

        Args:
            user: User object
            expires_delta: Optional custom expiration time

        Returns:
            JWT access token
        """
        if expires_delta is None:
            expires_delta = timedelta(minutes=self.config.access_token_expire_minutes)

        now = datetime.utcnow()
        expire = now + expires_delta

        payload = {
            "sub": user.user_id,
            "username": user.username,
            "roles": user.roles,
            "exp": int(expire.timestamp()),
            "iat": int(now.timestamp()),
            "jti": str(uuid.uuid4()),
            "token_type": "access"
        }

        token = jwt.encode(
            payload,
            self.config.secret_key,
            algorithm=self.config.algorithm
        )

        return token

    def create_refresh_token(
        self,
        user: User,
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """
        Create a refresh token for a user.

        Args:
            user: User object
            expires_delta: Optional custom expiration time

        Returns:
            JWT refresh token
        """
        if expires_delta is None:
            expires_delta = timedelta(days=self.config.refresh_token_expire_days)

        now = datetime.utcnow()
        expire = now + expires_delta

        payload = {
            "sub": user.user_id,
            "username": user.username,
            "roles": user.roles,
            "exp": int(expire.timestamp()),
            "iat": int(now.timestamp()),
            "jti": str(uuid.uuid4()),
            "token_type": "refresh"
        }

        token = jwt.encode(
            payload,
            self.config.secret_key,
            algorithm=self.config.algorithm
        )

        return token

    def create_token_pair(self, user: User) -> TokenPair:
        """
        Create access and refresh token pair.

        Args:
            user: User object

        Returns:
            TokenPair with access and refresh tokens
        """
        access_token = self.create_access_token(user)
        refresh_token = self.create_refresh_token(user)

        return TokenPair(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=self.config.access_token_expire_minutes * 60
        )

    def verify_token(
        self,
        token: str,
        expected_type: Optional[str] = None
    ) -> Optional[TokenPayload]:
        """
        Verify and decode a JWT token.

        Args:
            token: JWT token string
            expected_type: Expected token type ("access" or "refresh")

        Returns:
            TokenPayload if valid, None otherwise
        """
        try:
            payload = jwt.decode(
                token,
                self.config.secret_key,
                algorithms=[self.config.algorithm]
            )

            # Check if token is blacklisted
            if self.redis and self._is_token_blacklisted(payload.get("jti")):
                return None

            # Verify token type if specified
            if expected_type and payload.get("token_type") != expected_type:
                return None

            return TokenPayload(**payload)

        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
        except Exception:
            return None

    def blacklist_token(self, token: str) -> bool:
        """
        Add a token to the blacklist.

        Args:
            token: JWT token to blacklist

        Returns:
            True if successful
        """
        if not self.redis:
            return False

        try:
            payload = jwt.decode(
                token,
                self.config.secret_key,
                algorithms=[self.config.algorithm],
                options={"verify_exp": False}  # Allow expired tokens to be blacklisted
            )

            jti = payload.get("jti")
            exp = payload.get("exp")

            if not jti or not exp:
                return False

            # Calculate TTL (time until token expires)
            now = datetime.utcnow().timestamp()
            ttl = int(exp - now)

            if ttl > 0:
                # Store in Redis with expiration
                self.redis.setex(
                    f"blacklist:{jti}",
                    ttl,
                    "1"
                )

            return True

        except Exception:
            return False

    def _is_token_blacklisted(self, jti: str) -> bool:
        """
        Check if a token is blacklisted.

        Args:
            jti: JWT ID

        Returns:
            True if blacklisted
        """
        if not self.redis or not jti:
            return False

        try:
            return self.redis.exists(f"blacklist:{jti}") > 0
        except Exception:
            return False

    def create_service_token(
        self,
        service_name: str,
        expires_delta: Optional[timedelta] = None
    ) -> str:
        """
        Create a service-to-service authentication token.

        Args:
            service_name: Name of the service
            expires_delta: Optional custom expiration time

        Returns:
            JWT service token
        """
        if expires_delta is None:
            expires_delta = timedelta(hours=24)

        now = datetime.utcnow()
        expire = now + expires_delta

        payload = {
            "sub": service_name,
            "service": service_name,
            "exp": int(expire.timestamp()),
            "iat": int(now.timestamp()),
            "jti": str(uuid.uuid4()),
            "token_type": "service"
        }

        token = jwt.encode(
            payload,
            self.config.secret_key,
            algorithm=self.config.algorithm
        )

        return token

    def verify_service_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Verify a service-to-service token.

        Args:
            token: Service token

        Returns:
            Token payload if valid, None otherwise
        """
        try:
            payload = jwt.decode(
                token,
                self.config.secret_key,
                algorithms=[self.config.algorithm]
            )

            if payload.get("token_type") != "service":
                return None

            return payload

        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
        except Exception:
            return None
