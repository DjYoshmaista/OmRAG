"""
Data models for Auth Service.

Defines user models, token models, and authentication schemas.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr, validator
import re


class UserCreate(BaseModel):
    """User registration schema."""

    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = Field(None, max_length=100)

    @validator('username')
    def validate_username(cls, v):
        """Validate username contains only alphanumeric and underscore."""
        if not re.match(r'^[a-zA-Z0-9_]+$', v):
            raise ValueError('Username must contain only letters, numbers, and underscores')
        return v


class UserLogin(BaseModel):
    """User login schema."""

    username: str
    password: str


class UserResponse(BaseModel):
    """User response schema (no password)."""

    user_id: str
    username: str
    email: str
    full_name: Optional[str]
    roles: List[str]
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime]

    class Config:
        from_attributes = True


class User(BaseModel):
    """Complete user model (internal use)."""

    user_id: str
    username: str
    email: str
    password_hash: str
    full_name: Optional[str] = None
    roles: List[str] = Field(default_factory=lambda: ["user"])
    is_active: bool = True
    is_superuser: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True


class TokenPair(BaseModel):
    """Access and refresh token pair."""

    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    expires_in: int  # seconds


class TokenPayload(BaseModel):
    """JWT token payload."""

    sub: str  # subject (user_id)
    username: str
    roles: List[str]
    exp: int  # expiration timestamp
    iat: int  # issued at timestamp
    jti: str  # JWT ID (unique token identifier)
    token_type: str  # "access" or "refresh"


class TokenRefresh(BaseModel):
    """Refresh token request."""

    refresh_token: str


class PasswordChange(BaseModel):
    """Password change request."""

    current_password: str
    new_password: str = Field(..., min_length=8)


class PasswordReset(BaseModel):
    """Password reset request."""

    email: EmailStr


class PasswordResetConfirm(BaseModel):
    """Password reset confirmation."""

    reset_token: str
    new_password: str = Field(..., min_length=8)


class RoleAssignment(BaseModel):
    """Role assignment/removal."""

    user_id: str
    roles: List[str]


class AuthError(BaseModel):
    """Authentication error response."""

    error: str
    detail: Optional[str] = None
    error_code: Optional[str] = None


class ServiceAuthRequest(BaseModel):
    """Service-to-service authentication request."""

    service_name: str
    service_secret: str


class ServiceAuthToken(BaseModel):
    """Service-to-service authentication token."""

    service_token: str
    token_type: str = "service"
    expires_in: int
