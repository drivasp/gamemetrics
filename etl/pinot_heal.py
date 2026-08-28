"""
Prevención/auto-reparación del race de Pinot 1.0 al recrear tablas REALTIME.

Contexto (incidente real de login): borrar+recrear una tabla REALTIME demasiado
rápido deja al pinot-server con el TableDataManager viejo APAGADO en su mapa
interno. Cuando el controller le asigna el segmento consuming nuevo
(OFFLINE->CONSUMING), el server falla con "Table data manager is already shut
down" y el segmento queda en ERROR. Las queries devuelven errorCode 305
(segments unavailable) y, p.ej., /auth/login cae con 503 sobre fact_users.

Dos mecanismos:
  1) wait_table_gone(): tras el DELETE, ESPERA a que la tabla desaparezca del
     external view antes de recrearla. Así el server alcanza a remover el data
     manager de su mapa antes de recibir el segmento nuevo -> evita el race en
     origen. Reemplaza al time.sleep(1) fijo que lo provocaba.
  2) heal_tables(): red de seguridad. Si algún segmento quedó en ERROR, lo
     resetea. Si tras el reset sigue en ERROR, el data manager quedó zombie en el
     server y hace falta 'docker restart pinot-server' (se avisa explícitamente).

El reset NO borra datos: el segmento realtime se re-consume desde Kafka.
"""
from __future__ import annotations

import os
import time

import requests

DEFAULT_CONTROLLER = os.getenv("PINOT_CONTROLLER", "http://pinot-controller:9000")


def _get_external_view(controller: str, table: str) -> dict | None:
    """external view de la tabla, o None si el controller no la reconoce (404)."""
    try:
        r = requests.get(f"{controller}/tables/{table}/externalview", timeout=15)
        if r.status_code != 200:
            return None
        return r.json() or {}
    except Exception:
        return None


def _realtime_states(ev: dict | None) -> dict[str, str]:
    """{segmento: estado} de la parte REALTIME. ERROR gana si algún server lo tiene así."""
    states: dict[str, str] = {}
    realtime = (ev or {}).get("REALTIME") or {}
    for seg, servers in realtime.items():
        vals = list((servers or {}).values())
        if any(v == "ERROR" for v in vals):
            states[seg] = "ERROR"
        elif vals:
            states[seg] = vals[0]
    return states


def wait_table_gone(table: str, *, controller: str | None = None, timeout_s: float = 30.0) -> bool:
    """Espera a que la tabla REALTIME desaparezca del external view tras el DELETE.

    Evita el race delete+recreate. Devuelve True si desapareció a tiempo; False si
    expiró (el caller puede continuar, solo pierde la garantía anti-race)."""
    controller = (controller or DEFAULT_CONTROLLER).rstrip("/")
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        ev = _get_external_view(controller, table)
        # None => tabla inexistente (404); {} o sin REALTIME => sin segmentos asignados
        if ev is None or not (ev.get("REALTIME") or {}):
            return True
        time.sleep(1)
    return False


def heal_table(table: str, *, controller: str | None = None,
               settle_s: float = 3.0, wait_s: float = 45.0) -> bool:
    """Detecta y resetea segmentos REALTIME en ERROR de `table`.

    Devuelve True si al final no queda ningún segmento en ERROR."""
    controller = (controller or DEFAULT_CONTROLLER).rstrip("/")
    time.sleep(settle_s)  # dar tiempo al OFFLINE->CONSUMING inicial
    errored = [s for s, st in _realtime_states(_get_external_view(controller, table)).items() if st == "ERROR"]
    if not errored:
        return True
    print(f"  [heal] {table}: {len(errored)} segmento(s) en ERROR -> reset")
    for seg in errored:
        try:
            r = requests.post(f"{controller}/segments/{table}_REALTIME/{seg}/reset", timeout=30)
            print(f"    reset {seg}: {r.status_code}")
        except Exception as exc:
            print(f"    reset {seg} FALLO: {exc}")
    deadline = time.time() + wait_s
    while time.time() < deadline:
        time.sleep(3)
        still = [s for s, st in _realtime_states(_get_external_view(controller, table)).items() if st == "ERROR"]
        if not still:
            print(f"  [heal] {table}: OK, sin segmentos en ERROR")
            return True
    print(f"  [heal] {table}: SIGUE en ERROR tras {wait_s:.0f}s. El data manager "
          f"quedo zombie en el server; ejecuta 'docker restart pinot-server' para recuperarlo.")
    return False


def heal_tables(tables: list[str], *, controller: str | None = None) -> list[str]:
    """Sana una lista de tablas. Devuelve las que siguen en ERROR."""
    return [t for t in tables if not heal_table(t, controller=controller)]
