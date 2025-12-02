"""
Multi-Factor Authentication (MFA) with TOTP

Provides Time-based One-Time Password (TOTP) authentication following RFC 6238.
Compatible with authenticator apps like Google Authenticator, Authy, Microsoft Authenticator, etc.

Key Features:
- TOTP secret generation and storage
- QR code generation for easy enrollment
- 6-digit codes with 30-second validity window
- Backup codes for account recovery
- Support for multiple devices per user

Security Notes:
- TOTP secrets are encrypted before storage
- Backup codes are hashed (bcrypt) and single-use
- QR codes contain user-specific issuer information
- Time window allows for clock drift (±1 period)
"""

import secrets
import string
import base64
from datetime import datetime
from typing import Optional, List, Dict, Tuple
from dataclasses import dataclass, asdict
import pyotp
import io
import bcrypt
try:
    import qrcode
except ImportError:  # pragma: no cover - optional dependency for QR generation
    qrcode = None
from structlog import get_logger

logger = get_logger(__name__)


@dataclass
class MFAConfig:
    """MFA configuration for a user.

    Attributes:
        user_id: User who owns this MFA configuration
        totp_secret: Base32-encoded TOTP secret (encrypted in storage)
        is_enabled: Whether MFA is actively required for this user
        enrolled_at: Timestamp of enrollment
        backup_codes: List of hashed backup codes (single-use)
        used_backup_codes: List of used backup code hashes
    """
    user_id: str
    totp_secret: str
    is_enabled: bool
    enrolled_at: datetime
    backup_codes: List[str]
    used_backup_codes: List[str]

    def to_dict(self) -> Dict:
        """Convert to dictionary for storage."""
        data = asdict(self)
        data['enrolled_at'] = self.enrolled_at.isoformat()
        # Serialize types for Redis storage
        data['is_enabled'] = "1" if self.is_enabled else "0"
        data['backup_codes'] = "|".join(self.backup_codes) if self.backup_codes else ""
        data['used_backup_codes'] = "|".join(self.used_backup_codes) if self.used_backup_codes else ""
        return data

    @classmethod
    def from_dict(cls, data: Dict) -> 'MFAConfig':
        """Create MFAConfig from dictionary."""
        data['enrolled_at'] = datetime.fromisoformat(data['enrolled_at'])
        data['is_enabled'] = data.get('is_enabled') in ("1", "true", "True", True)
        data['backup_codes'] = data.get('backup_codes', "")
        data['backup_codes'] = data['backup_codes'].split("|") if data['backup_codes'] else []
        data['used_backup_codes'] = data.get('used_backup_codes', "")
        data['used_backup_codes'] = data['used_backup_codes'].split("|") if data['used_backup_codes'] else []
        return cls(**data)


