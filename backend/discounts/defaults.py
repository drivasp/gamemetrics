"""Valores iniciales de configuración (solo para seed / fallback Pinot vacío)."""
from __future__ import annotations

CONFIG_KEY = "global"

# Usado únicamente al sembrar o cuando Pinot no tiene fila aún.
INITIAL_DISCOUNT_CONFIG: dict[str, bool | float | int] = {
    "min_discount_pct": 10,
    "max_discount_pct": 95,
    "max_launch_discount_pct": 40,
    "cooldown_days": 30,
    "min_duration_days": 1,
    "max_duration_days": 14,
    "price_floor": 1.99,
    "block_price_change_when_active": True,
    "require_approval_all": True,
    "auto_approve_below_pct": 0,
}

CONFIG_FIELDS = tuple(INITIAL_DISCOUNT_CONFIG.keys())
