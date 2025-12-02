"""
Password hashing and validation utilities.

Uses bcrypt for secure password hashing.
"""

import bcrypt
import re
from typing import Tuple
try:
    from services.auth_service.config import PasswordConfig
except ModuleNotFoundError:
    import os, sys
    sys.path.append(os.path.dirname(__file__))
    from config import PasswordConfig  # type: ignore


class PasswordManager:
    """Manages password hashing and validation."""

    def __init__(self, config: PasswordConfig):
        """
        Initialize password manager.

        Args:
            config: Password configuration
        """
        self.config = config

    def hash_password(self, password: str) -> str:
        """
        Hash a password using bcrypt.

        Args:
            password: Plain text password

        Returns:
            Hashed password
        """
        salt = bcrypt.gensalt(rounds=self.config.bcrypt_rounds)
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')

    def verify_password(self, password: str, password_hash: str) -> bool:
        """
        Verify a password against a hash.

        Args:
            password: Plain text password
            password_hash: Hashed password

        Returns:
            True if password matches hash
        """
        try:
            return bcrypt.checkpw(
                password.encode('utf-8'),
                password_hash.encode('utf-8')
            )
        except Exception:
            return False

    def validate_password_strength(self, password: str) -> Tuple[bool, str]:
        """
        Validate password meets strength requirements.

        Args:
            password: Password to validate

        Returns:
            Tuple of (is_valid, error_message)
        """
        if len(password) < self.config.min_length:
            return False, f"Password must be at least {self.config.min_length} characters"

        if self.config.require_uppercase and not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter"

        if self.config.require_lowercase and not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter"

        if self.config.require_digit and not re.search(r'\d', password):
            return False, "Password must contain at least one digit"

        if self.config.require_special and not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            return False, "Password must contain at least one special character"

        return True, ""

    def generate_secure_password(self, length: int = 16) -> str:
        """
        Generate a secure random password.

        Args:
            length: Password length

        Returns:
            Random password meeting strength requirements
        """
        import secrets
        import string

        # Ensure we have at least one of each required character type
        chars = []

        if self.config.require_uppercase:
            chars.append(secrets.choice(string.ascii_uppercase))
        if self.config.require_lowercase:
            chars.append(secrets.choice(string.ascii_lowercase))
        if self.config.require_digit:
            chars.append(secrets.choice(string.digits))
        if self.config.require_special:
            chars.append(secrets.choice('!@#$%^&*(),.?":{}|<>'))

        # Fill the rest with random characters
        alphabet = string.ascii_letters + string.digits + '!@#$%^&*(),.?":{}|<>'
        chars.extend(secrets.choice(alphabet) for _ in range(length - len(chars)))

        # Shuffle to avoid predictable pattern
        import random
        random.shuffle(chars)

        return ''.join(chars)

    def generate_random_password(self, length: int = 16) -> str:
        """
        Alias for generate_secure_password for OAuth user creation.

        Args:
            length: Password length

        Returns:
            Random password meeting strength requirements
        """
        return self.generate_secure_password(length)
