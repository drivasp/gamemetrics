"""
Aislamiento de estado financiero entre tests.

No toca lógica de negocio del ledger/wallet/marketplace: solo apunta
FINANCIAL_LEDGER_PATH a una DB fresca y limpia cachés in-memory.
"""
from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Any


def _unlink_quiet(path: Path) -> None:
    for candidate in (path, Path(str(path) + "-wal"), Path(str(path) + "-shm")):
        try:
            if candidate.exists():
                candidate.unlink()
        except OSError:
            pass


def reset_financial_isolation(base_dir: Path | str | None = None) -> Path:
    """
    Deja ledger SQLite + marketplace SQLite vacíos y limpia cachés en memoria.
    Cada llamada usa un directorio propio (tmp) salvo que se pase base_dir.
    """
    root = Path(base_dir) if base_dir is not None else Path(
        tempfile.mkdtemp(prefix="gm_iso_")
    )
    root.mkdir(parents=True, exist_ok=True)
    ledger = root / "ledger.sqlite3"
    os.environ["FINANCIAL_LEDGER_PATH"] = str(ledger)

    import ledger.sqlite_store as ls

    _unlink_quiet(ledger)
    ls._INITIALIZED = False
    ls.init_ledger()

    try:
        from marketplace import durable_store as mstore

        mstore._INITIALIZED = False
        mp = Path(mstore._db_path())
        _unlink_quiet(mp)
        mstore.init_marketplace_store()
    except Exception:
        pass

    _clear_inmemory_caches()
    _restore_marketplace_wallet_bindings()
    return root


def _restore_marketplace_wallet_bindings() -> None:
    """Evita que fakes de un archivo de test contaminen el wallet real del siguiente."""
    try:
        import marketplace.service as market
        from wallet.servicio import apply_transaction, get_balance

        market.apply_transaction = apply_transaction
        market.get_balance = get_balance
    except Exception:
        pass


def _clear_inmemory_caches() -> None:
    caches: list[tuple[str, str]] = [
        ("checkout.partner_ledger", "_LEDGER_CACHE"),
        ("checkout.partner_ledger", "_CACHE_BY_PARTNER"),
        ("checkout.partner_payouts", "_PAYOUT_CACHE"),
        ("checkout.partner_payouts", "_PAYOUTS_BY_PARTNER"),
        ("checkout.partner_payouts", "_CONNECT_CACHE"),
        ("checkout.financial_audit", "_AUDIT"),
        ("checkout.saas_billing", "_SUB_CACHE"),
        ("checkout.saas_billing", "_BRAND_CACHE"),
        ("checkout.saas_billing", "_FEAT_CACHE"),
        ("auth.roles", "_ROLE_CACHE"),
        ("regional.router", "_LOCALE_CACHE"),
        ("security.rate_limit", "_BUCKETS"),
        ("fraud.service", "_EVENTS"),
        ("fraud.service", "_FAILED"),
        ("fraud.service", "_REFUNDS"),
        ("fraud.service", "_PAYOUT_ATTEMPTS"),
        ("fraud.service", "_LOG"),
    ]
    import sys

    for mod_name, attr in caches:
        mod = sys.modules.get(mod_name)
        if mod is None:
            continue
        obj: Any = getattr(mod, attr, None)
        if hasattr(obj, "clear"):
            try:
                obj.clear()
            except Exception:
                pass


def run_coro(coro):
    """Ejecuta una corrutina de forma aislada (evita event loop cerrado / never awaited)."""
    import asyncio

    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)
    # Ya hay loop (raro en estos tests): crear task no aplica; usar nest vía new loop en thread
    import concurrent.futures

    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        return pool.submit(asyncio.run, coro).result()
