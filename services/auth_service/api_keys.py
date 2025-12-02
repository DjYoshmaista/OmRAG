"""
API Key Management

Provides API key generation, hashing, and validation for programmatic access.
API keys are an alternative to JWT tokens for machine-to-machine authentication.

Key Features:
- Secure API key generation with cryptographic randomness
- BCrypt hashing for secure storage
- Per-key metadata (name, scopes, expiration)
- Rate limiting per API key
- Audit logging for API key usage

Security Notes:
- API keys are shown only once at creation (like GitHub personal access tokens)
- Keys are hashed before storage using bcrypt
- Keys support optional expiration dates
- Keys can be scoped to specific permissions
"""

import secrets
import string
from datetime import datetime, timedelta
from typing import Optional, List, Dict
from dataclasses import dataclass, asdict
import bcrypt
from structlog import get_logger

logger = get_logger(__name__)


@dataclass
class APIKey:
    """API Key model.

    Attributes:
        key_id: Unique identifier for the API key
        user_id: Owner of the API key
        name: Human-readable name for the key
        key_hash: Bcrypt hash of the API key (never store plain key!)
        scopes: List of permission scopes
        created_at: Timestamp of key creation
        last_used_at: Timestamp of last usage
        expires_at: Optional expiration timestamp
        is_active: Whether the key is active
    """
    key_id: str
    user_id: str
    name: str
    key_hash: str
    scopes: List[str]
    created_at: datetime
    last_used_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None
    is_active: bool = True

    def to_dict(self) -> Dict:
        """Convert to dictionary for storage."""
        data = asdict(self)
        # Convert datetimes to ISO strings for Redis storage
        data['created_at'] = self.created_at.isoformat()
        data['last_used_at'] = self.last_used_at.isoformat() if self.last_used_at else ""
        data['expires_at'] = self.expires_at.isoformat() if self.expires_at else ""
        # Serialize non-primitive types for Redis
        data['scopes'] = ",".join(self.scopes) if self.scopes else ""
        data['is_active'] = "1" if self.is_active else "0"
        return data

    @classmethod
    def from_dict(cls, data: Dict) -> 'APIKey':
        """Create APIKey from dictionary."""
        # Convert ISO strings back to datetimes
        data['created_at'] = datetime.fromisoformat(data['created_at'])
        if data.get('last_used_at'):
            data['last_used_at'] = datetime.fromisoformat(data['last_used_at'])
        else:
            data['last_used_at'] = None
        if data.get('expires_at'):
            data['expires_at'] = datetime.fromisoformat(data['expires_at'])
        else:
            data['expires_at'] = None
        scopes_val = data.get('scopes', "")
        data['scopes'] = scopes_val.split(",") if scopes_val else []
        data['is_active'] = data.get('is_active') in ("1", "true", "True", True)
        return cls(**data)


