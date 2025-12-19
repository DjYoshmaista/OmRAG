"""
JWT token generation and validation.

Handles access tokens, refresh tokens, and token blacklisting.
"""
import base64
import hashlib
import hmac
import json
import jwt as _jwt
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
import sys
import os

# Add parent directory to path for shared imports
sys.path.append(os.path.join(os.path.dirname(__file__), '../..'))

try:
    from services.auth_service.config import JWTConfig
    from services.auth_service.models import TokenPair, TokenPayload, User
except ModuleNotFoundError:
    sys.path.append(os.path.dirname(__file__))
    from config import JWTConfig  # type: ignore
    from models import TokenPair, TokenPayload, User  # type: ignore

# Import shared logging utilities
from shared.utils.python import get_logger

logger = get_logger(__name__)

_HAS_PYJWT = hasattr(_jwt, "encode") and hasattr(_jwt, "decode")


if _HAS_PYJWT:
    InvalidTokenError = _jwt.InvalidTokenError  # type: ignore[attr-defined]
    ExpiredSignatureError = _jwt.ExpiredSignatureError  # type: ignore[attr-defined]
else:
    class InvalidTokenError(Exception):
        """Raised when a JWT is malformed or fails verification."""

    class ExpiredSignatureError(InvalidTokenError):
        """Raised when a JWT is expired."""


def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode((data + padding).encode("ascii"))


