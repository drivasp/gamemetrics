"""Flujo maker-checker: proponer, aprobar, rechazar descuentos."""
from __future__ import annotations

import time
from typing import Any

from discounts.audit import log_governance_action
from discounts.config import get_discount_config
from discounts.validator import validate_discount_proposal
from shared.auth_deps import esc
from shared.cliente_pinot import pinot_query
from shared.kafka_producer import kafka_send
from shared.pinot_utils import to_ms

REDEEMABLE_STATUSES = frozenset({"approved", "active"})
TERMINAL_STATUSES = frozenset({"rejected", "expired", "exhausted"})


def _row_to_discount(row: list) -> dict[str, Any]:
    from discounts import scope as scope_mod

    product_scope = str(row[14] or "")
    scope_type_raw = str(row[16] or "") if len(row) > 16 else ""
    scope_value_raw = str(row[17] or "") if len(row) > 17 else ""
    audience = str(row[18] or "") if len(row) > 18 else ""
    st, sv = scope_mod.normalize(scope_type_raw, scope_value_raw, product_scope)
    return {
        "coupon_code": str(row[0]).upper(),
        "discount_type": str(row[1] or "pct"),
        "discount_value": float(row[2] or 0),
        "max_uses": int(row[3] or 0),
        "uses_count": int(row[4] or 0),
        "valid_from": to_ms(row[5]),
        "valid_until": int(row[6] or 0),
        "status": str(row[7] or "active"),
        "created_by": str(row[8] or ""),
        "created_at": int(row[9] or 0),
        "approved_by": str(row[10] or ""),
        "approved_at": int(row[11] or 0),
        "rejection_reason": str(row[12] or ""),
        "is_launch_discount": bool(row[13]) if row[13] is not None else False,
        "product_scope": product_scope,
        "deleted": bool(row[15]) if len(row) > 15 else False,
        "scope_type": st,
        "scope_value": sv,
        "audience_type": audience or "public",
    }


def _select_fields() -> str:
    return (
        "coupon_code, discount_type, discount_value, max_uses, uses_count, "
        "valid_from, valid_until, status, created_by, created_at, approved_by, "
        "approved_at, rejection_reason, is_launch_discount, product_scope, deleted, "
        "scope_type, scope_value, audience_type"
    )


async def _get_discount(code: str) -> dict[str, Any] | None:
    safe = esc(code.strip().upper())
    rows = await pinot_query(
        f"SELECT {_select_fields()} FROM fact_coupons "
        f"WHERE coupon_code = '{safe}' LIMIT 1"
    )
    if not rows:
        return None
    item = _row_to_discount(rows[0])
    if item["deleted"]:
        return None
    return item


async def _write_discount(payload: dict[str, Any]) -> None:
    code = payload["coupon_code"].upper()
    await kafka_send("fact_coupons", code, payload)


def _effective_status_for_dates(status: str, valid_from: int, valid_until: int) -> str:
    now_ms = int(time.time() * 1000)
    if status in TERMINAL_STATUSES:
        return status
    if valid_until and now_ms > valid_until:
        return "expired"
    if status == "approved" and valid_from and now_ms >= valid_from:
        return "active"
    return status


def _should_auto_approve(config: dict[str, Any], discount_type: str, discount_value: float) -> bool:
    auto_below = int(config.get("auto_approve_below_pct") or 0)
    if auto_below > 0 and discount_type == "pct" and float(discount_value) <= auto_below:
        return True
    if not config.get("require_approval_all"):
        return True
    return False


async def _estimate_impact(scope_type: str, scope_value: str, discount_type: str, discount_value: float) -> dict[str, Any]:
    from discounts import scope as scope_mod
    from discounts.validator import _final_price, _product_base_price

    all_ids = await scope_mod.resolve_product_ids(scope_type, scope_value)
    total = len(all_ids)
    items = []
    for pid in all_ids[:12]:
        base = await _product_base_price(pid)
        final = _final_price(base, discount_type, discount_value)
        margin = round(base - final, 2)
        items.append({
            "product_id": pid,
            "base_price": base,
            "final_price": final,
            "margin_impact": margin,
        })
    return {"products": items, "total_products": total}


