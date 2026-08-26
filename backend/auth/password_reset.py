"""Recuperación de contraseña: forgot (genera token + email) y reset (consume token)."""
from __future__ import annotations

import os
import secrets
import time

from fastapi import APIRouter, HTTPException

from auth import user_cache
from auth.cliente_jwt import hash_password
from auth.email import get_email_sender
from auth.modelos_auth import ForgotPasswordDTO, ResetPasswordDTO, MessageDTO
from auth.user_lookup import find_user_by_email, find_user_by_reset_token
from shared.kafka_producer import kafka_send

router = APIRouter(prefix="/password")

RESET_TOKEN_TTL_MS = 30 * 60 * 1000  # 30 minutos

GENERIC_FORGOT_MESSAGE = (
    "Si el email existe en GameMetrics, enviamos instrucciones para restablecer tu contraseña."
)


def _frontend_url() -> str:
    return (os.getenv("OAUTH_FRONTEND_URL") or os.getenv("FRONTEND_URL", "http://localhost:4000")).rstrip("/")


async def _emit_user_row(user: dict, **overrides) -> None:
    """Re-emite la fila completa de fact_users (upsert FULL) con overrides."""
    row = {
        "user_id": user["user_id"],
        "email": user["email"],
        "password_hash": user["password_hash"],
        "display_name": user.get("display_name") or "",
        "bio": user.get("bio") or "",
        "avatar": user.get("avatar") or "",
        "auth_provider": user.get("auth_provider") or "email",
        "provider_id": user.get("provider_id") or "",
        "reset_token": user.get("reset_token") or "",
        "reset_token_expiry": int(user.get("reset_token_expiry") or 0),
        "deleted": False,
        "created_at": int(user.get("created_at") or 0),
    }
    row.update(overrides)
    await kafka_send("fact_users", row["user_id"], row)
    user_cache.cache_user(
        user_id=row["user_id"],
        email=row["email"],
        password_hash=row["password_hash"],
        display_name=row["display_name"],
        bio=row["bio"],
        avatar=row["avatar"],
        auth_provider=row["auth_provider"],
        provider_id=row["provider_id"],
        reset_token=row["reset_token"],
        reset_token_expiry=row["reset_token_expiry"],
        created_at=row["created_at"],
    )


@router.post("/forgot", response_model=MessageDTO)
async def forgot_password(body: ForgotPasswordDTO):
    email = body.email.strip().lower()
    if email:
        user = await find_user_by_email(email)
        if user:
            token = secrets.token_urlsafe(32)
            expiry = int(time.time() * 1000) + RESET_TOKEN_TTL_MS
            await _emit_user_row(user, reset_token=token, reset_token_expiry=expiry)

            link = f"{_frontend_url()}/reset-password?token={token}"
            body_text = (
                f"Hola{(' ' + user['display_name']) if user.get('display_name') else ''},\n\n"
                "Recibimos una solicitud para restablecer tu contraseña de GameMetrics.\n"
                f"Este enlace expira en 30 minutos:\n\n{link}\n\n"
                "Si no fuiste tú, ignora este mensaje: tu contraseña no cambiará."
            )
            try:
                await get_email_sender().send(
                    to=user["email"],
                    subject="Restablece tu contraseña de GameMetrics",
                    body_text=body_text,
                )
            except Exception as exc:
                print(f"[password_reset] No se pudo enviar el email: {exc}")

    # Siempre 200 genérico: no filtrar si el email existe.
    return MessageDTO(message=GENERIC_FORGOT_MESSAGE)


@router.post("/reset", response_model=MessageDTO)
async def reset_password(body: ResetPasswordDTO):
    user = await find_user_by_reset_token(body.token)
    now_ms = int(time.time() * 1000)
    if not user or not user.get("reset_token") or int(user.get("reset_token_expiry") or 0) < now_ms:
        raise HTTPException(400, "El enlace de restablecimiento es inválido o expiró")

    new_hash = hash_password(body.new_password)
    await _emit_user_row(user, password_hash=new_hash, reset_token="", reset_token_expiry=0)

    return MessageDTO(message="Tu contraseña se actualizó correctamente. Ya puedes iniciar sesión.")