def _fallback_encode(payload: Dict[str, Any], secret: str, algorithm: str) -> str:
    if algorithm != "HS256":
        raise ValueError(f"Unsupported JWT algorithm for fallback encoder: {algorithm}")

    header = {"alg": algorithm, "typ": "JWT"}
    header_b64 = _b64url_encode(json.dumps(header, separators=(",", ":"), sort_keys=True).encode("utf-8"))
    payload_b64 = _b64url_encode(json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8"))
    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    signature = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
    signature_b64 = _b64url_encode(signature)
    return f"{header_b64}.{payload_b64}.{signature_b64}"


def _fallback_decode(
    token: str,
    secret: str,
    algorithms: list[str],
    options: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    options = options or {}
    verify_exp = options.get("verify_exp", True)

    parts = token.split(".")
    if len(parts) != 3:
        raise InvalidTokenError("Invalid token format")

    header_b64, payload_b64, signature_b64 = parts
    try:
        header = json.loads(_b64url_decode(header_b64).decode("utf-8"))
        payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
    except Exception as exc:
        raise InvalidTokenError("Invalid token encoding") from exc

    alg = header.get("alg")
    if not alg or alg not in algorithms:
        raise InvalidTokenError("Disallowed token algorithm")
    if alg != "HS256":
        raise InvalidTokenError("Unsupported token algorithm")

    signing_input = f"{header_b64}.{payload_b64}".encode("ascii")
    expected_sig = hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest()
    actual_sig = _b64url_decode(signature_b64)
    if not hmac.compare_digest(expected_sig, actual_sig):
        raise InvalidTokenError("Invalid token signature")

    if verify_exp:
        exp = payload.get("exp")
        if isinstance(exp, (int, float)):
            now = int(datetime.now(timezone.utc).timestamp())
            if now >= int(exp):
                raise ExpiredSignatureError("Token expired")

    return payload


def jwt_encode(payload: Dict[str, Any], secret: str, algorithm: str) -> str:
    if _HAS_PYJWT:
        return _jwt.encode(payload, secret, algorithm=algorithm)
    return _fallback_encode(payload, secret, algorithm)


def jwt_decode(
    token: str,
    secret: str,
    algorithms: list[str],
    *,
    options: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    if _HAS_PYJWT:
        return _jwt.decode(token, secret, algorithms=algorithms, options=options)
    return _fallback_decode(token, secret, algorithms, options=options)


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
        
        logger.info("jwt_manager_initialized",
                   algorithm=config.algorithm,
                   access_token_expire_minutes=config.access_token_expire_minutes,
                   refresh_token_expire_days=config.refresh_token_expire_days,
                   redis_enabled=redis_client is not None)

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

        now = datetime.now(timezone.utc)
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

        try:
            token = jwt_encode(
                payload,
                self.config.secret_key,
                algorithm=self.config.algorithm
            )
            
            logger.info("access_token_created",
                       user_id=user.user_id,
                       username=user.username,
                       expires_in_seconds=int(expires_delta.total_seconds()),
                       token_type="access")
            
            return token
            
        except Exception as e:
            logger.error("access_token_creation_failed",
                        user_id=user.user_id,
                        error=str(e),
                        error_type=type(e).__name__)
            raise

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

        now = datetime.now(timezone.utc)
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

        try:
            token = jwt_encode(
                payload,
                self.config.secret_key,
                algorithm=self.config.algorithm
            )

            logger.info("refresh_token_created",
                       user_id=user.user_id,
                       username=user.username,
                       expires_in_seconds=int(expires_delta.total_seconds()),
                       token_type="refresh")

            return token

        except Exception as e:
            logger.error("refresh_token_creation_failed",
                        user_id=user.user_id,
                        error=str(e),
                        error_type=type(e).__name__)
            raise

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

    async def verify_token(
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
            payload = jwt_decode(
                token,
                self.config.secret_key,
                algorithms=[self.config.algorithm],
            )

            # Check if token is blacklisted
            if self.redis and await self._is_token_blacklisted(payload.get("jti")):
                logger.warning("token_verification_failed_blacklisted",
                            jti=payload.get("jti"),
                            user_id=payload.get("sub"),
                            expected_type=expected_type)
                return None

            # Verify token type if specified
            if expected_type and payload.get("token_type") != expected_type:
                logger.warning("token_verification_failed_type_mismatch",
                            jti=payload.get("jti"),
                            user_id=payload.get("sub"),
                            expected_type=expected_type,
                            actual_type=payload.get("token_type"))
                return None

            logger.debug("token_verified_successfully",
                       jti=payload.get("jti"),
                       user_id=payload.get("sub"),
                       token_type=payload.get("token_type"))

            return TokenPayload(**payload)

        except ExpiredSignatureError:
            logger.debug("token_verification_failed_expired",
                        expected_type=expected_type)
            return None
        except InvalidTokenError as e:
            logger.warning("token_verification_failed_invalid",
                        error=str(e),
                        expected_type=expected_type)
            return None
        except Exception as e:
            logger.error("token_verification_failed_unexpected",
                        error=str(e),
                        error_type=type(e).__name__,
                        expected_type=expected_type)
            return None

    async def blacklist_token(self, token: str) -> bool:
        """
        Add a token to the blacklist.

        Args:
            token: JWT token to blacklist

        Returns:
            True if successful
        """
        if not self.redis:
            logger.warning("token_blacklist_failed_no_redis")
            return False

        try:
            payload = jwt_decode(
                token,
                self.config.secret_key,
                algorithms=[self.config.algorithm],
                options={"verify_exp": False}  # Allow expired tokens to be blacklisted
            )

            jti = payload.get("jti")
            exp = payload.get("exp")
            user_id = payload.get("sub")

            if not jti or not exp:
                logger.error("token_blacklist_failed_invalid_payload",
                            jti=jti,
                            exp=exp,
                            user_id=user_id)
                return False

            # Calculate TTL (time until token expires)
            now = datetime.now(timezone.utc).timestamp()
            ttl = int(exp - now)

            if ttl > 0:
                # Store in Redis with expiration
                await self.redis.setex(
                    f"blacklist:{jti}",
                    ttl,
                    "1"
                )
                
                logger.info("token_blacklisted",
                           jti=jti,
                           user_id=user_id,
                           ttl_seconds=ttl)
            else:
                logger.info("token_blacklist_skipped_already_expired",
                           jti=jti,
                           user_id=user_id)

            return True

        except Exception as e:
            logger.error("token_blacklist_failed",
                        error=str(e),
                        error_type=type(e).__name__)
            return False

    async def _is_token_blacklisted(self, jti: str) -> bool:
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
            return await self.redis.exists(f"blacklist:{jti}") > 0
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

        now = datetime.now(timezone.utc)
        expire = now + expires_delta

        payload = {
            "sub": service_name,
            "service": service_name,
            "exp": int(expire.timestamp()),
            "iat": int(now.timestamp()),
            "jti": str(uuid.uuid4()),
            "token_type": "service"
        }

        token = jwt_encode(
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
            payload = jwt_decode(
                token,
                self.config.secret_key,
                algorithms=[self.config.algorithm]
            )

            if payload.get("token_type") != "service":
                return None

            return payload

        except ExpiredSignatureError:
            return None
        except InvalidTokenError:
            return None
        except Exception:
            return None
