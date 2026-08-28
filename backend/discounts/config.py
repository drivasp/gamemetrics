"""Configuración global editable de reglas de descuento."""
from __future__ import annotations

import time
import uuid
from typing import Any

from shared.auth_deps import esc
from shared.cliente_pinot import pinot_query
from shared.kafka_producer import kafka_send

from discounts.defaults import CONFIG_FIELDS, CONFIG_KEY, INITIAL_DISCOUNT_CONFIG

_cache: dict[str, Any] | None = None
_cache_ts: float = 0.0
_CACHE_TTL_SEC = 30.0


def _coerce_config(raw: dict[str, Any]) -> dict[str, Any]:
    cfg: dict[str, Any] = {}
    for key in CONFIG_FIELDS:
        val = raw.get(key, INITIAL_DISCOUNT_CONFIG[key])
        if key == "block_price_change_when_active" or key == "require_approval_all":
            cfg[key] = bool(val) if not isinstance(val, bool) else val
        elif key in ("cooldown_days", "min_duration_days", "max_duration_days", "auto_approve_below_pct"):
            cfg[key] = int(val)
        else:
            cfg[key] = float(val)
    return cfg


def validate_config_values(cfg: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    min_pct = float(cfg["min_discount_pct"])
    max_pct = float(cfg["max_discount_pct"])
    launch_pct = float(cfg["max_launch_discount_pct"])
    min_dur = int(cfg["min_duration_days"])
    max_dur = int(cfg["max_duration_days"])
    floor = float(cfg["price_floor"])
    auto_pct = int(cfg["auto_approve_below_pct"])

    if not (0 <= min_pct <= 100):
        errors.append("min_discount_pct debe estar entre 0 y 100")
    if not (0 <= max_pct <= 100):
        errors.append("max_discount_pct debe estar entre 0 y 100")
    if min_pct >= max_pct:
        errors.append("min_discount_pct debe ser menor que max_discount_pct")
    if not (0 <= launch_pct <= 100):
        errors.append("max_launch_discount_pct debe estar entre 0 y 100")
    if launch_pct > max_pct:
        errors.append("max_launch_discount_pct no puede superar max_discount_pct")
    if int(cfg["cooldown_days"]) <= 0:
        errors.append("cooldown_days debe ser mayor que 0")
    if min_dur <= 0 or max_dur <= 0:
        errors.append("min_duration_days y max_duration_days deben ser mayores que 0")
    if min_dur > max_dur:
        errors.append("min_duration_days no puede ser mayor que max_duration_days")
    if floor <= 0:
        errors.append("price_floor debe ser mayor que 0")
    if not (0 <= auto_pct <= 100):
        errors.append("auto_approve_below_pct debe estar entre 0 y 100")
    return errors


async def _query_config_from_pinot() -> dict[str, Any] | None:
    rows = await pinot_query(
        f"SELECT config_key, min_discount_pct, max_discount_pct, max_launch_discount_pct, "
        f"cooldown_days, min_duration_days, max_duration_days, price_floor, "
        f"block_price_change_when_active, require_approval_all, auto_approve_below_pct, "
        f"updated_by, updated_at "
        f"FROM fact_discount_config "
        f"WHERE config_key = '{esc(CONFIG_KEY)}' AND deleted = false "
        f"ORDER BY updated_at DESC LIMIT 1"
    )
    if not rows:
        return None
    r = rows[0]
    return _coerce_config({
        "config_key": r[0],
        "min_discount_pct": r[1],
        "max_discount_pct": r[2],
        "max_launch_discount_pct": r[3],
        "cooldown_days": r[4],
        "min_duration_days": r[5],
        "max_duration_days": r[6],
        "price_floor": r[7],
        "block_price_change_when_active": r[8],
        "require_approval_all": r[9],
        "auto_approve_below_pct": r[10],
        "updated_by": r[11] or "",
        "updated_at": int(r[12] or 0),
    })


async def get_discount_config(*, force_refresh: bool = False) -> dict[str, Any]:
    global _cache, _cache_ts
    now = time.time()
    if not force_refresh and _cache and (now - _cache_ts) < _CACHE_TTL_SEC:
        return dict(_cache)

    try:
        row = await _query_config_from_pinot()
    except Exception:
        row = None

    if row:
        _cache = row
        _cache_ts = now
        return dict(row)

    seeded = _coerce_config(dict(INITIAL_DISCOUNT_CONFIG))
    seeded["config_key"] = CONFIG_KEY
    seeded["updated_by"] = "system"
    seeded["updated_at"] = int(time.time() * 1000)
    _cache = seeded
    _cache_ts = now
    return dict(seeded)


async def update_discount_config(
    updates: dict[str, Any],
    user_id: str,
) -> dict[str, Any]:
    current = await get_discount_config(force_refresh=True)
    merged = _coerce_config({**current, **updates})
    errors = validate_config_values(merged)
    if errors:
        raise ValueError("; ".join(errors))

    now_ms = int(time.time() * 1000)
    for field in CONFIG_FIELDS:
        old_val = current.get(field)
        new_val = merged[field]
        if old_val != new_val:
            await _audit_config_change(user_id, field, old_val, new_val, now_ms)

    payload = {
        "config_key": CONFIG_KEY,
        **{k: merged[k] for k in CONFIG_FIELDS},
        "updated_by": user_id,
        "updated_at": now_ms,
        "deleted": False,
    }
    await kafka_send("fact_discount_config", CONFIG_KEY, payload)

    global _cache, _cache_ts
    merged["updated_by"] = user_id
    merged["updated_at"] = now_ms
    _cache = merged
    _cache_ts = time.time()
    return dict(merged)


async def _audit_config_change(
    user_id: str,
    parameter: str,
    old_value: Any,
    new_value: Any,
    ts_ms: int,
) -> None:
    audit_id = uuid.uuid4().hex[:15]
    await kafka_send("fact_discount_config_audit", audit_id, {
        "audit_id": audit_id,
        "config_key": CONFIG_KEY,
        "parameter_name": parameter,
        "old_value": str(old_value),
        "new_value": str(new_value),
        "changed_by": user_id,
        "changed_at": ts_ms,
        "deleted": False,
    })


async def list_config_audit(limit: int = 50) -> list[dict[str, Any]]:
    rows = await pinot_query(
        f"SELECT audit_id, parameter_name, old_value, new_value, changed_by, changed_at "
        f"FROM fact_discount_config_audit "
        f"WHERE config_key = '{esc(CONFIG_KEY)}' AND deleted = false "
        f"ORDER BY changed_at DESC LIMIT {int(limit)}"
    )
    return [
        {
            "audit_id": r[0],
            "parameter_name": r[1],
            "old_value": r[2],
            "new_value": r[3],
            "changed_by": r[4],
            "changed_at": int(r[5] or 0),
        }
        for r in rows
    ]
