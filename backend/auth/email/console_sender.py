"""Sandbox/dev: imprime el email en el log del backend en vez de enviarlo."""
from __future__ import annotations

from auth.email.base import EmailSender


class ConsoleEmailSender(EmailSender):
    async def send(self, *, to: str, subject: str, body_text: str, body_html: str | None = None) -> None:
        print("=" * 60)
        print("[EmailSender:console] Nuevo email (no enviado, solo log)")
        print(f"  Para:    {to}")
        print(f"  Asunto:  {subject}")
        print("-" * 60)
        print(body_text)
        print("=" * 60)
