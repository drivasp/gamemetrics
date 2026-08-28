"""Unit tests formulario de contacto — sin Docker (console email sender)."""
from __future__ import annotations

import asyncio
import io
import os
import sys
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from contact.router import EMAIL_RE, send_contact_message  # noqa: E402
from contact.modelos import ContactMessageDTO  # noqa: E402
from fastapi import HTTPException  # noqa: E402


def test_email_regex_accepts_valid():
    assert EMAIL_RE.match("player@example.com")
    assert EMAIL_RE.match("a.b+c@sub.example.co")


def test_email_regex_rejects_invalid():
    assert not EMAIL_RE.match("not-an-email")
    assert not EMAIL_RE.match("missing@domain")
    assert not EMAIL_RE.match("@example.com")


def test_send_contact_message_success_prints_to_console():
    buf = io.StringIO()
    body = ContactMessageDTO(name="Ada", email="ada@example.com", message="Hola, tengo una pregunta.")
    with redirect_stdout(buf):
        res = asyncio.run(send_contact_message(body))
    out = buf.getvalue()
    assert "Ada" in out
    assert "ada@example.com" in out
    assert "Hola, tengo una pregunta." in out
    assert res.message


def test_send_contact_message_rejects_invalid_email():
    body = ContactMessageDTO(name="Ada", email="not-an-email", message="Hola")
    try:
        asyncio.run(send_contact_message(body))
        raised = False
    except HTTPException as e:
        raised = True
        assert e.status_code == 400
    assert raised


if __name__ == "__main__":
    failures = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            try:
                fn()
                print(f"OK   {name}")
            except AssertionError as e:
                failures += 1
                print(f"FAIL {name}: {e}")
    sys.exit(1 if failures else 0)
