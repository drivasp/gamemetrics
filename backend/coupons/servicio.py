"""Cupones y redenciones — estilo Steam."""
from __future__ import annotations

import time
import uuid

from discounts import scope as scope_mod
from discounts.governance import is_redeemable_status
from shared.auth_deps import esc
from shared.cliente_pinot import pinot_query
from shared.kafka_producer import kafka_send
from shared.pinot_utils import to_bool, to_ms

_COUPON_SELECT = (
    "coupon_code, discount_type, discount_value, max_uses, uses_count, "
    "valid_from, valid_until, deleted, status, created_by, created_at, "
    "approved_by, approved_at, rejection_reason, is_launch_discount, product_scope, "
    "scope_type, scope_value, audience_type"
)


async def _eligible_subtotal(items: list, scope_type: str, scope_value: str) -> float:
    """Suma de los ítems del carrito que el alcance del cupón cubre."""
    idset = set(scope_mod.parse_products(scope_value)) if scope_type == "products" else set()
    total = 0.0
    for it in items:
        pid = str(getattr(it, "product_id", None) or (it.get("product_id") if isinstance(it, dict) else ""))
        unit = float(getattr(it, "unit_price", None) if not isinstance(it, dict) else it.get("unit_price", 0) or 0)
        qty = int(getattr(it, "quantity", None) if not isinstance(it, dict) else it.get("quantity", 1) or 1)
        line = unit * max(1, qty)
        if scope_type == "products":
            if pid in idset:
                total += line
        else:
            genres, platforms = await scope_mod.product_facets(pid)
            if scope_mod.covers_product(scope_type, scope_value, pid, genres, platforms):
                total += line
    return round(total, 2)


class CouponResult:
    def __init__(
        self,
        code: str,
        discount_type: str,
        discount_value: float,
        discount_applied: float,
        max_uses: int,
        uses_count: int,
        valid_from: int,
        valid_until: int,
        status: str = "active",
    ):
        self.code = code
        self.discount_type = discount_type
        self.discount_value = discount_value
        self.discount_applied = discount_applied
        self.max_uses = max_uses
        self.uses_count = uses_count
        self.valid_from = valid_from
        self.valid_until = valid_until
        self.status = status


async def _fetch_coupon_row(code: str) -> list | None:
    safe = esc(code.strip().upper())
    rows = await pinot_query(
        f"SELECT {_COUPON_SELECT} FROM fact_coupons "
        f"WHERE coupon_code = '{safe}' LIMIT 1"
    )
    return rows[0] if rows else None


async def _is_new_user(user_id: str) -> bool:
    """Cuenta sin compras válidas previas (para audiencia new_users)."""
    rows = await pinot_query(
        f"SELECT purchase_id FROM fact_purchases "
        f"WHERE user_id = '{esc(user_id)}' AND deleted = false AND refunded = false LIMIT 1"
    )
    return not rows


async def _is_assigned(code: str, user_id: str) -> bool:
    """El cupón fue asignado a esta cuenta (para audiencia assigned)."""
    rows = await pinot_query(
        f"SELECT assignment_id FROM fact_coupon_assignments "
        f"WHERE coupon_code = '{esc(code.strip().upper())}' "
        f"AND user_ref = '{esc(user_id)}' AND deleted = false LIMIT 1"
    )
    return bool(rows)


