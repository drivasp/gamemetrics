"""Google OAuth 2.0 — Authorization Code flow."""
from __future__ import annotations

import os
from urllib.parse import urlencode

import httpx

from auth.oauth.base import OAuthProfile, OAuthProvider

AUTHORIZATION_URI = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URI = "https://oauth2.googleapis.com/token"
USERINFO_URI = "https://www.googleapis.com/oauth2/v3/userinfo"
SCOPES = "openid email profile"


class GoogleProvider(OAuthProvider):
    name = "google"

    @property
    def client_id(self) -> str:
        return os.getenv("GOOGLE_CLIENT_ID", "")

    @property
    def client_secret(self) -> str:
        return os.getenv("GOOGLE_CLIENT_SECRET", "")

    @property
    def redirect_uri(self) -> str:
        return os.getenv("GOOGLE_REDIRECT_URI", "")

    def is_configured(self) -> bool:
        return bool(self.client_id and self.client_secret and self.redirect_uri)

    def authorization_url(self, state: str) -> str:
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "scope": SCOPES,
            "state": state,
            "access_type": "online",
            "prompt": "select_account",
        }
        return f"{AUTHORIZATION_URI}?{urlencode(params)}"

    async def exchange_code(self, code: str) -> str:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(TOKEN_URI, data={
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "code": code,
                "grant_type": "authorization_code",
                "redirect_uri": self.redirect_uri,
            })
            resp.raise_for_status()
            data = resp.json()
        access_token = data.get("access_token")
        if not access_token:
            raise RuntimeError(f"Google no devolvió access_token: {data}")
        return access_token

    async def fetch_profile(self, access_token: str) -> OAuthProfile:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                USERINFO_URI,
                headers={"Authorization": f"Bearer {access_token}"},
            )
            resp.raise_for_status()
            data = resp.json()
        return OAuthProfile(
            provider_id=str(data.get("sub") or ""),
            email=data.get("email"),
            email_verified=bool(data.get("email_verified", False)),
            name=data.get("name"),
            avatar=data.get("picture"),
        )
