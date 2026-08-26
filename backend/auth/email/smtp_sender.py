"""Producción: envía por SMTP real (STARTTLS) leyendo credenciales de entorno."""
from __future__ import annotations

import asyncio
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from auth.email.base import EmailSender


class SmtpEmailSender(EmailSender):
    def __init__(self) -> None:
        self.host = os.getenv("SMTP_HOST", "")
        self.port = int(os.getenv("SMTP_PORT", "587") or "587")
        self.user = os.getenv("SMTP_USER", "")
        self.password = os.getenv("SMTP_PASS", "")
        self.sender = os.getenv("SMTP_FROM", self.user)

    def _send_sync(self, *, to: str, subject: str, body_text: str, body_html: str | None) -> None:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = self.sender
        msg["To"] = to
        msg.attach(MIMEText(body_text, "plain", "utf-8"))
        if body_html:
            msg.attach(MIMEText(body_html, "html", "utf-8"))

        with smtplib.SMTP(self.host, self.port, timeout=10) as server:
            server.starttls()
            if self.user:
                server.login(self.user, self.password)
            server.sendmail(self.sender, [to], msg.as_string())

    async def send(self, *, to: str, subject: str, body_text: str, body_html: str | None = None) -> None:
        if not self.host or not self.sender:
            raise RuntimeError("SMTP no configurado: faltan SMTP_HOST/SMTP_FROM")
        await asyncio.to_thread(
            self._send_sync, to=to, subject=subject, body_text=body_text, body_html=body_html
        )