async def propose_discount(
    *,
    user_id: str,
    coupon_code: str,
    discount_type: str,
    discount_value: float,
    max_uses: int,
    valid_from: int,
    valid_until: int,
    product_scope: str,
    is_launch_discount: bool,
    scope_type: str | None = None,
    scope_value: str | None = None,
    audience_type: str | None = None,
) -> dict[str, Any]:
    from discounts import scope as scope_mod

    code = coupon_code.strip().upper()
    existing = await _get_discount(code)
    config = await get_discount_config()

    st, sv = scope_mod.normalize(scope_type, scope_value, product_scope)
    aud = (audience_type or "public").strip().lower()
    if aud not in ("public", "new_users", "assigned"):
        aud = "public"

    subtotal_hint = None
    from discounts.validator import _product_base_price
    resolved = await scope_mod.resolve_product_ids(st, sv)
    if resolved:
        subtotal_hint = await _product_base_price(resolved[0])

    errors = await validate_discount_proposal(
        coupon_code=code,
        discount_type=discount_type,
        discount_value=discount_value,
        valid_from=valid_from,
        valid_until=valid_until,
        product_scope=product_scope,
        scope_type=st,
        scope_value=sv,
        is_launch_discount=is_launch_discount,
        config=config,
        exclude_code=code if existing else None,
        subtotal_hint=subtotal_hint,
    )
    if errors:
        raise ValueError(errors[0] if len(errors) == 1 else "; ".join(errors))

    now_ms = int(time.time() * 1000)
    auto = _should_auto_approve(config, discount_type, discount_value)
    reapproval = existing and existing.get("status") in ("approved", "active")
    if reapproval:
        auto = False
    if auto:
        status = _effective_status_for_dates("approved", valid_from, valid_until)
        approved_by = "system:auto"
        approved_at = now_ms
    else:
        status = "pending_approval"
        approved_by = ""
        approved_at = 0

    payload = {
        "coupon_code": code,
        "discount_type": discount_type.lower(),
        "discount_value": float(discount_value),
        "max_uses": int(max_uses),
        "uses_count": existing["uses_count"] if existing else 0,
        "valid_from": valid_from or now_ms,
        "valid_until": valid_until,
        "status": status,
        "created_by": existing["created_by"] if existing and existing.get("created_by") else user_id,
        "created_at": existing["created_at"] if existing and existing.get("created_at") else now_ms,
        "approved_by": approved_by,
        "approved_at": approved_at,
        "rejection_reason": "",
        "is_launch_discount": bool(is_launch_discount),
        "product_scope": scope_mod.to_product_scope(st, sv),
        "scope_type": st,
        "scope_value": sv,
        "audience_type": aud,
        "deleted": False,
    }
    await _write_discount(payload)
    await log_governance_action(
        code,
        "auto_approved" if auto else "proposed",
        user_id,
        details={"status": status, "discount_value": discount_value, "scope_type": st, "audience_type": aud},
    )
    impact = await _estimate_impact(st, sv, discount_type, discount_value)
    return {**payload, "impact": impact}


async def list_pending_discounts() -> list[dict[str, Any]]:
    rows = await pinot_query(
        f"SELECT {_select_fields()} FROM fact_coupons "
        f"WHERE deleted = false AND status = 'pending_approval' "
        f"ORDER BY created_at DESC LIMIT 100"
    )
    items = []
    for row in rows:
        item = _row_to_discount(row)
        item["impact"] = await _estimate_impact(
            item["scope_type"], item["scope_value"], item["discount_type"], item["discount_value"]
        )
        items.append(item)
    return items


async def list_my_discounts(user_id: str) -> list[dict[str, Any]]:
    safe = esc(user_id)
    rows = await pinot_query(
        f"SELECT {_select_fields()} FROM fact_coupons "
        f"WHERE deleted = false AND created_by = '{safe}' "
        f"ORDER BY created_at DESC LIMIT 100"
    )
    return [_row_to_discount(r) for r in rows]


async def _savings_by_coupon() -> dict[str, dict[str, float]]:
    """Ahorro real y redenciones por cupón desde fact_coupon_redemptions."""
    rows = await pinot_query(
        "SELECT coupon_code, SUM(discount_applied), COUNT(*) "
        "FROM fact_coupon_redemptions WHERE deleted = false "
        "GROUP BY coupon_code LIMIT 1000"
    )
    out: dict[str, dict[str, float]] = {}
    for r in rows:
        out[str(r[0]).upper()] = {
            "savings": round(float(r[1] or 0), 2),
            "redemptions": int(r[2] or 0),
        }
    return out


