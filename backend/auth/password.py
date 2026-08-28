from typing import Annotated

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

from auth.cliente_jwt import hash_password, verify_password
from auth.perfil import _get_user
from shared.auth_deps import require_token
from shared.kafka_producer import kafka_send
from shared.pinot_utils import to_ms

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
    user = await _get_user(user_id)
    if not user:
        raise HTTPException(404, "Usuario no encontrado")

    if not verify_password(body.current_password, user["password_hash"]):
        raise HTTPException(400, "La contraseña actual no es correcta")

    if verify_password(body.new_password, user["password_hash"]):
        raise HTTPException(400, "La nueva contraseña debe ser distinta a la actual")

    new_hash = hash_password(body.new_password)
    await kafka_send("fact_users", user_id, {
        "user_id": user["user_id"],
        "email": user["email"],
        "password_hash": new_hash,
        "display_name": user["display_name"] or "",
        "bio": user["bio"] or "",
        "avatar": user["avatar"] or "",
        "deleted": False,
        "created_at": to_ms(user["created_at"]),
    })

    return {"message": "Contraseña actualizada correctamente"}
