"""Unit tests OAuth (state CSRF, providers, email adapter) — sin Docker.

Nota: correr con `python tests/test_oauth_social_login.py`, no con pytest —
backend/locale/ shadowea al módulo stdlib `locale` que pytest usa internamente
(mismo problema que ya afecta al resto de la suite en este entorno).
"""
from __future__ import annotations

import os
import sys
from contextlib import contextmanager

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from auth.oauth.state import consume_state, create_state  # noqa: E402
from auth.oauth.google import GoogleProvider  # noqa: E402
from auth.oauth.discord import DiscordProvider  # noqa: E402
from auth.email.factory import get_email_sender  # noqa: E402
from auth.email.console_sender import ConsoleEmailSender  # noqa: E402
from auth.email.smtp_sender import SmtpEmailSender  # noqa: E402
import auth.email.factory as factory_mod  # noqa: E402


@contextmanager
def env(**kwargs):
    old = {k: os.environ.get(k) for k in kwargs}
    for k, v in kwargs.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v
    try:
        yield
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def test_state_roundtrip_valid_once():
    state = create_state("google")
    assert consume_state(state, "google") is True
    assert consume_state(state, "google") is False


def test_state_wrong_provider_rejected():
    state = create_state("google")
    assert consume_state(state, "discord") is False


def test_state_unknown_token_rejected():
    assert consume_state("no-existe", "google") is False


def test_google_not_configured_without_env():
    with env(GOOGLE_CLIENT_ID=None, GOOGLE_CLIENT_SECRET=None, GOOGLE_REDIRECT_URI=None):
        assert GoogleProvider().is_configured() is False


def test_google_configured_with_env():
    with env(
        GOOGLE_CLIENT_ID="cid",
        GOOGLE_CLIENT_SECRET="secret",
        GOOGLE_REDIRECT_URI="http://localhost:8080/auth/oauth/google/callback",
    ):
        p = GoogleProvider()
        assert p.is_configured() is True
        url = p.authorization_url("state123")
        assert url.startswith("https://accounts.google.com/o/oauth2/v2/auth?")
        assert "client_id=cid" in url
        assert "state=state123" in url
        assert "scope=openid" in url


def test_discord_configured_with_env():
    with env(
        DISCORD_CLIENT_ID="cid",
        DISCORD_CLIENT_SECRET="secret",
        DISCORD_REDIRECT_URI="http://localhost:8080/auth/oauth/discord/callback",
    ):
        p = DiscordProvider()
        assert p.is_configured() is True
        url = p.authorization_url("state456")
        assert url.startswith("https://discord.com/api/oauth2/authorize?")
        assert "state=state456" in url


def test_discord_not_configured_missing_redirect():
    with env(DISCORD_CLIENT_ID="cid", DISCORD_CLIENT_SECRET="secret", DISCORD_REDIRECT_URI=None):
        assert DiscordProvider().is_configured() is False


def test_email_mode_defaults_to_console():
    with env(EMAIL_MODE=None):
        factory_mod._instance = None
        assert isinstance(get_email_sender(), ConsoleEmailSender)
        factory_mod._instance = None


def test_email_mode_smtp_selected():
    with env(EMAIL_MODE="smtp"):
        factory_mod._instance = None
        assert isinstance(get_email_sender(), SmtpEmailSender)
        factory_mod._instance = None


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
