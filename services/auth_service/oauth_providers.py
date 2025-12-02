"""
OAuth2 Provider Abstraction

Provides a unified interface for OAuth2/OIDC authentication with multiple providers.
Supports Google OAuth2 and GitHub OAuth2 with extensible provider pattern.

Key Features:
- Abstract provider interface for consistent OAuth flow
- State parameter CSRF protection
- Token exchange and user info retrieval
- Provider-specific configuration and endpoints
"""

import secrets
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, Optional
from urllib.parse import urlencode

import asyncio
import httpx
from structlog import get_logger
from shared.utils.python import AsyncCircuitBreaker, CircuitOpenError

logger = get_logger(__name__)


@dataclass
class OAuthConfig:
    """OAuth2 provider configuration.

    Attributes:
        client_id: OAuth application client ID
        client_secret: OAuth application client secret
        redirect_uri: Callback URL for OAuth flow
        scope: Space-separated list of OAuth scopes
        authorize_url: Provider's authorization endpoint
        token_url: Provider's token exchange endpoint
        userinfo_url: Provider's user info endpoint (optional for some providers)
    """
    client_id: str
    client_secret: str
    redirect_uri: str
    scope: str
    authorize_url: str
    token_url: str
    userinfo_url: Optional[str] = None


class OAuthProvider(ABC):
    """Abstract base class for OAuth2 providers.

    Defines the contract that all OAuth providers must implement:
    1. Generate authorization URL with state parameter
    2. Exchange authorization code for access token
    3. Retrieve user information using access token
    """

    def __init__(self, config: OAuthConfig):
        """Initialize OAuth provider with configuration.

        Args:
            config: OAuth configuration containing client credentials and endpoints
        """
        self.config = config
        self.logger = logger.bind(provider=self.__class__.__name__)
        self.breaker = AsyncCircuitBreaker(
            failure_threshold=3,
            recovery_timeout=20.0,
            success_threshold=1,
            expected_exceptions=(httpx.HTTPError, httpx.RequestError),
            on_failure=self._on_breaker_failure,
        )
        self.retry_attempts = 3
        self.retry_backoff_seconds = 0.2

    def generate_state(self) -> str:
        """Generate cryptographically secure state parameter for CSRF protection.

        Returns:
            32-character random hex string
        """
        return secrets.token_hex(16)

    @abstractmethod
    def get_authorization_url(self, state: str) -> str:
        """Build authorization URL for OAuth flow.

        Args:
            state: CSRF protection token

        Returns:
            Complete authorization URL to redirect user to
        """
        pass

    @abstractmethod
    async def exchange_code_for_token(self, code: str) -> Dict[str, any]:
        """Exchange authorization code for access token.

        Args:
            code: Authorization code from OAuth callback

        Returns:
            Token response containing access_token, token_type, expires_in, etc.

        Raises:
            httpx.HTTPStatusError: If token exchange fails
        """
        pass

    @abstractmethod
    async def get_user_info(self, access_token: str) -> Dict[str, any]:
        """Retrieve user information using access token.

        Args:
            access_token: OAuth access token

        Returns:
            User profile information (provider-specific format)

        Raises:
            httpx.HTTPStatusError: If user info request fails
        """
        pass

    async def _request(self, method: str, url: str, **kwargs) -> httpx.Response:
        """Perform HTTP request with retry and circuit breaker."""

        async def do_request():
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.request(method, url, **kwargs)
                response.raise_for_status()
                return response

        last_error: Optional[Exception] = None
        for attempt in range(1, self.retry_attempts + 1):
            try:
                return await self.breaker.call(do_request)
            except CircuitOpenError:
                raise
            except Exception as exc:
                last_error = exc
                if attempt == self.retry_attempts:
                    break
                backoff = self.retry_backoff_seconds * (2 ** (attempt - 1))
                self.logger.warning(
                    "oauth_request_retry",
                    attempt=attempt,
                    max_attempts=self.retry_attempts,
                    backoff=backoff,
                    url=url,
                    method=method,
                    error=str(exc),
                )
                await asyncio.sleep(backoff)

        if last_error:
            raise last_error
        raise RuntimeError("OAuth request retries exhausted unexpectedly")

    def _on_breaker_failure(self, exc: Exception):
        self.logger.warning("oauth_breaker_failure", error=str(exc))