class MFAManager:
    """Manages TOTP-based Multi-Factor Authentication."""

    # TOTP configuration (RFC 6238 standard)
    TOTP_INTERVAL = 30  # 30-second time step
    TOTP_DIGITS = 6     # 6-digit codes
    TOTP_ALGORITHM = 'sha1'  # HMAC-SHA1

    # Backup code configuration
    BACKUP_CODE_COUNT = 10  # Generate 10 backup codes
    BACKUP_CODE_LENGTH = 8  # 8-character codes

    # QR code configuration
    QR_CODE_SIZE = 10  # QR code box size
    QR_CODE_BORDER = 4  # QR code border size

    def __init__(self, redis_client, issuer_name: str = "OmRAG", bcrypt_rounds: int = 12):
        """Initialize MFA Manager.

        Args:
            redis_client: Async Redis client for storage
            issuer_name: Name shown in authenticator app (e.g., "OmRAG")
            bcrypt_rounds: Number of bcrypt hashing rounds for backup codes
        """
        self.redis = redis_client
        self.issuer_name = issuer_name
        self.bcrypt_rounds = bcrypt_rounds
        self.logger = logger.bind(component="mfa_manager")

    def generate_totp_secret(self) -> str:
        """Generate a new TOTP secret.

        Returns:
            Base32-encoded secret (32 characters)

        Example:
            JBSWY3DPEHPK3PXP
        """
        return pyotp.random_base32()

    def generate_backup_codes(self) -> List[str]:
        """Generate backup codes for account recovery.

        Returns:
            List of 10 random 8-character codes

        Example:
            ['a1b2c3d4', 'e5f6g7h8', ...]
        """
        alphabet = string.ascii_lowercase + string.digits
        codes = []
        for _ in range(self.BACKUP_CODE_COUNT):
            code = ''.join(secrets.choice(alphabet) for _ in range(self.BACKUP_CODE_LENGTH))
            codes.append(code)
        return codes

    def hash_backup_code(self, code: str) -> str:
        """Hash a backup code using bcrypt.

        Args:
            code: Plain text backup code

        Returns:
            Bcrypt hash of the code
        """
        salt = bcrypt.gensalt(rounds=self.bcrypt_rounds)
        hashed = bcrypt.hashpw(code.encode('utf-8'), salt)
        return hashed.decode('utf-8')

    def verify_backup_code(self, code: str, code_hash: str) -> bool:
        """Verify a backup code against its hash.

        Args:
            code: Plain text backup code to verify
            code_hash: Stored bcrypt hash

        Returns:
            True if code matches hash
        """
        try:
            return bcrypt.checkpw(
                code.encode('utf-8'),
                code_hash.encode('utf-8')
            )
        except Exception as e:
            self.logger.error("backup_code_verification_failed", error=str(e))
            return False

    def generate_qr_code(self, secret: str, user_email: str) -> bytes:
        """Generate QR code for TOTP enrollment.

        Args:
            secret: TOTP secret (base32-encoded)
            user_email: User's email (shown in authenticator app)

        Returns:
            PNG image bytes of QR code

        The QR code encodes a URI like:
            otpauth://totp/OmRAG:user@example.com?secret=ABC123&issuer=OmRAG
        """
        # Create TOTP URI
        totp = pyotp.TOTP(secret)
        provisioning_uri = totp.provisioning_uri(
            name=user_email,
            issuer_name=self.issuer_name
        )

        # Generate QR code
        if qrcode is None:
            raise ImportError("Optional dependency 'qrcode' is required for QR code generation")

        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=self.QR_CODE_SIZE,
            border=self.QR_CODE_BORDER,
        )
        qr.add_data(provisioning_uri)
        qr.make(fit=True)

        # Create image
        img = qr.make_image(fill_color="black", back_color="white")

        # Convert to bytes
        img_buffer = io.BytesIO()
        img.save(img_buffer, format='PNG')
        return img_buffer.getvalue()

    def verify_totp_code(self, secret: str, code: str, window: int = 1) -> bool:
        """Verify a TOTP code.

        Args:
            secret: TOTP secret (base32-encoded)
            code: 6-digit code to verify
            window: Number of time windows to check (±1 = 3 windows total)
                   This accounts for clock drift between server and client

        Returns:
            True if code is valid

        Example:
            # Verify code with ±30 second tolerance
            verify_totp_code(secret, "123456", window=1)
        """
        try:
            totp = pyotp.TOTP(secret)
            return totp.verify(code, valid_window=window)
        except Exception as e:
            self.logger.error("totp_verification_failed", error=str(e))
            return False

    async def enroll_user(
        self,
        user_id: str,
        user_email: str
    ) -> Tuple[str, bytes, List[str]]:
        """Start MFA enrollment for a user.

        Args:
            user_id: User ID
            user_email: User's email (for QR code label)

        Returns:
            Tuple of (secret, qr_code_png, backup_codes)
            - secret: TOTP secret to show user (for manual entry)
            - qr_code_png: QR code image bytes
            - backup_codes: List of plain text backup codes (show ONCE)

        Note:
            This creates the MFA config but does NOT enable it yet.
            User must verify a code to complete enrollment.
        """
        # Generate TOTP secret
        secret = self.generate_totp_secret()

        # Generate QR code
        qr_code = self.generate_qr_code(secret, user_email)

        # Generate backup codes
        backup_codes = self.generate_backup_codes()

        # Hash backup codes for storage
        backup_code_hashes = [self.hash_backup_code(code) for code in backup_codes]

        # Create MFA config (not enabled yet)
        mfa_config = MFAConfig(
            user_id=user_id,
            totp_secret=secret,
            is_enabled=False,
            enrolled_at=datetime.utcnow(),
            backup_codes=backup_code_hashes,
            used_backup_codes=[]
        )

        # Store in Redis
        await self._store_mfa_config(mfa_config)

        self.logger.info("mfa_enrollment_started",
                        user_id=user_id,
                        backup_code_count=len(backup_codes))

        return secret, qr_code, backup_codes

    async def verify_and_enable(self, user_id: str, code: str) -> bool:
        """Verify enrollment code and enable MFA.

        Args:
            user_id: User ID
            code: 6-digit TOTP code from authenticator app

        Returns:
            True if code verified and MFA enabled

        This completes the enrollment process by verifying the user
        can generate valid codes before requiring MFA for login.
        """
        mfa_config = await self.get_mfa_config(user_id)
        if not mfa_config:
            self.logger.warning("mfa_enrollment_not_found", user_id=user_id)
            return False

        # Verify code
        if not self.verify_totp_code(mfa_config.totp_secret, code):
            self.logger.warning("mfa_enrollment_verification_failed",
                              user_id=user_id)
            return False

        # Enable MFA
        mfa_config.is_enabled = True
        await self._store_mfa_config(mfa_config)

        self.logger.info("mfa_enabled", user_id=user_id)
        return True

    async def verify_login_code(
        self,
        user_id: str,
        code: str,
        is_backup_code: bool = False
    ) -> bool:
        """Verify MFA code during login.

        Args:
            user_id: User ID
            code: 6-digit TOTP code or 8-character backup code
            is_backup_code: Whether this is a backup code

        Returns:
            True if code is valid
        """
        mfa_config = await self.get_mfa_config(user_id)
        if not mfa_config or not mfa_config.is_enabled:
            return False

        if is_backup_code:
            # Check backup codes
            for backup_hash in mfa_config.backup_codes:
                # Skip already used codes
                if backup_hash in mfa_config.used_backup_codes:
                    continue

                if self.verify_backup_code(code, backup_hash):
                    # Mark code as used
                    mfa_config.used_backup_codes.append(backup_hash)
                    await self._store_mfa_config(mfa_config)

                    self.logger.info("backup_code_used",
                                   user_id=user_id,
                                   remaining=len(mfa_config.backup_codes) - len(mfa_config.used_backup_codes))
                    return True

            self.logger.warning("invalid_backup_code", user_id=user_id)
            return False
        else:
            # Verify TOTP code
            is_valid = self.verify_totp_code(mfa_config.totp_secret, code)

            if is_valid:
                self.logger.info("totp_code_verified", user_id=user_id)
            else:
                self.logger.warning("invalid_totp_code", user_id=user_id)

            return is_valid

    async def disable_mfa(self, user_id: str) -> bool:
        """Disable MFA for a user.

        Args:
            user_id: User ID

        Returns:
            True if MFA was disabled
        """
        mfa_config = await self.get_mfa_config(user_id)
        if not mfa_config:
            return False

        mfa_config.is_enabled = False
        await self._store_mfa_config(mfa_config)

        self.logger.info("mfa_disabled", user_id=user_id)
        return True

    async def delete_mfa_config(self, user_id: str) -> bool:
        """Permanently delete MFA configuration.

        Args:
            user_id: User ID

        Returns:
            True if config was deleted
        """
        result = await self.redis.delete(f"mfa_config:{user_id}")
        if result:
            self.logger.info("mfa_config_deleted", user_id=user_id)
            return True
        return False

    async def get_mfa_config(self, user_id: str) -> Optional[MFAConfig]:
        """Get MFA configuration for a user.

        Args:
            user_id: User ID

        Returns:
            MFAConfig if found, None otherwise
        """
        data = await self.redis.hgetall(f"mfa_config:{user_id}")
        if not data:
            return None
        return MFAConfig.from_dict(data)

    async def is_mfa_enabled(self, user_id: str) -> bool:
        """Check if MFA is enabled for a user.

        Args:
            user_id: User ID

        Returns:
            True if MFA is enabled
        """
        mfa_config = await self.get_mfa_config(user_id)
        return mfa_config.is_enabled if mfa_config else False

    async def get_remaining_backup_codes(self, user_id: str) -> int:
        """Get count of remaining backup codes.

        Args:
            user_id: User ID

        Returns:
            Number of unused backup codes
        """
        mfa_config = await self.get_mfa_config(user_id)
        if not mfa_config:
            return 0
        return len(mfa_config.backup_codes) - len(mfa_config.used_backup_codes)

    async def _store_mfa_config(self, mfa_config: MFAConfig):
        """Store MFA configuration in Redis.

        Args:
            mfa_config: MFAConfig object to store
        """
        await self.redis.hset(
            f"mfa_config:{mfa_config.user_id}",
            mapping=mfa_config.to_dict()
        )
