"""
Cliente SteamGridDB — reemplazo de RAWG para portadas (api.rawg.io lleva caído
con error 522 de Cloudflare en el origen). Gratuita, sin límite práctico,
especializada en "grids" estilo Steam — coincide con la estética de la tienda.

Mismo patrón defensivo que cliente_rawg.py: circuit breaker + timeout corto,
para que si SteamGridDB también fallara algún día, el <img> del navegador no
se quede colgado 3-6s — cae de inmediato al placeholder SVG local.

Cómo obtener la API key (gratis):
  1. Crear cuenta en https://www.steamgriddb.com (solo email)
  2. https://www.steamgriddb.com/profile/preferences/api -> "Generate API Key"
  3. Pegarla en backend/.env como STEAMGRIDDB_API_KEY=...
"""
from __future__ import annotations

import asyncio
import os
import time
import urllib.parse

import httpx
from dotenv import load_dotenv

load_dotenv()

STEAMGRIDDB_API_KEY = os.getenv("STEAMGRIDDB_API_KEY", "")
SGDB_BASE = "https://www.steamgriddb.com/api/v2"
_cover_cache: dict[str, str | None] = {}
_sgdb_sem = asyncio.Semaphore(4)
_sgdb_fail_until = 0.0
_SGDB_TIMEOUT = float(os.getenv("STEAMGRIDDB_TIMEOUT_SEC", "1.2"))
_SGDB_COOLDOWN_SEC = float(os.getenv("STEAMGRIDDB_COOLDOWN_SEC", "60"))


def _sgdb_available() -> bool:
    return bool(STEAMGRIDDB_API_KEY) and time.time() >= _sgdb_fail_until


def _mark_sgdb_down() -> None:
    global _sgdb_fail_until
    _sgdb_fail_until = time.time() + _SGDB_COOLDOWN_SEC
    print(f"[SteamGridDB] cooldown {_SGDB_COOLDOWN_SEC:.0f}s — usando placeholders")


async def _sgdb_get(path: str) -> dict:
    if not _sgdb_available():
        return {}
    url = f"{SGDB_BASE}{path}"
    headers = {"Authorization": f"Bearer {STEAMGRIDDB_API_KEY}"}
    async with _sgdb_sem:
        async with httpx.AsyncClient(timeout=_SGDB_TIMEOUT) as client:
            try:
                r = await client.get(url, headers=headers)
                r.raise_for_status()
                return r.json()
            except Exception as exc:
                print(f"[SteamGridDB] ERROR {path}: {type(exc).__name__}")
                _mark_sgdb_down()
                return {}


async def get_cover_url(slug: str, name: str = "") -> str | None:
    """Portada vía SteamGridDB. Si la API no responde, None inmediato (placeholder)."""
    if not _sgdb_available():
        return None

    key = f"{slug}|{name}"
    if key in _cover_cache:
        return _cover_cache[key]

    query = (name or slug.replace("-", " ")).strip()
    if not query:
        _cover_cache[key] = None
        return None

    q = urllib.parse.quote(query[:80])
    search = await _sgdb_get(f"/search/autocomplete/{q}")
    hits = search.get("data") or []
    if not hits:
        _cover_cache[key] = None
        return None

    game_id = hits[0].get("id")
    if not game_id:
        _cover_cache[key] = None
        return None

    # dimensions 600x900 = póster vertical estilo Steam library; fallback a
    # cualquier tamaño estático si no hay ese tamaño exacto para el juego.
    grids = await _sgdb_get(f"/grids/game/{game_id}?dimensions=600x900&types=static")
    grid_hits = grids.get("data") or []
    if not grid_hits:
        grids = await _sgdb_get(f"/grids/game/{game_id}?types=static")
        grid_hits = grids.get("data") or []

    url = grid_hits[0].get("url") if grid_hits else None
    _cover_cache[key] = url
    return url
