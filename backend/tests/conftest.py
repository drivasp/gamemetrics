"""
Fixtures centrales de aislamiento para la suite financiera.

Causa raíz previa: no había limpieza entre archivos de test → ledger SQLite
y estado marketplace/cachés compartidos contaminaban asserts al correr juntos.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

_BACKEND = Path(__file__).resolve().parent.parent
# Insertar detrás de la stdlib ya cargada (evitar shadow de `locale`).
if str(_BACKEND) not in sys.path:
    sys.path.insert(0, str(_BACKEND))

from isolation_helpers import reset_financial_isolation  # noqa: E402

# Re-export para que suites locales unifiquen el mismo reset.
__all__ = ["reset_financial_isolation", "isolate_financial_state"]


@pytest.fixture(autouse=True)
def isolate_financial_state(tmp_path: Path):
    """Antes y después de cada test: ledger + marketplace + cachés limpios."""
    reset_financial_isolation(tmp_path / "before")
    yield
    reset_financial_isolation(tmp_path / "after")
