"""Unit tests recuperación de contraseña — sin Docker (cache en memoria + console sender)."""
from __future__ import annotations

import asyncio
import io
import os
import sys
import time
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from auth import user_cache  # noqa: E402
from auth.email.console_sender import ConsoleEmailSender  # noqa: E402


def test_console_sender_prints_link():
    sender = ConsoleEmailSender()
    buf = io.StringIO()
    with redirect_stdout(buf):
        asyncio.run(sender.send(
            to="player@example.com",
            subject="Restablece tu contraseña",
            body_text="link: http://localhost:4000/reset-password?token=abc123",
        ))
    out = buf.getvalue()
    assert "player@example.com" in out
    assert "token=abc123" in out


def test_user_cache_reset_token_index_roundtrip():
    user_cache.cache_user(
        user_id="u1", email="a@b.com", password_hash="h",
        reset_token="tok-abc", reset_token_expiry=int(time.time() * 1000) + 60_000,
    )
    found = user_cache.get_by_reset_token("tok-abc")
    assert found is not None
    assert found["user_id"] == "u1"

    # Re-cachear sin token (simula reset exitoso) invalida el índice viejo.
    user_cache.cache_user(user_id="u1", email="a@b.com", password_hash="h2")
    assert user_cache.get_by_reset_token("tok-abc") is None


def test_user_cache_reset_token_replaced_on_new_request():
    user_cache.cache_user(user_id="u2", email="c@d.com", password_hash="h", reset_token="tok-1", reset_token_expiry=1)
    user_cache.cache_user(user_id="u2", email="c@d.com", password_hash="h", reset_token="tok-2", reset_token_expiry=2)
    assert user_cache.get_by_reset_token("tok-1") is None
    found = user_cache.get_by_reset_token("tok-2")
    assert found is not None and found["user_id"] == "u2"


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
