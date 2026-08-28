"""Tests gobernanza de descuentos — RBAC y validación de config."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from auth.permissions import ROLES, role_has_permission  # noqa: E402
from discounts.config import validate_config_values  # noqa: E402
from discounts.defaults import INITIAL_DISCOUNT_CONFIG  # noqa: E402
from discounts.governance import _should_auto_approve, is_redeemable_status  # noqa: E402


def test_marketing_role_exists():
    assert "marketing" in ROLES


def test_discount_permissions():
    assert role_has_permission("marketing", "discount.propose")
    assert role_has_permission("marketing", "discount.approve") is False
    assert role_has_permission("finance", "discount.approve")
    assert role_has_permission("finance", "discount.config") is False
    assert role_has_permission("admin", "discount.propose")
    assert role_has_permission("admin", "discount.approve")
    assert role_has_permission("admin", "discount.config")


def test_config_validation_rejects_incoherent():
    bad = dict(INITIAL_DISCOUNT_CONFIG)
    bad["min_discount_pct"] = 90
    bad["max_discount_pct"] = 50
    errors = validate_config_values(bad)
    assert any("min_discount_pct" in e for e in errors)


def test_auto_approve_only_below_threshold():
    cfg = dict(INITIAL_DISCOUNT_CONFIG)
    cfg["auto_approve_below_pct"] = 15
    assert _should_auto_approve(cfg, "pct", 10) is True
    assert _should_auto_approve(cfg, "pct", 20) is False


def test_redeemable_statuses():
    assert is_redeemable_status("active")
    assert is_redeemable_status("approved")
    assert is_redeemable_status("pending_approval") is False
    assert is_redeemable_status(None) is True


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("OK discount governance tests")
