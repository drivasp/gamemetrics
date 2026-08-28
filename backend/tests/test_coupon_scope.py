"""Tests del targeting estructurado de cupones (scope) — matching EXACTO.

Cubre el bug histórico del LIKE: 'game-1' NO debe casar con 'game-10'.
Son funciones puras (no tocan Pinot)."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from discounts import scope  # noqa: E402


def test_parse_products():
    assert scope.parse_products("game-1, game-2 , game-3") == ["game-1", "game-2", "game-3"]
    assert scope.parse_products("*") == []
    assert scope.parse_products("") == []


def test_products_matching_is_exact():
    # El bug del LIKE hacía que game-1 casara con game-10. Ya no.
    assert scope.covers_product("products", "game-1", "game-1", [], []) is True
    assert scope.covers_product("products", "game-1", "game-10", [], []) is False
    assert scope.covers_product("products", "game-1,game-2", "game-2", [], []) is True
    assert scope.covers_product("products", "game-1,game-2", "game-3", [], []) is False


def test_all_scope_covers_everything():
    assert scope.covers_product("all", "", "cualquier-id", [], []) is True


def test_genre_and_platform_membership():
    assert scope.covers_product("genre", "Action", "g1", ["Action", "RPG"], []) is True
    assert scope.covers_product("genre", "Indie", "g1", ["Action", "RPG"], []) is False
    assert scope.covers_product("platform", "PC", "g1", [], ["PC", "PlayStation 5"]) is True
    assert scope.covers_product("platform", "Xbox", "g1", [], ["PC", "PlayStation 5"]) is False


def test_normalize_legacy_fallback():
    assert scope.normalize("", "", "*") == ("all", "")
    assert scope.normalize("", "", "") == ("all", "")
    assert scope.normalize("", "", "game-1,game-2") == ("products", "game-1,game-2")
    assert scope.normalize("genre", "Action", "ignored") == ("genre", "Action")
    assert scope.normalize("all", "x", "game-9") == ("all", "")


def test_to_product_scope_roundtrip():
    assert scope.to_product_scope("products", "game-1,game-2") == "game-1,game-2"
    assert scope.to_product_scope("all", "") == "*"
    assert scope.to_product_scope("genre", "Action") == "genre:Action"


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"PASS {name}")
    print("OK coupon scope tests")