async def list_all_discounts(status_filter: str | None = None) -> list[dict[str, Any]]:
    """Todos los cupones (gestión admin/finance) con estado efectivo + ahorro real."""
    where = "deleted = false"
    valid = {"pending_approval", "approved", "active", "expired", "exhausted", "rejected", "inactive"}
    rows = await pinot_query(
        f"SELECT {_select_fields()} FROM fact_coupons "
        f"WHERE {where} ORDER BY created_at DESC LIMIT 500"
    )
    from discounts.assignments import assignment_counts

    savings = await _savings_by_coupon()
    assigns = await assignment_counts()
    items: list[dict[str, Any]] = []
    for row in rows:
        item = _row_to_discount(row)
        item["effective_status"] = _effective_status_for_dates(
            item["status"], item["valid_from"], item["valid_until"]
        )
        agg = savings.get(item["coupon_code"], {})
        item["savings"] = agg.get("savings", 0.0)
        item["redemptions"] = int(agg.get("redemptions", 0))
        item["assignments"] = int(assigns.get(item["coupon_code"], 0))
        items.append(item)
    if status_filter and status_filter in valid:
        items = [it for it in items if it["effective_status"] == status_filter]
    return items


async def approve_discount(coupon_code: str, approver_id: str) -> dict[str, Any]:
    item = await _get_discount(coupon_code)
    if not item:
        raise ValueError("Descuento no encontrado")
    if item["status"] != "pending_approval":
        raise ValueError(f"No se puede aprobar: estado actual es {item['status']}")
    if item["created_by"] == approver_id:
        raise PermissionError("Maker-checker: no puedes aprobar tu propia propuesta")

    now_ms = int(time.time() * 1000)
    status = _effective_status_for_dates("approved", item["valid_from"], item["valid_until"])
    payload = {
        **item,
        "status": status,
        "approved_by": approver_id,
        "approved_at": now_ms,
        "rejection_reason": "",
        "deleted": False,
    }
    await _write_discount(payload)
    await log_governance_action(coupon_code, "approved", approver_id)
    return payload


async def reject_discount(coupon_code: str, approver_id: str, reason: str) -> dict[str, Any]:
    item = await _get_discount(coupon_code)
    if not item:
        raise ValueError("Descuento no encontrado")
    if item["status"] != "pending_approval":
        raise ValueError(f"No se puede rechazar: estado actual es {item['status']}")
    if item["created_by"] == approver_id:
        raise PermissionError("Maker-checker: no puedes rechazar tu propia propuesta")
    if not reason.strip():
        raise ValueError("Se requiere un motivo de rechazo")

    payload = {
        **item,
        "status": "rejected",
        "approved_by": approver_id,
        "approved_at": int(time.time() * 1000),
        "rejection_reason": reason.strip(),
        "deleted": False,
    }
    await _write_discount(payload)
    await log_governance_action(coupon_code, "rejected", approver_id, reason=reason.strip())
    return payload


async def deactivate_discount(coupon_code: str, actor_id: str) -> dict[str, Any]:
    item = await _get_discount(coupon_code)
    if not item:
        raise ValueError("Descuento no encontrado")
    if item["status"] in ("rejected", "expired", "exhausted", "inactive"):
        raise ValueError(f"No se puede desactivar: estado actual es {item['status']}")
    now_ms = int(time.time() * 1000)
    payload = {
        **item,
        "status": "inactive",
        "valid_until": min(int(item.get("valid_until") or now_ms), now_ms),
        "deleted": False,
    }
    await _write_discount(payload)
    await log_governance_action(coupon_code, "deactivated", actor_id)
    return payload


async def delete_discount(coupon_code: str, actor_id: str) -> dict[str, Any]:
    item = await _get_discount(coupon_code)
    if not item:
        raise ValueError("Descuento no encontrado")
    payload = {**item, "deleted": True}
    await _write_discount(payload)
    await log_governance_action(coupon_code, "deleted", actor_id)
    return payload


def is_redeemable_status(status: str | None) -> bool:
    if not status:
        return True  # legacy sin campo status
    return status in REDEEMABLE_STATUSES
