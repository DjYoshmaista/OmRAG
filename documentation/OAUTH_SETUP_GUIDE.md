# OAuth Setup Guide

Configures Google and GitHub OAuth for the Auth Service (`services/auth_service`, port 8013).

## Prerequisites
- Auth Service running (Docker Compose or `python main.py`)
- Redis reachable at the configured host/DB
- Publicly accessible callback URL for production (use `localhost` for local testing)

## Callback URLs
Use the API routes implemented by the service:
- Google: `http://localhost:8013/api/v1/auth/oauth/callback/google`
- GitHub: `http://localhost:8013/api/v1/auth/oauth/callback/github`

If running behind the API Gateway or a different host, replace `localhost:8013` with the external URL.

## Environment Variables
Set these before starting the Auth Service (example for `.env`):

```bash
# Enable providers
AUTH_OAUTH__GOOGLE_ENABLED=true
AUTH_OAUTH__GITHUB_ENABLED=true

# Google
AUTH_OAUTH__GOOGLE_CLIENT_ID=your-google-client-id
AUTH_OAUTH__GOOGLE_CLIENT_SECRET=your-google-client-secret
AUTH_OAUTH__GOOGLE_REDIRECT_URI=http://localhost:8013/api/v1/auth/oauth/callback/google
AUTH_OAUTH__GOOGLE_SCOPE="openid email profile"

# GitHub
AUTH_OAUTH__GITHUB_CLIENT_ID=your-github-client-id
AUTH_OAUTH__GITHUB_CLIENT_SECRET=your-github-client-secret
AUTH_OAUTH__GITHUB_REDIRECT_URI=http://localhost:8013/api/v1/auth/oauth/callback/github
AUTH_OAUTH__GITHUB_SCOPE="user:email"
```

## Provider Registration

### Google
1) Go to https://console.cloud.google.com/apis/credentials  
2) Create an OAuth 2.0 Client ID (Web application).  
3) Set Authorized redirect URI to the Google callback above.  
4) Copy the Client ID/Secret into the environment variables.

### GitHub
1) Go to https://github.com/settings/developers → “New OAuth App”.  
2) Homepage URL: your auth host (e.g., `http://localhost:8013`).  
3) Authorization callback URL: GitHub callback above.  
4) Copy the Client ID/Secret into the environment variables.

## Local Test Flow
1) Start the Auth Service with the env vars set.  
2) Initiate login: `curl -I http://localhost:8013/api/v1/auth/oauth/google` (or `/github`) and follow the redirect in a browser.  
3) After consent, the callback returns JWT access/refresh tokens and the created/linked user record.  
4) Use the access token with downstream services (`Authorization: Bearer <token>`).

## Troubleshooting
- 400 “provider not configured”: ensure `AUTH_OAUTH__{PROVIDER}_ENABLED=true` and client credentials are set.  
- 400 “Invalid state parameter”: Redis must be reachable; state keys are stored as `oauth_state:{state}`.  
- Callback returns 500: verify redirect URI matches exactly what is registered with the provider.  
- Tokens missing email: ensure scopes include email (`openid email profile` for Google, `user:email` for GitHub).