class GoogleOAuthProvider(OAuthProvider):
    """Google OAuth2 provider implementation.

    Implements OAuth2 flow for Google authentication using OpenID Connect.

    Configuration:
        client_id: From Google Cloud Console
        client_secret: From Google Cloud Console
        redirect_uri: Must match configured redirect URI in console
        scope: "openid email profile" recommended
        authorize_url: https://accounts.google.com/o/oauth2/v2/auth
        token_url: https://oauth2.googleapis.com/token
        userinfo_url: https://www.googleapis.com/oauth2/v2/userinfo

    User Info Response:
        {
            "id": "google_user_id",
            "email": "user@example.com",
            "verified_email": true,
            "name": "John Doe",
            "given_name": "John",
            "family_name": "Doe",
            "picture": "https://...",
            "locale": "en"
        }
    """

    def get_authorization_url(self, state: str) -> str:
        """Build Google OAuth authorization URL.

        Args:
            state: CSRF protection token

        Returns:
            Google authorization URL with required parameters
        """
        params = {
            "client_id": self.config.client_id,
            "redirect_uri": self.config.redirect_uri,
            "response_type": "code",
            "scope": self.config.scope,
            "state": state,
            "access_type": "online",  # Don't need refresh token for sign-in
            "prompt": "select_account",  # Allow account selection
        }
        url = f"{self.config.authorize_url}?{urlencode(params)}"
        self.logger.info("generated_authorization_url", state=state)
        return url

    async def exchange_code_for_token(self, code: str) -> Dict[str, any]:
        """Exchange authorization code for Google access token.

        Args:
            code: Authorization code from callback

        Returns:
            {
                "access_token": "...",
                "token_type": "Bearer",
                "expires_in": 3599,
                "scope": "...",
                "id_token": "..."  # JWT with user info
            }

        Raises:
            httpx.HTTPStatusError: If token exchange fails
        """
        data = {
            "code": code,
            "client_id": self.config.client_id,
            "client_secret": self.config.client_secret,
            "redirect_uri": self.config.redirect_uri,
            "grant_type": "authorization_code",
        }

        self.logger.info("exchanging_code_for_token")
        response = await self._request(
            "POST",
            self.config.token_url,
            data=data,
            headers={"Accept": "application/json"},
        )
        token_data = response.json()
        self.logger.info("token_exchange_successful", expires_in=token_data.get("expires_in"))
        return token_data

    async def get_user_info(self, access_token: str) -> Dict[str, any]:
        """Retrieve Google user profile information.

        Args:
            access_token: Google OAuth access token

        Returns:
            User profile with id, email, name, picture, etc.

        Raises:
            httpx.HTTPStatusError: If user info request fails
        """
        self.logger.info("fetching_user_info")
        response = await self._request(
            "GET",
            self.config.userinfo_url,
            headers={"Authorization": f"Bearer {access_token}"},
        )
        user_info = response.json()
        self.logger.info(
            "user_info_retrieved",
            email=user_info.get("email"),
            verified=user_info.get("verified_email"),
        )
        return user_info


