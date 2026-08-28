"""Motor de validación de propuestas de descuento — lee SIEMPRE de config editable."""
from __future__ import annotations

import time
from typing import Any

from shared.auth_deps import esc
from shared.cliente_pinot import pinot_query
from tienda.precio import calc_price, resolve_price

ACTIVE_STATUSES = ("pending_approval", "approved", "active")


def _parse_product_scope(scope: str) -> list[str]:
    raw = (scope or "").strip()
    if not raw or raw == "*":
        return []
    return [p.strip() for p in raw.split(",") if p.strip()]


def _duration_days(valid_from: int, valid_until: int) -> float:
    if not valid_until or not valid_from:
        return 0.0
    return max(0.0, (valid_until - valid_from) / (24 * 60 * 60 * 1000))


def _final_price(base: float, discount_type: str, discount_value: float) -> float:
    if discount_type == "fixed":
        return max(0.0, round(base - discount_value, 2))
    return max(0.0, round(base * (1 - discount_value / 100.0), 2))


async def _get_game_metrics(product_id: str) -> tuple[float, float]:
    rows = await pinot_query(
        f"SELECT rating, metacritic FROM fact_videogames "
        f"WHERE id = '{esc(product_id)}' ORDER BY semana DESC LIMIT 1"
    )
    if not rows:
        return 0.0, 0.0
    return float(rows[0][0] or 0), float(rows[0][1] or 0)


async def _product_base_price(product_id: str) -> float:
    rating, metacritic = await _get_game_metrics(product_id)
    if rating == 0.0 and metacritic == 0.0:
        return 0.0
    price, _, _ = await resolve_price(product_id, rating, metacritic)
    return price if price > 0 else calc_price(rating, metacritic)


async def _has_price_change_in_progress(product_id: str) -> bool:
    rows = await pinot_query(
        f"SELECT base_price FROM fact_price_catalog "
        f"WHERE product_id = '{esc(product_id)}' AND region_code = 'US' "
        f"ORDER BY semana DESC LIMIT 5"
    )
    if len(rows) < 2:
        return False
    prices = {round(float(r[0]), 2) for r in rows}
    return len(prices) > 1


async def _last_discount_end_ms(product_id: str) -> int | None:
    rows = await pinot_query(
        f"SELECT valid_until FROM fact_coupons "
        f"WHERE deleted = false AND status IN ('approved', 'active', 'expired', 'exhausted') "
        f"AND (product_scope = '{esc(product_id)}' "
        f"OR product_scope LIKE '%{esc(product_id)}%') "
        f"ORDER BY valid_until DESC LIMIT 1"
    )
    if not rows or not rows[0][0]:
        return None
    return int(rows[0][0])


async def _has_overlapping_discount(
    product_id: str,
    valid_from: int,
    valid_until: int,
    exclude_code: str | None = None,
) -> bool:
    exclude = f" AND coupon_code != '{esc(exclude_code.upper())}'" if exclude_code else ""
    rows = await pinot_query(
        f"SELECT coupon_code FROM fact_coupons "
        f"WHERE deleted = false "
        f"AND status IN ('pending_approval', 'approved', 'active') "
        f"AND (product_scope = '{esc(product_id)}' "
        f"OR product_scope LIKE '%{esc(product_id)}%') "
        f"AND valid_from <= {valid_until} AND valid_until >= {valid_from} "
        f"{exclude} LIMIT 1"
    )
    return bool(rows)


async def validate_discount_proposal(
    *,
    coupon_code: str,
    discount_type: str,
    discount_value: float,
    valid_from: int,
    valid_until: int,
    product_scope: str,
    is_launch_discount: bool,
    config: dict[str, Any],
    exclude_code: str | None = None,
    subtotal_hint: float | None = None,
) -> list[str]:
    errors: list[str] = []
    dtype = (discount_type or "pct").lower()
    dval = float(discount_value)
    min_pct = float(config["min_discount_pct"])
    max_pct = float(config["max_discount_pct"])
    launch_max = float(config["max_launch_discount_pct"])
    cooldown = int(config["cooldown_days"])
    min_dur = int(config["min_duration_days"])
    max_dur = int(config["max_duration_days"])
    floor = float(config["price_floor"])

    if not valid_until:
        errors.append(
            f"Rechazado: la vigencia es obligatoria (máximo {max_dur} días)"
        )
        return errors

    if valid_until <= valid_from:
        errors.append("Rechazado: la fecha de fin debe ser posterior al inicio")
        return errors

    duration = _duration_days(valid_from, valid_until)
    if duration < min_dur:
        errors.append(
            f"Rechazado: la duración de {duration:.1f} días es menor al mínimo permitido ({min_dur} días)"
        )
    if duration > max_dur:
        errors.append(
            f"Rechazado: la duración de {duration:.1f} días supera el máximo permitido ({max_dur} días)"
        )

    if dtype == "pct":
        if dval < min_pct:
            errors.append(
                f"Rechazado: el descuento del {dval:g}% está por debajo del mínimo permitido ({min_pct:g}%)"
            )
        if dval > max_pct:
            errors.append(
                f"Rechazado: el descuento del {dval:g}% supera el máximo permitido ({max_pct:g}%)"
            )
        if is_launch_discount and dval > launch_max:
            errors.append(
                f"Rechazado: el descuento de lanzamiento del {dval:g}% supera el máximo permitido ({launch_max:g}%)"
            )
        if subtotal_hint is not None and subtotal_hint > 0:
            applied = round(subtotal_hint * (dval / 100.0), 2)
            if applied <= 0:
                errors.append("Rechazado: el descuento resultante sería cero o negativo")
            if applied > subtotal_hint:
                errors.append("Rechazado: el descuento no puede superar el subtotal (100%)")
    elif dtype == "fixed":
        if dval <= 0:
            errors.append("Rechazado: el descuento fijo debe ser mayor que cero")
        if subtotal_hint is not None and dval > subtotal_hint:
            errors.append("Rechazado: el descuento fijo no puede superar el subtotal")
    else:
        errors.append(f"Rechazado: tipo de descuento inválido ({discount_type})")

    products = _parse_product_scope(product_scope)
    if not products:
        errors.append("Rechazado: debe indicar al menos un producto en el alcance")
        return errors

    now_ms = int(time.time() * 1000)
    for pid in products:
        base = await _product_base_price(pid)
        if base <= 0:
            errors.append(f"Rechazado: no se encontró precio base para el producto {pid}")
            continue

        final = _final_price(base, dtype, dval)
        if final < floor:
            errors.append(
                f"Rechazado: el precio final ${final:.2f} del producto {pid} "
                f"quedaría por debajo del piso permitido (${floor:.2f})"
            )

        last_end = await _last_discount_end_ms(pid)
        if last_end and now_ms < last_end + cooldown * 24 * 60 * 60 * 1000:
            errors.append(
                f"Rechazado: el producto {pid} está en período de enfriamiento "
                f"({cooldown} días desde el último descuento)"
            )

        if await _has_overlapping_discount(pid, valid_from, valid_until, exclude_code):
            errors.append(
                f"Rechazado: ya existe un descuento activo o programado para el producto {pid}"
            )

        if config.get("block_price_change_when_active"):
            if await _has_price_change_in_progress(pid):
                errors.append(
                    f"Rechazado: hay un cambio de precio en curso para el producto {pid}"
                )

    return errors
