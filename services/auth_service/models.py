"""
Data models for Auth Service.

Defines user models, token models, and authentication schemas.
"""
from datetime import datetime, timezone
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator, ValidationInfo
import re

class UserCreate(BaseModel):
    """User registration schema."""

    username: str = Field(..., min_length=3, max_length=50)
    email: str
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = Field(None, max_length=100)

    @field_validator('username')
    def validate_username(cls, v):
        """Validate username contains only alphanumeric and underscore."""
        if not re.match(r'^[a-zA-Z0-9_]+$', v):
            raise ValueError('Username must contain only letters, numbers, and underscores')
        return v

    @field_validator('email')
    def validate_email(cls, v: str):
        """Validate basic email format without requiring email-validator."""
        if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', v):
            raise ValueError('Invalid email address')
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

    model_config = {
        "from_attributes": True,
    }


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
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_login: Optional[datetime] = None

    model_config = {
        "from_attributes": True,
    }


class TokenPair(BaseModel):
    """Access and refresh token pair."""

    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    expires_in: int  # seconds


class TokenPayload(BaseModel):
    """JWT token payload."""

    sub: str  # subject (user_id or service_name)
    username: Optional[str] = None  # Only for user tokens
    roles: Optional[List[str]] = None  # Only for user tokens
    exp: int  # expiration timestamp
    iat: int  # issued at timestamp
    jti: str  # JWT ID (unique token identifier)
    token_type: str  # "access", "refresh", or "service"


class TokenRefresh(BaseModel):
    """Refresh token request."""

    refresh_token: str


class PasswordChange(BaseModel):
    """Password change request."""

    current_password: str
    new_password: str = Field(..., min_length=8)


class PasswordReset(BaseModel):
    """Password reset request."""

    email: str

    @field_validator('email')
    def validate_email(cls, v: str):
        if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', v):
            raise ValueError('Invalid email address')
        return v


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


class APIKeyCreate(BaseModel):
    """API key creation request."""

    name: str = Field(..., min_length=1, max_length=100, description="Human-readable name for the API key")
    scopes: List[str] = Field(default=["read"], description="Permission scopes for the key")
    expires_in_days: Optional[int] = Field(None, gt=0, le=365, description="Expiration in days (max 365)")

    @field_validator('name')
    def validate_name(cls, v):
        """Validate name is not just whitespace."""
        if not v.strip():
            raise ValueError('Name cannot be empty or whitespace')
        return v.strip()


class APIKeyResponse(BaseModel):
    """API key response (created key with plain text shown ONCE)."""

    key_id: str
    name: str
    api_key: str  # Plain text key - shown ONLY on creation
    scopes: List[str]
    created_at: datetime
    expires_at: Optional[datetime]

    model_config = {
        "from_attributes": True,
    }


class APIKeyInfo(BaseModel):
    """API key information (without plain text key)."""

    key_id: str
    name: str
    scopes: List[str]
    created_at: datetime
    last_used_at: Optional[datetime]
    expires_at: Optional[datetime]
    is_active: bool

    model_config = {
        "from_attributes": True,
    }


class MFAEnrollRequest(BaseModel):
    """Request to start MFA enrollment."""
    pass  # No fields needed - uses authenticated user


class MFAEnrollResponse(BaseModel):
    """Response with MFA enrollment details."""

    secret: str = Field(..., description="TOTP secret (for manual entry)")
    qr_code: str = Field(..., description="Base64-encoded QR code PNG")
    backup_codes: List[str] = Field(..., description="10 backup codes (save these!)")

    model_config = {
        "from_attributes": True,
    }


class MFAVerifyEnrollment(BaseModel):
    """Verify MFA enrollment with TOTP code."""

    code: str = Field(..., min_length=6, max_length=6, description="6-digit TOTP code")

    @field_validator('code')
    def validate_code(cls, v):
        """Validate code is 6 digits."""
        if not v.isdigit():
            raise ValueError('Code must be 6 digits')
        return v


class MFAVerifyLogin(BaseModel):
    """Verify MFA code during login."""

    code: str = Field(..., description="6-digit TOTP code or 8-character backup code")
    is_backup_code: bool = Field(default=False, description="Whether this is a backup code")

    @field_validator('code')
    def validate_code(cls, v, info: ValidationInfo):
        """Validate code format."""
        data = info.data or {}
        is_backup = bool(data.get('is_backup_code', False))
        if is_backup:
            # Backup codes are 8 characters (alphanumeric)
            if len(v) != 8 or not v.isalnum():
                raise ValueError('Backup code must be 8 alphanumeric characters')
        else:
            # TOTP codes are 6 digits
            if len(v) != 6 or not v.isdigit():
                raise ValueError('TOTP code must be 6 digits')
        return v


class MFAStatus(BaseModel):
    """MFA status for a user."""

    is_enabled: bool
    enrolled_at: Optional[datetime]
    remaining_backup_codes: int

    model_config = {
        "from_attributes": True,
    }