class GitHubOAuthProvider(OAuthProvider):
    """GitHub OAuth2 provider implementation.

    Implements OAuth2 flow for GitHub authentication.

    Configuration:
        client_id: From GitHub OAuth App settings
        client_secret: From GitHub OAuth App settings
        redirect_uri: Must match configured callback URL
        scope: "user:email" recommended
        authorize_url: https://github.com/login/oauth/authorize
        token_url: https://github.com/login/oauth/access_token
        userinfo_url: https://api.github.com/user

    User Info Response:
        {
            "login": "username",
            "id": 12345,
            "email": "user@example.com",
            "name": "John Doe",
            "avatar_url": "https://...",
            "bio": "...",
            "location": "..."
        }

    Note: GitHub requires separate API call to get email if not public.
    """

    def get_authorization_url(self, state: str) -> str:
        """Build GitHub OAuth authorization URL.

        Args:
            state: CSRF protection token

        Returns:
            GitHub authorization URL with required parameters
        """
        params = {
            "client_id": self.config.client_id,
            "redirect_uri": self.config.redirect_uri,
            "scope": self.config.scope,
            "state": state,
            "allow_signup": "true",  # Allow new account creation
        }
        url = f"{self.config.authorize_url}?{urlencode(params)}"
        self.logger.info("generated_authorization_url", state=state)
        return url

    async def exchange_code_for_token(self, code: str) -> Dict[str, any]:
        """Exchange authorization code for GitHub access token.

        Args:
            code: Authorization code from callback

        Returns:
            {
                "access_token": "...",
                "token_type": "bearer",
                "scope": "user:email"
            }

        Raises:
            httpx.HTTPStatusError: If token exchange fails
        """
        data = {
            "code": code,
            "client_id": self.config.client_id,
            "client_secret": self.config.client_secret,
            "redirect_uri": self.config.redirect_uri,
        }

        self.logger.info("exchanging_code_for_token")
        response = await self._request(
            "POST",
            self.config.token_url,
            data=data,
            headers={"Accept": "application/json"},  # GitHub defaults to form-encoded
        )
        token_data = response.json()
        self.logger.info("token_exchange_successful", scope=token_data.get("scope"))
        return token_data

    async def get_user_info(self, access_token: str) -> Dict[str, any]:
        """Retrieve GitHub user profile information.

        Args:
            access_token: GitHub OAuth access token

        Returns:
            User profile with login, id, email, name, avatar_url, etc.

        Raises:
            httpx.HTTPStatusError: If user info request fails
        """
        self.logger.info("fetching_user_info")

        # Get basic user info
        response = await self._request(
            "GET",
            self.config.userinfo_url,
            headers={
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/vnd.github.v3+json",
            },
        )
        user_info = response.json()

        # GitHub may not include email in user info if not public
        # Fetch emails separately if needed
        if not user_info.get("email"):
            self.logger.info("fetching_user_emails")
            email_response = await self._request(
                "GET",
                "https://api.github.com/user/emails",
                headers={
                    "Authorization": f"Bearer {access_token}",
                    "Accept": "application/vnd.github.v3+json",
                },
            )
            emails = email_response.json()

            # Find primary verified email
            primary_email = next(
                (e["email"] for e in emails if e.get("primary") and e.get("verified")),
                None
            )
            if primary_email:
                user_info["email"] = primary_email
                user_info["verified_email"] = True

        self.logger.info(
            "user_info_retrieved",
            login=user_info.get("login"),
            email=user_info.get("email"),
        )
        return user_info


# Provider registry for easy instantiation
OAUTH_PROVIDERS = {
    "google": GoogleOAuthProvider,
    "github": GitHubOAuthProvider,
}


def create_oauth_provider(provider_name: str, config: OAuthConfig) -> OAuthProvider:
    """Factory function to create OAuth provider instances.

    Args:
        provider_name: Provider identifier ("google" or "github")
        config: OAuth configuration for the provider

    Returns:
        Initialized OAuth provider instance

    Raises:
        ValueError: If provider_name is not supported

    Example:
        config = OAuthConfig(
            client_id="...",
            client_secret="...",
            redirect_uri="http://localhost:8000/auth/callback/google",
            scope="openid email profile",
            authorize_url="https://accounts.google.com/o/oauth2/v2/auth",
            token_url="https://oauth2.googleapis.com/token",
            userinfo_url="https://www.googleapis.com/oauth2/v2/userinfo",
        )
        provider = create_oauth_provider("google", config)
    """
    provider_class = OAUTH_PROVIDERS.get(provider_name.lower())
    if not provider_class:
        raise ValueError(
            f"Unknown OAuth provider: {provider_name}. "
            f"Supported providers: {', '.join(OAUTH_PROVIDERS.keys())}"
        )

    logger.info("creating_oauth_provider", provider=provider_name)
    return provider_class(config)
