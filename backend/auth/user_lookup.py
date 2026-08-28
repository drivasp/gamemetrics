"""Lookups de usuario compartidos por OAuth y recuperación de contraseña.

No toca auth/login.py (flujo crítico existente) — construye sus propias
consultas, mezclando Pinot con user_cache para cubrir lag/caídas, igual que
hace login.py.
"""
from __future__ import annotations

from typing import Any

from auth import user_cache
from shared.cliente_pinot import pinot_query, PinotUnavailableError

_COLUMNS = (
    "user_id, email, password_hash, display_name, bio, avatar, created_at, "
    "auth_provider, provider_id"
)


def _esc(s: str) -> str:
    return s.replace("'", "''").replace("\\", "\\\\")


def _row_to_dict(row: tuple) -> dict[str, Any]:
    (user_id, email, password_hash, display_name, bio, avatar, created_at,
     auth_provider, provider_id) = row[:9]
    return {
        "user_id": user_id,
        "email": email,
        "password_hash": password_hash,
        "display_name": display_name or "",
        "bio": bio or "",
        "avatar": avatar or "",
        "created_at": int(created_at or 0),
        "auth_provider": auth_provider or "email",
        "provider_id": provider_id or "",
    }


def _cache_row_to_dict(cached: dict[str, Any]) -> dict[str, Any]:
    return {
        "user_id": cached["user_id"],
        "email": cached["email"],
        "password_hash": cached["password_hash"],
        "display_name": cached.get("display_name") or "",
        "bio": cached.get("bio") or "",
        "avatar": cached.get("avatar") or "",
        "created_at": int(cached.get("created_at") or 0),
        "auth_provider": cached.get("auth_provider") or "email",
        "provider_id": cached.get("provider_id") or "",
    }


async def find_user_by_email(email: str) -> dict[str, Any] | None:
    """Newest non-deleted user matching email, merging Pinot + cache."""
    email_q = (email or "").strip().lower()
    if not email_q:
        return None

    rows: list = []
    try:
        rows = await pinot_query(
            f"SELECT {_COLUMNS} FROM fact_users WHERE lower(email) = '{_esc(email_q)}' "
            f"AND deleted = FALSE ORDER BY created_at DESC LIMIT 20",
            raise_on_error=True,
        )
    except PinotUnavailableError:
        rows = []

    by_id: dict[str, dict[str, Any]] = {}
    for row in rows or []:
        d = _row_to_dict(tuple(row))
        by_id[str(d["user_id"])] = d

    cached = user_cache.get_by_email(email_q)
    if cached:
        d = _cache_row_to_dict(cached)
        by_id[str(d["user_id"])] = d

    if not by_id:
        return None
    return sorted(by_id.values(), key=lambda r: r["created_at"], reverse=True)[0]


async def find_user_by_id(user_id: str) -> dict[str, Any] | None:
    rows: list = []
    try:
        rows = await pinot_query(
            f"SELECT {_COLUMNS} FROM fact_users WHERE user_id = '{_esc(user_id)}' "
            f"AND deleted = FALSE LIMIT 1",
            raise_on_error=True,
        )
    except PinotUnavailableError:
        rows = []

    if rows:
        return _row_to_dict(tuple(rows[0]))

    cached = user_cache.get_by_id(user_id)
    if cached:
        return _cache_row_to_dict(cached)
    return None


async def find_user_by_reset_token(token: str) -> dict[str, Any] | None:
    """Usuario con este reset_token activo (no expirado se valida aparte)."""
    token_q = (token or "").strip()
    if not token_q:
        return None

    rows: list = []
    try:
        rows = await pinot_query(
            "SELECT user_id, email, password_hash, display_name, bio, avatar, "
            "created_at, auth_provider, provider_id, reset_token, reset_token_expiry "
            f"FROM fact_users WHERE reset_token = '{_esc(token_q)}' "
            f"AND deleted = FALSE LIMIT 1",
            raise_on_error=True,
        )
    except PinotUnavailableError:
        rows = []

    if rows:
        r = rows[0]
        d = _row_to_dict(tuple(r[:9]))
        d["reset_token"] = r[9] or ""
        d["reset_token_expiry"] = int(r[10] or 0)
        return d

    cached = user_cache.get_by_reset_token(token_q)
    if cached:
        d = _cache_row_to_dict(cached)
        d["reset_token"] = cached.get("reset_token") or ""
        d["reset_token_expiry"] = int(cached.get("reset_token_expiry") or 0)
        return d
    return None
