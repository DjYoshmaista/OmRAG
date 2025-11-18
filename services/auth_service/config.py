"""
Configuration for Auth Service.

Handles user authentication, JWT token generation, and authorization.
"""

from pydantic import Field
from pydantic_settings import BaseSettings
from typing import Optional


class JWTConfig(BaseSettings):
    """JWT token configuration."""

    secret_key: str = Field(
        default="CHANGE_THIS_IN_PRODUCTION_USE_STRONG_SECRET",
        description="Secret key for JWT signing (MUST be changed in production)"
    )
    algorithm: str = Field(
        default="HS256",
        description="JWT signing algorithm"
    )
    access_token_expire_minutes: int = Field(
        default=30,
        description="Access token expiration time in minutes"
    )
    refresh_token_expire_days: int = Field(
        default=7,
        description="Refresh token expiration time in days"
    )

    class Config:
        env_prefix = "AUTH_JWT__"


class RedisConfig(BaseSettings):
    """Redis configuration for token blacklist and session management."""

    host: str = Field(default="localhost", description="Redis host")
    port: int = Field(default=6379, description="Redis port")
    db: int = Field(default=1, description="Redis database number (use 1 for auth)")
    password: Optional[str] = Field(default=None, description="Redis password")

    class Config:
        env_prefix = "AUTH_REDIS__"


class PasswordConfig(BaseSettings):
    """Password hashing and validation configuration."""

    min_length: int = Field(default=8, description="Minimum password length")
    require_uppercase: bool = Field(default=True, description="Require uppercase letter")
    require_lowercase: bool = Field(default=True, description="Require lowercase letter")
    require_digit: bool = Field(default=True, description="Require digit")
    require_special: bool = Field(default=True, description="Require special character")
    bcrypt_rounds: int = Field(default=12, description="Bcrypt hashing rounds")

    class Config:
        env_prefix = "AUTH_PASSWORD__"


class RateLimitConfig(BaseSettings):
    """Rate limiting configuration for auth endpoints."""

    enabled: bool = Field(default=True, description="Enable rate limiting")
    login_attempts_per_minute: int = Field(
        default=5,
        description="Max login attempts per minute per IP"
    )
    registration_per_hour: int = Field(
        default=3,
        description="Max registrations per hour per IP"
    )

    class Config:
        env_prefix = "AUTH_RATE_LIMIT__"


class AuthServiceConfig(BaseSettings):
    """Main Auth Service configuration."""

    host: str = Field(default="0.0.0.0", description="Service host")
    port: int = Field(default=8013, description="Service port")
    log_level: str = Field(default="INFO", description="Logging level")

    # Sub-configurations
    jwt: JWTConfig = Field(default_factory=JWTConfig)
    redis: RedisConfig = Field(default_factory=RedisConfig)
    password: PasswordConfig = Field(default_factory=PasswordConfig)
    rate_limit: RateLimitConfig = Field(default_factory=RateLimitConfig)

    # Features
    enable_registration: bool = Field(
        default=True,
        description="Allow user self-registration"
    )
    enable_refresh_tokens: bool = Field(
        default=True,
        description="Enable refresh token functionality"
    )
    enable_password_reset: bool = Field(
        default=False,
        description="Enable password reset (requires email service)"
    )

    class Config:
        env_prefix = "AUTH_"


def get_config() -> AuthServiceConfig:
    """Get Auth Service configuration."""
    return AuthServiceConfig()
