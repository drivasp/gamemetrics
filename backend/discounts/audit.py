"""Auditoría inmutable de acciones de gobernanza de descuentos."""
from __future__ import annotations

import uuid
from typing import Any

from shared.auth_deps import esc
from shared.cliente_pinot import pinot_query
from shared.kafka_producer import kafka_send


async def log_governance_action(
    coupon_code: str,
    action: str,
    actor_id: str,
    *,
    reason: str = "",
    details: dict[str, Any] | None = None,
) -> str:
    import json
    import time

    audit_id = uuid.uuid4().hex[:15]
    now_ms = int(time.time() * 1000)
    await kafka_send("fact_discount_governance_audit", audit_id, {
        "audit_id": audit_id,
        "coupon_code": coupon_code.upper(),
        "action": action,
        "actor_id": actor_id,
        "reason": reason or "",
        "details_json": json.dumps(details or {}, default=str),
        "created_at": now_ms,
        "deleted": False,
    })
    return audit_id


async def list_governance_audit(coupon_code: str | None = None, limit: int = 50) -> list[dict]:
    where = "deleted = false"
    if coupon_code:
        where += f" AND coupon_code = '{esc(coupon_code.upper())}'"
    rows = await pinot_query(
        f"SELECT audit_id, coupon_code, action, actor_id, reason, details_json, created_at "
        f"FROM fact_discount_governance_audit WHERE {where} "
        f"ORDER BY created_at DESC LIMIT {int(limit)}"
    )
    import json

    items = []
    for r in rows:
        try:
            details = json.loads(r[5] or "{}")
        except Exception:
            details = {}
        items.append({
            "audit_id": r[0],
            "coupon_code": r[1],
            "action": r[2],
            "actor_id": r[3],
            "reason": r[4],
            "details": details,
            "created_at": int(r[6] or 0),
        })
    return items
