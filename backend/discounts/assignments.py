"""Asignación de cupones a cuentas concretas (audiencia 'assigned').

Relación fact_coupon_assignments (coupon_code + user_ref). El user_ref se guarda
ya resuelto a user_id para que la verificación en la redención sea directa.
"""
from __future__ import annotations

import time
import uuid
from typing import Any

from shared.auth_deps import esc
from shared.cliente_pinot import pinot_query
from shared.kafka_producer import kafka_send


async def resolve_user_ref(ref: str) -> tuple[str | None, str]:
    """Resuelve un correo o user_id a (user_id, etiqueta_visible)."""
    raw = (ref or "").strip()
    if not raw:
        return None, ""
    if "@" in raw:
        rows = await pinot_query(
            f"SELECT user_id, email FROM fact_users "
            f"WHERE lower(email) = '{esc(raw.lower())}' AND deleted = false "
            f"ORDER BY created_at DESC LIMIT 1"
        )
        if not rows:
            return None, raw
        return str(rows[0][0]), str(rows[0][1] or raw)
    rows = await pinot_query(
        f"SELECT user_id, email FROM fact_users "
        f"WHERE user_id = '{esc(raw)}' AND deleted = false LIMIT 1"
    )
    if not rows:
        return raw, raw
    return str(rows[0][0]), str(rows[0][1] or raw)


async def assign_coupon(coupon_code: str, user_ref: str, assigned_by: str) -> dict[str, Any]:
    code = coupon_code.strip().upper()
    user_id, label = await resolve_user_ref(user_ref)
    if not user_id:
        raise ValueError(f"No se encontró la cuenta '{user_ref}'")

    existing = await pinot_query(
        f"SELECT assignment_id FROM fact_coupon_assignments "
        f"WHERE coupon_code = '{esc(code)}' AND user_ref = '{esc(user_id)}' "
        f"AND deleted = false LIMIT 1"
    )
    if existing:
        return {"coupon_code": code, "user_ref": user_id, "label": label, "already": True}

    aid = uuid.uuid4().hex[:15]
    now_ms = int(time.time() * 1000)
    await kafka_send("fact_coupon_assignments", aid, {
        "assignment_id": aid,
        "coupon_code": code,
        "user_ref": user_id,
        "assigned_by": assigned_by,
        "created_at": now_ms,
        "deleted": False,
    })
    return {"coupon_code": code, "user_ref": user_id, "label": label, "already": False}


async def assignment_count(coupon_code: str) -> int:
    rows = await pinot_query(
        f"SELECT DISTINCTCOUNT(user_ref) FROM fact_coupon_assignments "
        f"WHERE coupon_code = '{esc(coupon_code.strip().upper())}' AND deleted = false"
    )
    return int(rows[0][0]) if rows and rows[0] and rows[0][0] is not None else 0


async def assignment_counts() -> dict[str, int]:
    rows = await pinot_query(
        "SELECT coupon_code, DISTINCTCOUNT(user_ref) FROM fact_coupon_assignments "
        "WHERE deleted = false GROUP BY coupon_code LIMIT 1000"
    )
    return {str(r[0]).upper(): int(r[1] or 0) for r in rows}
