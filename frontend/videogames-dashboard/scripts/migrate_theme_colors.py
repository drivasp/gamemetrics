#!/usr/bin/env python3
"""One-off SCSS color migration to theme CSS variables."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "src"

# Brand / semantic — same in both themes (map to existing :root tokens)
BRAND = {
    "#6366f1": "var(--accent)",
    "#a78bfa": "var(--accent-secondary)",
    "#a5b4fc": "var(--accent-secondary)",
    "#c7d2fe": "var(--accent-secondary)",
    "#06b6d4": "var(--brand-data)",
    "#67e8f9": "var(--brand-data)",
    "#10b981": "var(--positive)",
    "#22c55e": "var(--positive)",
    "#34d399": "var(--positive)",
    "#4ade80": "var(--positive)",
    "#ef4444": "var(--negative)",
    "#f87171": "var(--negative)",
    "#dc2626": "var(--negative)",
    "#fecaca": "var(--negative)",
    "#fca5a5": "var(--negative)",
    "#f59e0b": "var(--warning)",
    "#fbbf24": "var(--warning)",
    "#fcd34d": "var(--warning)",
    "#f5a623": "var(--warning)",
    "#e94560": "var(--auth-accent)",
    "#c73652": "var(--auth-accent)",
    "#c72d47": "var(--auth-accent)",
    "#66c0f4": "var(--steam-accent)",
    "#1a9fff": "var(--steam-accent)",
    "#1b8fd6": "var(--steam-accent)",
    "#beee11": "var(--steam-price)",
    "#4c6b22": "var(--steam-sale-green)",
    "#75b022": "var(--steam-cta-green)",
    "#06bfff": "var(--steam-cta-blue)",
    "#2d73ff": "var(--steam-cta-blue-dark)",
    "#c45500": "var(--steam-orange-badge)",
    "#a33d00": "var(--steam-orange-badge)",
    "#00d4aa": "var(--price-free)",
    "#0078f2": "var(--steam-cta-blue-dark)",
    "#66b3ff": "var(--steam-accent)",
    "#a0a0b0": "var(--auth-text-secondary)",
    "#16213e": "var(--auth-bg-secondary)",
    "#16202d": "var(--auth-bg-secondary)",
    "#0f1923": "var(--auth-bg-primary)",
    "#0e141b": "var(--auth-bg-primary)",
    "#ff6b6b": "var(--steam-negative)",
    "#f5c518": "var(--warning)",
    "#4f46e5": "var(--accent)",
    "#4338ca": "var(--accent)",
    "#7c3aed": "var(--accent-secondary)",
    "#588a1b": "var(--steam-cta-green)",
    "#3d6a8f": "var(--steam-bg-tertiary)",
    "#4b5563": "var(--text-secondary)",
    "#121218": "var(--bg-primary)",
    "#e8e8ef": "var(--text-primary)",
    "#d1d5db": "var(--text-secondary)",
    "#b0b5c0": "var(--text-secondary)",
    "#1a1a24": "var(--bg-tertiary)",
    "#131314": "var(--auth-bg-primary)",
    "#e3e3e3": "var(--auth-text-primary)",
    "#3c3c3c": "var(--auth-border-color)",
    "#a8b8c8": "var(--steam-text-secondary)",
    "#6ee7b7": "var(--positive)",
    "#a4d7f5": "var(--steam-accent)",
    "#ffd9b0": "var(--warning)",
    "#ff7b00": "var(--steam-orange-badge)",
    "#3ddc84": "var(--positive)",
    "#e5a813": "var(--warning)",
    "#c4b5fd": "var(--accent-secondary)",
    "#2a1f00": "var(--bg-tertiary)",
    "#14532d": "var(--status-ok-badge-bg)",
    "#4f52d4": "var(--accent)",
    "#1e3a5f": "var(--status-running-badge-bg)",
    "#60a5fa": "var(--status-running-text)",
    "#3b1111": "var(--status-error-badge-bg)",
    "#444": "var(--text-muted)",
    "#7f1d1d": "var(--status-error-badge-bg)",
    "#991b1b": "var(--status-error-border)",
    "#666": "var(--text-muted)",
    "#e5e7eb": "var(--text-primary)",
    "#ff7a8e": "var(--auth-accent)",
    "#1a3a5c": "var(--auth-border-color)",
    "#1a3d1a": "var(--status-ok-badge-bg)",
    "#3d2a2a": "var(--status-error-badge-bg)",
    "#ff9b9b": "var(--negative)",
    "#3d3a1a": "var(--status-running-badge-bg)",
    "#e6c35c": "var(--warning)",
    "#4c1f1f": "var(--status-error-badge-bg)",
    "#5865f2": "#5865f2",
}

ADMIN = {
    "#0f0f1a": "var(--bg-primary)",
    "#1a1a2e": "var(--bg-secondary)",
    "#22223a": "var(--bg-tertiary)",
    "#2a2a3e": "var(--border-color)",
    "#2f2f57": "var(--border-color)",
    "#e0e0e0": "var(--text-primary)",
    "#aaa": "var(--text-secondary)",
    "#888": "var(--text-muted)",
    "#777": "var(--text-muted)",
    "#555": "var(--text-secondary)",
    "#9ca3af": "var(--text-muted)",
    "#6b7280": "var(--text-muted)",
    "#fff": "var(--text-primary)",
    "#ffffff": "var(--text-primary)",
}

STEAM = {
    **BRAND,
    "#171a21": "var(--steam-bg-primary)",
    "#1b2838": "var(--steam-bg-secondary)",
    "#2a475e": "var(--steam-border-color)",
    "#3d5a73": "var(--steam-border-color)",
    "#3d4450": "var(--steam-border-color)",
    "#c7d5e0": "var(--steam-text-secondary)",
    "#8f98a0": "var(--steam-text-muted)",
    "#0f0f1a": "var(--steam-bg-primary)",
    "#1a1a2e": "var(--steam-bg-secondary)",
    "#22223a": "var(--steam-bg-tertiary)",
    "#2a2a3e": "var(--steam-border-color)",
    "#e0e0e0": "var(--steam-text-primary)",
    "#fff": "var(--steam-text-primary)",
    "#ffffff": "var(--steam-text-primary)",
    "#aaa": "var(--steam-text-secondary)",
    "#888": "var(--steam-text-muted)",
    "#000": "var(--steam-bg-primary)",
    "#000000": "var(--steam-bg-primary)",
}

AUTH = {
    **BRAND,
    "#0f0f0f": "var(--auth-bg-primary)",
    "#0a0a14": "var(--auth-bg-primary)",
    "#16213e": "var(--auth-bg-secondary)",
    "#0f3460": "var(--auth-border-color)",
    "#1a3a5c": "var(--auth-border-color)",
    "#1a1a2e": "var(--auth-bg-secondary)",
    "#2a2a3e": "var(--auth-border-color)",
    "#e0e0e0": "var(--auth-text-primary)",
    "#fff": "var(--auth-text-primary)",
    "#ffffff": "var(--auth-text-primary)",
    "#aaa": "var(--auth-text-secondary)",
    "#a0a0b0": "var(--auth-text-secondary)",
    "#888": "var(--auth-text-secondary)",
    "#c7d5e0": "var(--auth-text-primary)",
    "#8f98a0": "var(--auth-text-secondary)",
}

STEAM_PATHS = (
    "store/", "cart/", "payment/", "wallet/", "library/", "gifts/",
    "friends/", "family/", "partner/", "support/", "achievements/",
    "shared/simulated-card/",
)

AUTH_PATHS = ("auth/", "account/", "about/")

ADMIN_PATHS = (
    "dashboard/", "empresa/", "dimensiones/", "marketing/", "admin/",
    "games-list/",
)

SKIP_FILES = {
    "styles.scss",  # migrated manually
}


def pick_map(rel: str) -> dict[str, str]:
    r = rel.replace("\\", "/").lower()
    if any(p in r for p in STEAM_PATHS):
        return STEAM
    if any(p in r for p in AUTH_PATHS):
        return AUTH
    if any(p in r for p in ADMIN_PATHS):
        return {**ADMIN, **BRAND}
    if "reports/" in r:
        return {**ADMIN, **BRAND}
    return {**ADMIN, **BRAND}


def replace_hex(content: str, mapping: dict[str, str]) -> tuple[str, int]:
    count = 0
    # longest keys first to avoid partial matches
    for hex_val in sorted(mapping, key=len, reverse=True):
        pattern = re.compile(re.escape(hex_val), re.IGNORECASE)
        new_content, n = pattern.subn(mapping[hex_val], content)
        if n:
            count += n
            content = new_content
    return content, count


def migrate_file(path: Path) -> int:
    rel = str(path.relative_to(ROOT))
    if path.name in SKIP_FILES:
        return 0
    text = path.read_text(encoding="utf-8")
    mapping = pick_map(rel)
    new_text, n = replace_hex(text, mapping)
    if new_text != text:
        path.write_text(new_text, encoding="utf-8", newline="\n")
    return n


def main() -> None:
    total = 0
    files = 0
    for scss in sorted(ROOT.rglob("*.scss")):
        n = migrate_file(scss)
        if n:
            files += 1
            total += n
            print(f"{n:4d}  {scss.relative_to(ROOT)}")
    print(f"\nReplaced {total} hex literals in {files} files.")


if __name__ == "__main__":
    main()
