from typing import Annotated

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

from auth import user_cache
from auth.cliente_jwt import hash_password, verify_password
from auth.user_lookup import find_user_by_id
from shared.auth_deps import require_token
from shared.kafka_producer import kafka_send

router = APIRouter()


class ChangePasswordDTO(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)


@router.post("/change-password")
async def change_password(
    body: ChangePasswordDTO,
    authorization: Annotated[str | None, Header()] = None,
):
    _, user_id = require_token(authorization)
    user = await find_user_by_id(user_id)
    if not user:
        raise HTTPException(404, "Usuario no encontrado")

    if not verify_password(body.current_password, user["password_hash"]):
        raise HTTPException(400, "La contraseña actual no es correcta")

    if verify_password(body.new_password, user["password_hash"]):
        raise HTTPException(400, "La nueva contraseña debe ser distinta a la actual")

    new_hash = hash_password(body.new_password)
    # fact_users es upsert FULL — hay que reemitir la fila completa (incluye
    # auth_provider/provider_id/reset_token, si no se pisan con vacío/0).
    row = {
        "user_id": user["user_id"],
        "email": user["email"],
        "password_hash": new_hash,
        "display_name": user.get("display_name") or "",
        "bio": user.get("bio") or "",
        "avatar": user.get("avatar") or "",
        "auth_provider": user.get("auth_provider") or "email",
        "provider_id": user.get("provider_id") or "",
        "reset_token": "",
        "reset_token_expiry": 0,
        "deleted": False,
        "created_at": int(user.get("created_at") or 0),
    }
    await kafka_send("fact_users", user_id, row)
    user_cache.cache_user(
        user_id=row["user_id"],
        email=row["email"],
        password_hash=row["password_hash"],
        display_name=row["display_name"],
        bio=row["bio"],
        avatar=row["avatar"],
        auth_provider=row["auth_provider"],
        provider_id=row["provider_id"],
        created_at=row["created_at"],
    )

    return {"message": "Contraseña actualizada correctamente"}
