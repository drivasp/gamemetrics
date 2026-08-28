"""State anti-CSRF para el flujo Authorization Code. En memoria, TTL corto."""
from __future__ import annotations

import secrets
import time

_TTL_S = 600.0  # 10 minutos

# state -> (provider, expires_at_epoch_s)
_STATES: dict[str, tuple[str, float]] = {}


def _cleanup() -> None:
    now = time.time()
    for k in [k for k, (_, exp) in _STATES.items() if exp < now]:
        _STATES.pop(k, None)


def create_state(provider: str) -> str:
    _cleanup()
    token = secrets.token_urlsafe(24)
    _STATES[token] = (provider, time.time() + _TTL_S)
    return token


def consume_state(token: str, provider: str) -> bool:
    """Válido una sola vez: se elimina al consumirlo (evita replay)."""
    _cleanup()
    hit = _STATES.pop(token or "", None)
    if not hit:
        return False
    saved_provider, expires_at = hit
    return saved_provider == provider and time.time() <= expires_at
