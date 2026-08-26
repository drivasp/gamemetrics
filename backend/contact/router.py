"""Formulario de contacto público — reusa el adapter de email de auth (solo lectura)."""
from __future__ import annotations

import os
import re

from fastapi import APIRouter, HTTPException

from auth.email import get_email_sender
from contact.modelos import ContactMessageDTO, ContactResponseDTO

router = APIRouter(prefix="/contact", tags=["contact"])

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _esc(s: str) -> str:
    return s.replace("<", "&lt;").replace(">", "&gt;")


def _contact_to() -> str:
    return os.getenv("CONTACT_EMAIL_TO") or os.getenv("SMTP_FROM", "contacto@gamemetrics.local")


@router.post("/message", response_model=ContactResponseDTO)
async def send_contact_message(body: ContactMessageDTO):
    name = body.name.strip()
    email = body.email.strip().lower()
    message = body.message.strip()

    if not name or not message:
        raise HTTPException(400, "Completa todos los campos")
    if not EMAIL_RE.match(email):
        raise HTTPException(400, "Email inválido")

    body_text = (
        f"Nuevo mensaje de contacto en GameMetrics\n\n"
        f"Nombre: {name}\n"
        f"Email: {email}\n\n"
        f"Mensaje:\n{message}"
    )
    try:
        await get_email_sender().send(
            to=_contact_to(),
            subject=f"[GameMetrics] Contacto de {name}",
            body_text=body_text,
        )
    except Exception as exc:
        print(f"[contact] No se pudo enviar el mensaje: {exc}")
        raise HTTPException(503, "No se pudo enviar tu mensaje. Intenta de nuevo.") from exc

    return ContactResponseDTO(message="Gracias por escribirnos. Te responderemos a la brevedad.")
