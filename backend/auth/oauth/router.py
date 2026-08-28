"""Endpoints OAuth 2.0: /auth/oauth/{provider}/login y /callback."""
from __future__ import annotations

import os
from urllib.parse import quote

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse

from auth.cliente_jwt import create_token
from auth.oauth.base import OAuthProvider
from auth.oauth.discord import DiscordProvider
from auth.oauth.google import GoogleProvider
from auth.oauth.state import consume_state, create_state
from auth.registro import _create_user
from auth.roles import get_user_role
from auth.user_lookup import find_user_by_email

router = APIRouter(prefix="/oauth")

PROVIDERS: dict[str, OAuthProvider] = {
    "google": GoogleProvider(),
    "discord": DiscordProvider(),
}


def _frontend_url() -> str:
    return (os.getenv("OAUTH_FRONTEND_URL") or os.getenv("FRONTEND_URL", "http://localhost:4000")).rstrip("/")


def _default_country() -> str:
    return os.getenv("OAUTH_DEFAULT_COUNTRY", "US")


def _error_redirect(code: str) -> RedirectResponse:
    return RedirectResponse(f"{_frontend_url()}/oauth-callback?error={quote(code)}")


@router.get("/providers")
async def list_provider_status() -> dict[str, bool]:
    """Para que el frontend deshabilite botones sin adivinar credenciales."""
    return {name: p.is_configured() for name, p in PROVIDERS.items()}


@router.get("/{provider}/login")
async def oauth_login(provider: str):
    p = PROVIDERS.get(provider)
    if not p:
        raise HTTPException(404, "Proveedor no soportado")
    if not p.is_configured():
        raise HTTPException(503, "Proveedor no configurado")
    state = create_state(provider)
    return RedirectResponse(p.authorization_url(state))


@router.get("/{provider}/callback")
async def oauth_callback(provider: str, request: Request):
    p = PROVIDERS.get(provider)
    if not p:
        return _error_redirect("unknown_provider")
    if not p.is_configured():
        return _error_redirect("provider_not_configured")

    params = request.query_params
    if params.get("error"):
        # El usuario canceló el consent, o el proveedor rechazó la solicitud.
        return _error_redirect("access_denied")

    code = params.get("code")
    state = params.get("state")
    if not code or not state or not consume_state(state, provider):
        return _error_redirect("invalid_state")

    try:
        access_token = await p.exchange_code(code)
        profile = await p.fetch_profile(access_token)
    except Exception as exc:
        print(f"[oauth:{provider}] Fallo en exchange/profile: {exc}")
        return _error_redirect("oauth_failed")

    if not profile.email:
        return _error_redirect("email_missing")
    if not profile.email_verified:
        return _error_redirect("email_not_verified")

    email = profile.email.strip().lower()
    existing = await find_user_by_email(email)

    try:
        if existing:
            user_id = existing["user_id"]
            role = await get_user_role(user_id)
            token = create_token(user_id, email, role=role)
        else:
            result = await _create_user(
                email=email,
                password=None,
                display_name=profile.name,
                country_code=_default_country(),
                role="player",
                auth_provider=provider,
                provider_id=profile.provider_id,
                avatar=profile.avatar or "",
            )
            token = result.token
    except HTTPException as exc:
        print(f"[oauth:{provider}] Alta/login falló: {exc.detail}")
        return _error_redirect("account_error")
    except Exception as exc:
        print(f"[oauth:{provider}] Error inesperado: {exc}")
        return _error_redirect("account_error")

    return RedirectResponse(f"{_frontend_url()}/oauth-callback?token={quote(token)}")
