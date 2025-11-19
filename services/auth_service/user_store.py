"""
User storage and management using Redis.

Stores user data in Redis with serialization.
"""

import json
import uuid
from datetime import datetime
from typing import Optional, List, Dict
from models import User, UserCreate, UserResponse
from .password import PasswordManager
import redis.asyncio as redis


class UserStore:
    """Manages user storage in Redis."""

    def __init__(self, redis_client, password_manager: PasswordManager):
        """
        Initialize user store.

        Args:
            redis_client: Redis client instance
            password_manager: Password manager for hashing
        """
        self.redis = redis_client
        self.password_manager = password_manager

    def _user_key(self, user_id: str) -> str:
        """Get Redis key for user by ID."""
        return f"user:{user_id}"

    def _username_key(self, username: str) -> str:
        """Get Redis key for username mapping."""
        return f"username:{username}"

    def _email_key(self, email: str) -> str:
        """Get Redis key for email mapping."""
        return f"email:{email}"

    def _serialize_user(self, user: User) -> str:
        """Serialize user to JSON."""
        user_dict = user.model_dump()
        # Convert datetime objects to ISO format
        user_dict['created_at'] = user.created_at.isoformat()
        user_dict['updated_at'] = user.updated_at.isoformat()
        if user.last_login:
            user_dict['last_login'] = user.last_login.isoformat()
        return json.dumps(user_dict)

    def _deserialize_user(self, data: str) -> User:
        """Deserialize user from JSON."""
        user_dict = json.loads(data)
        # Convert ISO format back to datetime
        user_dict['created_at'] = datetime.fromisoformat(user_dict['created_at'])
        user_dict['updated_at'] = datetime.fromisoformat(user_dict['updated_at'])
        if user_dict.get('last_login'):
            user_dict['last_login'] = datetime.fromisoformat(user_dict['last_login'])
        return User(**user_dict)

    async def create_user(self, user_create: UserCreate) -> Optional[User]:
        """
        Create a new user.

        Args:
            user_create: User creation data

        Returns:
            Created user or None if username/email exists
        """
        # Check if username exists
        if await self.redis.exists(self._username_key(user_create.username)):
            return None

        # Check if email exists
        if await self.redis.exists(self._email_key(user_create.email)):
            return None

        # Validate password strength
        is_valid, error_msg = self.password_manager.validate_password_strength(
            user_create.password
        )
        if not is_valid:
            raise ValueError(error_msg)

        # Hash password
        password_hash = self.password_manager.hash_password(user_create.password)

        # Create user object
        user_id = str(uuid.uuid4())
        user = User(
            user_id=user_id,
            username=user_create.username,
            email=user_create.email,
            password_hash=password_hash,
            full_name=user_create.full_name,
            roles=["user"],
            is_active=True,
            is_superuser=False
        )

        # Store in Redis with pipeline for atomicity
        pipeline = self.redis.pipeline()
        pipeline.set(self._user_key(user_id), self._serialize_user(user))
        pipeline.set(self._username_key(user_create.username), user_id)
        pipeline.set(self._email_key(user_create.email), user_id)
        pipeline.sadd("users:all", user_id)
        await pipeline.execute()

        return user

    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """
        Get user by ID.

        Args:
            user_id: User ID

        Returns:
            User or None if not found
        """
        data = await self.redis.get(self._user_key(user_id))
        if not data:
            return None

        return self._deserialize_user(data)

    async def get_user_by_username(self, username: str) -> Optional[User]:
        """
        Get user by username.

        Args:
            username: Username

        Returns:
            User or None if not found
        """
        user_id = await self.redis.get(self._username_key(username))
        if not user_id:
            return None

        return await self.get_user_by_id(user_id)

    async def get_user_by_email(self, email: str) -> Optional[User]:
        """
        Get user by email.

        Args:
            email: Email address

        Returns:
            User or None if not found
        """
        user_id = await self.redis.get(self._email_key(email))
        if not user_id:
            return None

        return await self.get_user_by_id(user_id)

    async def update_user(self, user: User) -> bool:
        """
        Update user data.

        Args:
            user: Updated user object

        Returns:
            True if successful
        """
        user.updated_at = datetime.utcnow()
        await self.redis.set(self._user_key(user.user_id), self._serialize_user(user))
        return True

    async def delete_user(self, user_id: str) -> bool:
        """
        Delete a user.

        Args:
            user_id: User ID

        Returns:
            True if successful
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            return False

        pipeline = self.redis.pipeline()
        pipeline.delete(self._user_key(user_id))
        pipeline.delete(self._username_key(user.username))
        pipeline.delete(self._email_key(user.email))
        pipeline.srem("users:all", user_id)
        await pipeline.execute()

        return True

    async def update_last_login(self, user_id: str) -> bool:
        """
        Update user's last login timestamp.

        Args:
            user_id: User ID

        Returns:
            True if successful
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            return False

        user.last_login = datetime.utcnow()
        return await self.update_user(user)

    async def change_password(
        self,
        user_id: str,
        current_password: str,
        new_password: str
    ) -> bool:
        """
        Change user password.

        Args:
            user_id: User ID
            current_password: Current password
            new_password: New password

        Returns:
            True if successful
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            return False

        # Verify current password
        if not self.password_manager.verify_password(current_password, user.password_hash):
            return False

        # Validate new password strength
        is_valid, error_msg = self.password_manager.validate_password_strength(new_password)
        if not is_valid:
            raise ValueError(error_msg)

        # Hash and update password
        user.password_hash = self.password_manager.hash_password(new_password)
        return await self.update_user(user)

    async def assign_roles(self, user_id: str, roles: List[str]) -> bool:
        """
        Assign roles to a user.

        Args:
            user_id: User ID
            roles: List of roles

        Returns:
            True if successful
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            return False

        user.roles = roles
        return await self.update_user(user)

    async def list_users(self, limit: int = 100, offset: int = 0) -> List[UserResponse]:
        """
        List all users.

        Args:
            limit: Maximum number of users to return
            offset: Offset for pagination

        Returns:
            List of users
        """
        all_user_ids = await self.redis.smembers("users:all")
        user_ids = list(all_user_ids)[offset:offset + limit]

        users = []
        for user_id in user_ids:
            user = await self.get_user_by_id(user_id)
            if user:
                users.append(UserResponse(
                    user_id=user.user_id,
                    username=user.username,
                    email=user.email,
                    full_name=user.full_name,
                    roles=user.roles,
                    is_active=user.is_active,
                    created_at=user.created_at,
                    last_login=user.last_login
                ))

        return users

    async def get_user_count(self) -> int:
        """
        Get total number of users.

        Returns:
            User count
        """
        return await self.redis.scard("users:all")

    def to_user_response(self, user: User) -> UserResponse:
        """
        Convert User to UserResponse (without password hash).

        Args:
            user: User object

        Returns:
            UserResponse object
        """
        return UserResponse(
            user_id=user.user_id,
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            roles=user.roles,
            is_active=user.is_active,
            created_at=user.created_at.isoformat(),
            last_login=user.last_login.isoformat() if user.last_login else None
        )
