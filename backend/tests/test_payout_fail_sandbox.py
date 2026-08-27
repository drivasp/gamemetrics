"""Smoke: payout sandbox_fail no debita y es idempotente por reference."""
from __future__ import annotations

import asyncio
import os
import sys
import types

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

async def _noop(*a, **k):
    return True


if "shared.kafka_producer" not in sys.modules:
    _kp = types.ModuleType("shared.kafka_producer")
    _kp.kafka_send = _noop
    sys.modules["shared.kafka_producer"] = _kp

if "shared.auth_deps" not in sys.modules:
    _ad = types.ModuleType("shared.auth_deps")
    _ad.esc = lambda s: str(s).replace("'", "")
    sys.modules["shared.auth_deps"] = _ad

if "shared.cliente_pinot" not in sys.modules:
    _cp = types.ModuleType("shared.cliente_pinot")

    async def _pinot(*a, **k):
        return []

    _cp.pinot_query = _pinot
    sys.modules["shared.cliente_pinot"] = _cp

from checkout import partner_payouts as pp  # noqa: E402
import fraud.service as fs  # noqa: E402


async def fake_balance(pid):
    return {
        "balance_available": 500.0,
        "balance_pending": 0.0,
        "hold_days": 0,
        "payout_min_usd": float(getattr(pp, "PAYOUT_MIN_USD", 1)),
    }


async def empty_payouts(partner_id, limit=100):
    return [p for p in pp._PAYOUT_CACHE.values() if p.get("partner_id") == partner_id]


class _AllowFraud:
    def evaluate(self, **k):
        return {"action": "allow", "reason": "ok", "risk_score": 0}


async def main():
    # Parches locales al test (no stubear fraud.service / partner_ledger globales).
    prev_fraud = fs.FraudDetectionService
    prev_bal = getattr(pp, "partner_balance", None)
    prev_list = getattr(pp, "list_partner_payouts", None)
    prev_kafka = getattr(pp, "kafka_send", None)
    try:
        fs.FraudDetectionService = _AllowFraud  # type: ignore
        pp.partner_balance = fake_balance
        pp.list_partner_payouts = empty_payouts
        pp.kafka_send = _noop
        pp._PAYOUT_CACHE.clear()
        pp._PAYOUTS_BY_PARTNER.clear()

        row = await pp.create_payout(
            partner_id="p1",
            amount=50,
            created_by="admin",
            method="sandbox_fail",
            reference="fail-1",
        )
        assert row["status"] == "failed", row
        assert row["paid_at"] == 0

        row2 = await pp.create_payout(
            partner_id="p1",
            amount=50,
            created_by="admin",
            method="sandbox_fail",
            reference="fail-1",
        )
        assert row2["payout_id"] == row["payout_id"], (row, row2)
    finally:
        fs.FraudDetectionService = prev_fraud  # type: ignore
        if prev_bal is not None:
            pp.partner_balance = prev_bal
        if prev_list is not None:
            pp.list_partner_payouts = prev_list
        if prev_kafka is not None:
            pp.kafka_send = prev_kafka


def test_payout_sandbox_fail_no_debit_and_idempotent():
    asyncio.run(main())


if __name__ == "__main__":
    asyncio.run(main())
    print("PASS payout_sandbox_fail_no_debit_and_idempotent")
