"""Discord OAuth 2.0 — Authorization Code flow."""
from __future__ import annotations

import os
from urllib.parse import urlencode

import httpx

from auth.oauth.base import OAuthProfile, OAuthProvider

AUTHORIZATION_URI = "https://discord.com/api/oauth2/authorize"
TOKEN_URI = "https://discord.com/api/oauth2/token"
USERINFO_URI = "https://discord.com/api/users/@me"
SCOPES = "identify email"


class DiscordProvider(OAuthProvider):
    name = "discord"

    @property
    def client_id(self) -> str:
        return os.getenv("DISCORD_CLIENT_ID", "")

    @property
    def client_secret(self) -> str:
        return os.getenv("DISCORD_CLIENT_SECRET", "")

    @property
    def redirect_uri(self) -> str:
        return os.getenv("DISCORD_REDIRECT_URI", "")

    def is_configured(self) -> bool:
        return bool(self.client_id and self.client_secret and self.redirect_uri)

    def authorization_url(self, state: str) -> str:
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "scope": SCOPES,
            "state": state,
            "prompt": "consent",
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
            raise RuntimeError(f"Discord no devolvió access_token: {data}")
        return access_token

    async def fetch_profile(self, access_token: str) -> OAuthProfile:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                USERINFO_URI,
                headers={"Authorization": f"Bearer {access_token}"},
            )
            resp.raise_for_status()
            data = resp.json()

        avatar_hash = data.get("avatar")
        user_id = str(data.get("id") or "")
        avatar_url = (
            f"https://cdn.discordapp.com/avatars/{user_id}/{avatar_hash}.png"
            if avatar_hash and user_id else None
        )
        name = data.get("global_name") or data.get("username")

        return OAuthProfile(
            provider_id=user_id,
            email=data.get("email"),
            email_verified=bool(data.get("verified", False)),
            name=name,
            avatar=avatar_url,
        )
