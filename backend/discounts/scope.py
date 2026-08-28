"""Targeting estructurado de cupones: all | genre | platform | products.

Reemplaza el viejo `product_scope` (string de IDs por coma) por un par
(scope_type, scope_value). El matching de 'products' es EXACTO (arregla el bug
del LIKE donde 'game-1' casaba con 'game-10'). El scope se resuelve contra
fact_videogames (genres/platforms van separados por '||').

Retrocompatibilidad: si scope_type viene vacío (cupones viejos), se deriva de
product_scope: '*'/'' -> all, cualquier otra cosa -> products.
"""
from __future__ import annotations

from shared.auth_deps import esc
from shared.cliente_pinot import pinot_query

SCOPE_TYPES = ("all", "genre", "platform", "products")
_LATEST_WEEK = 17
_MAX_SCOPE = 300


def parse_products(value: str) -> list[str]:
    raw = (value or "").strip()
    if not raw or raw == "*":
        return []
    return [p.strip() for p in raw.split(",") if p.strip()]


def normalize(scope_type: str | None, scope_value: str | None,
              legacy_product_scope: str | None) -> tuple[str, str]:
    """Devuelve (scope_type, scope_value) canónico, con fallback a product_scope."""
    st = (scope_type or "").strip().lower()
    sv = (scope_value or "").strip()
    if st == "all":
        return "all", ""
    if st in ("genre", "platform", "products"):
        return st, sv
    raw = (legacy_product_scope or "").strip()
    if not raw or raw == "*":
        return "all", ""
    return "products", raw


def to_product_scope(scope_type: str, scope_value: str) -> str:
    """Representación legacy para product_scope (compat con lecturas antiguas)."""
    st = (scope_type or "all").lower()
    if st == "products":
        return ",".join(parse_products(scope_value)) or "*"
    if st in ("genre", "platform"):
        return f"{st}:{scope_value}"
    return "*"


async def resolve_product_ids(scope_type: str, scope_value: str) -> list[str]:
    """IDs de productos cubiertos por el scope (acotado a _MAX_SCOPE)."""
    st = (scope_type or "all").lower()
    if st == "products":
        return parse_products(scope_value)
    if st in ("genre", "platform"):
        field = "genres" if st == "genre" else "platforms"
        rows = await pinot_query(
            f"SELECT DISTINCT id FROM fact_videogames "
            f"WHERE semana <= {_LATEST_WEEK} AND {field} LIKE '%{esc(scope_value)}%' "
            f"LIMIT {_MAX_SCOPE}"
        )
        return [str(r[0]) for r in rows]
    rows = await pinot_query(
        f"SELECT DISTINCT id FROM fact_videogames "
        f"WHERE semana <= {_LATEST_WEEK} LIMIT {_MAX_SCOPE}"
    )
    return [str(r[0]) for r in rows]


async def preview_count(scope_type: str, scope_value: str) -> int:
    """Cuántos productos afecta el scope (para 'afecta a N productos')."""
    st = (scope_type or "all").lower()
    if st == "products":
        return len(parse_products(scope_value))
    if st in ("genre", "platform"):
        field = "genres" if st == "genre" else "platforms"
        rows = await pinot_query(
            f"SELECT DISTINCTCOUNT(id) FROM fact_videogames "
            f"WHERE semana <= {_LATEST_WEEK} AND {field} LIKE '%{esc(scope_value)}%'"
        )
    else:
        rows = await pinot_query(
            f"SELECT DISTINCTCOUNT(id) FROM fact_videogames WHERE semana <= {_LATEST_WEEK}"
        )
    return int(rows[0][0]) if rows and rows[0] and rows[0][0] is not None else 0


async def product_facets(pid: str) -> tuple[list[str], list[str]]:
    rows = await pinot_query(
        f"SELECT genres, platforms FROM fact_videogames "
        f"WHERE id = '{esc(pid)}' ORDER BY semana DESC LIMIT 1"
    )
    if not rows:
        return [], []
    genres = [g.strip() for g in str(rows[0][0] or "").split("||") if g.strip()]
    platforms = [p.strip() for p in str(rows[0][1] or "").split("||") if p.strip()]
    return genres, platforms


def covers_product(scope_type: str, scope_value: str, pid: str,
                   genres: list[str], platforms: list[str]) -> bool:
    """¿El scope cubre este producto? 'products' es EXACTO por id."""
    st = (scope_type or "all").lower()
    if st == "all":
        return True
    if st == "products":
        return pid in set(parse_products(scope_value))
    if st == "genre":
        return scope_value in genres
    if st == "platform":
        return scope_value in platforms
    return False