class APIKeyManager:
    """Manages API key generation, validation, and storage."""

    # API key format: omrag_<32 random chars>
    # Example: omrag_a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6
    KEY_PREFIX = "omrag_"
    KEY_LENGTH = 32  # Length of random portion

    def __init__(self, redis_client, bcrypt_rounds: int = 12):
        """Initialize API Key Manager.

        Args:
            redis_client: Async Redis client for storage
            bcrypt_rounds: Number of bcrypt hashing rounds
        """
        self.redis = redis_client
        self.bcrypt_rounds = bcrypt_rounds
        self.logger = logger.bind(component="api_key_manager")

    def generate_api_key(self) -> str:
        """Generate a new API key.

        Returns:
            API key string in format: omrag_<32_random_chars>

        Example:
            omrag_a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6
        """
        # Use cryptographically secure random generation
        alphabet = string.ascii_lowercase + string.digits
        random_part = ''.join(secrets.choice(alphabet) for _ in range(self.KEY_LENGTH))
        return f"{self.KEY_PREFIX}{random_part}"

    def hash_api_key(self, api_key: str) -> str:
        """Hash an API key using bcrypt.

        Args:
            api_key: Plain text API key

        Returns:
            Bcrypt hash of the API key
        """
        salt = bcrypt.gensalt(rounds=self.bcrypt_rounds)
        hashed = bcrypt.hashpw(api_key.encode('utf-8'), salt)
        return hashed.decode('utf-8')

    def verify_api_key(self, api_key: str, key_hash: str) -> bool:
        """Verify an API key against its hash.

        Args:
            api_key: Plain text API key to verify
            key_hash: Stored bcrypt hash

        Returns:
            True if key matches hash
        """
        try:
            return bcrypt.checkpw(
                api_key.encode('utf-8'),
                key_hash.encode('utf-8')
            )
        except Exception as e:
            self.logger.error("api_key_verification_failed", error=str(e))
            return False

    async def create_api_key(
        self,
        user_id: str,
        name: str,
        scopes: List[str],
        expires_in_days: Optional[int] = None
    ) -> tuple[APIKey, str]:
        """Create a new API key for a user.

        Args:
            user_id: User ID who owns the key
            name: Human-readable name for the key
            scopes: List of permission scopes
            expires_in_days: Optional expiration in days from now

        Returns:
            Tuple of (APIKey object, plain_text_key)
            WARNING: plain_text_key is returned ONLY ONCE and never stored

        Example:
            api_key, plain_key = await manager.create_api_key(
                user_id="user_123",
                name="Production API",
                scopes=["read:data", "write:data"],
                expires_in_days=90
            )
            # Show plain_key to user NOW - it won't be retrievable later!
        """
        # Generate key ID and plain key
        key_id = f"key_{secrets.token_hex(16)}"
        plain_key = self.generate_api_key()

        # Hash the key
        key_hash = self.hash_api_key(plain_key)

        # Calculate expiration
        expires_at = None
        if expires_in_days:
            expires_at = datetime.utcnow() + timedelta(days=expires_in_days)

        # Create APIKey object
        api_key = APIKey(
            key_id=key_id,
            user_id=user_id,
            name=name,
            key_hash=key_hash,
            scopes=scopes,
            created_at=datetime.utcnow(),
            expires_at=expires_at
        )

        # Store in Redis
        await self._store_api_key(api_key)

        self.logger.info("api_key_created",
                        key_id=key_id,
                        user_id=user_id,
                        name=name,
                        scopes=scopes)

        return api_key, plain_key

    async def validate_api_key(self, plain_key: str) -> Optional[APIKey]:
        """Validate an API key and return associated metadata.

        Args:
            plain_key: Plain text API key to validate

        Returns:
            APIKey object if valid, None otherwise

        Validation checks:
            - Key format is correct
            - Key exists in database
            - Key hash matches
            - Key is active
            - Key has not expired
        """
        # Verify format
        if not plain_key.startswith(self.KEY_PREFIX):
            self.logger.warning("invalid_api_key_format", prefix=plain_key[:10])
            return None

        # Get all API keys and check each hash
        # (In production, consider indexing by key prefix for better performance)
        keys = await self.list_all_api_keys()

        for api_key in keys:
            if self.verify_api_key(plain_key, api_key.key_hash):
                # Check if key is active
                if not api_key.is_active:
                    self.logger.warning("inactive_api_key_used",
                                      key_id=api_key.key_id)
                    return None

                # Check expiration
                if api_key.expires_at and datetime.utcnow() > api_key.expires_at:
                    self.logger.warning("expired_api_key_used",
                                      key_id=api_key.key_id,
                                      expired_at=api_key.expires_at)
                    return None

                # Update last_used_at
                api_key.last_used_at = datetime.utcnow()
                await self._store_api_key(api_key)

                self.logger.info("api_key_validated",
                               key_id=api_key.key_id,
                               user_id=api_key.user_id)
                return api_key

        self.logger.warning("api_key_not_found")
        return None

    async def revoke_api_key(self, key_id: str) -> bool:
        """Revoke (deactivate) an API key.

        Args:
            key_id: Key ID to revoke

        Returns:
            True if key was revoked, False if not found
        """
        api_key = await self.get_api_key(key_id)
        if not api_key:
            return False

        api_key.is_active = False
        await self._store_api_key(api_key)

        self.logger.info("api_key_revoked",
                        key_id=key_id,
                        user_id=api_key.user_id)
        return True

    async def delete_api_key(self, key_id: str) -> bool:
        """Permanently delete an API key.

        Args:
            key_id: Key ID to delete

        Returns:
            True if key was deleted, False if not found
        """
        result = await self.redis.delete(f"api_key:{key_id}")
        if result:
            self.logger.info("api_key_deleted", key_id=key_id)
            return True
        return False

    async def get_api_key(self, key_id: str) -> Optional[APIKey]:
        """Get API key by ID.

        Args:
            key_id: Key ID to retrieve

        Returns:
            APIKey object if found, None otherwise
        """
        data = await self.redis.hgetall(f"api_key:{key_id}")
        if not data:
            return None
        return APIKey.from_dict(data)

    async def list_user_api_keys(self, user_id: str) -> List[APIKey]:
        """List all API keys for a user.

        Args:
            user_id: User ID

        Returns:
            List of APIKey objects
        """
        # Get user's key IDs from index
        key_ids = await self.redis.smembers(f"user_api_keys:{user_id}")
        if not key_ids:
            return []

        # Fetch each key
        keys = []
        for key_id in key_ids:
            api_key = await self.get_api_key(key_id)
            if api_key:
                keys.append(api_key)

        return keys

    async def list_all_api_keys(self) -> List[APIKey]:
        """List all API keys in the system (admin only).

        Returns:
            List of all APIKey objects
        """
        # Scan for all api_key:* keys
        keys = []
        cursor = 0
        while True:
            cursor, key_patterns = await self.redis.scan(
                cursor=cursor,
                match="api_key:*",
                count=100
            )

            for key_pattern in key_patterns:
                data = await self.redis.hgetall(key_pattern)
                if data:
                    keys.append(APIKey.from_dict(data))

            if cursor == 0:
                break

        return keys

    async def _store_api_key(self, api_key: APIKey):
        """Store API key in Redis.

        Args:
            api_key: APIKey object to store
        """
        # Store key data as hash
        await self.redis.hset(
            f"api_key:{api_key.key_id}",
            mapping=api_key.to_dict()
        )

        # Add to user's key index
        await self.redis.sadd(f"user_api_keys:{api_key.user_id}", api_key.key_id)
