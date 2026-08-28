"""Selección de implementación de EmailSender vía EMAIL_MODE=console|smtp."""
from __future__ import annotations

import os

from auth.email.base import EmailSender
from auth.email.console_sender import ConsoleEmailSender
from auth.email.smtp_sender import SmtpEmailSender

_instance: EmailSender | None = None


def get_email_sender() -> EmailSender:
    global _instance
    if _instance is not None:
        return _instance
    mode = os.getenv("EMAIL_MODE", "console").strip().lower()
    _instance = SmtpEmailSender() if mode == "smtp" else ConsoleEmailSender()
    return _instance