async def validate_coupon(
    code: str, subtotal: float, user_id: str | None = None, items: list | None = None,
) -> CouponResult:
    row = await _fetch_coupon_row(code)
    if not row or to_bool(row[7]):
        raise ValueError("Cupón no válido")

    (
        code_v, dtype, dval, max_uses, uses_count, valid_from, valid_until, _deleted,
        status, _created_by, _created_at, _approved_by, _approved_at,
        _rejection_reason, _is_launch, _product_scope,
        _scope_type, _scope_value, _audience_type,
    ) = row

    status_s = str(status or "active").lower()
    if status_s == "rejected":
        raise ValueError("Este cupón fue rechazado y no está disponible")
    if status_s in ("pending_approval", "draft"):
        raise ValueError("Este cupón aún no ha sido aprobado")
    if not is_redeemable_status(status_s):
        raise ValueError("Este cupón no está activo para canje")

    now_ms = int(time.time() * 1000)
    vf = to_ms(valid_from)
    vu = int(valid_until or 0)
    if vf and now_ms < vf:
        raise ValueError("Este cupón aún no está activo")
    if vu and now_ms > vu:
        raise ValueError("Este cupón ha expirado")
    max_u = int(max_uses or 0)
    used = int(uses_count or 0)
    if max_u > 0 and used >= max_u:
        raise ValueError("Este cupón ya alcanzó el máximo de usos")

    if user_id:
        prior = await pinot_query(
            f"SELECT redemption_id FROM fact_coupon_redemptions "
            f"WHERE user_id = '{esc(user_id)}' AND coupon_code = '{esc(code.strip().upper())}' "
            f"AND deleted = false LIMIT 1"
        )
        if prior:
            raise ValueError("Ya usaste este cupón")

    audience = str(_audience_type or "public").lower()
    if audience == "new_users":
        if not user_id or not await _is_new_user(user_id):
            raise ValueError("Este cupón es solo para cuentas nuevas (sin compras previas)")
    elif audience == "assigned":
        if not user_id or not await _is_assigned(code, user_id):
            raise ValueError("Este cupón no está asignado a tu cuenta")

    st_scope, sv_scope = scope_mod.normalize(_scope_type, _scope_value, _product_scope)

    dtype_s = str(dtype or "pct").lower()
    dval_f = float(dval or 0)
    sub = max(0.0, float(subtotal))
    base_amount = sub
    if items and st_scope != "all":
        base_amount = await _eligible_subtotal(items, st_scope, sv_scope)
        if base_amount <= 0:
            raise ValueError("El cupón no aplica a los productos de tu carrito")

    if dtype_s == "fixed":
        applied = min(dval_f, base_amount)
    else:
        applied = round(base_amount * (dval_f / 100.0), 2)
        applied = min(applied, base_amount)

    if applied <= 0:
        raise ValueError("El cupón no aplica a este carrito")

    return CouponResult(
        code=str(code_v).upper(),
        discount_type=dtype_s,
        discount_value=dval_f,
        discount_applied=round(applied, 2),
        max_uses=max_u,
        uses_count=used,
        valid_from=vf,
        valid_until=vu,
        status=status_s,
    )


async def redeem_coupon(
    code: str,
    user_id: str,
    order_id: str,
    discount_applied: float,
    uses_count: int,
    discount_type: str,
    discount_value: float,
    max_uses: int,
    valid_from: int,
    valid_until: int,
) -> str:
    now_ms = int(time.time() * 1000)
    rid = uuid.uuid4().hex[:15]
    safe = code.upper()

    await kafka_send("fact_coupon_redemptions", rid, {
        "redemption_id": rid,
        "coupon_code": safe,
        "user_id": user_id,
        "order_id": order_id,
        "discount_applied": round(discount_applied, 2),
        "created_at": now_ms,
        "deleted": False,
    })

    row = await _fetch_coupon_row(safe)
    payload = {
        "coupon_code": safe,
        "discount_type": discount_type,
        "discount_value": discount_value,
        "max_uses": max_uses,
        "uses_count": uses_count + 1,
        "valid_from": valid_from or now_ms,
        "valid_until": valid_until or 0,
        "deleted": False,
    }
    if row:
        payload.update({
            "status": str(row[8] or "active"),
            "created_by": str(row[9] or ""),
            "created_at": int(row[10] or now_ms),
            "approved_by": str(row[11] or ""),
            "approved_at": int(row[12] or 0),
            "rejection_reason": str(row[13] or ""),
            "is_launch_discount": bool(row[14]) if row[14] is not None else False,
            "product_scope": str(row[15] or ""),
            "scope_type": str(row[16] or "") if len(row) > 16 else "",
            "scope_value": str(row[17] or "") if len(row) > 17 else "",
            "audience_type": str(row[18] or "public") if len(row) > 18 else "public",
        })
        max_u = int(max_uses or 0)
        if max_u > 0 and payload["uses_count"] >= max_u:
            payload["status"] = "exhausted"
    else:
        payload.update({
            "status": "active",
            "created_by": "",
            "created_at": now_ms,
            "approved_by": "",
            "approved_at": 0,
            "rejection_reason": "",
            "is_launch_discount": False,
            "product_scope": "",
            "scope_type": "",
            "scope_value": "",
            "audience_type": "public",
        })

    await kafka_send("fact_coupons", safe, payload)
    return rid
