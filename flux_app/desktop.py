"""Vorgaben des Desktops: die Akzentfarbe von KDE Plasma, gelesen aus `kdeglobals`."""

from __future__ import annotations

import os
from pathlib import Path


def parse_kde_accent(config: str) -> str:
    """Eigene Akzentfarbe, sonst die Auswahlfarbe des Farbschemas, als »#rrggbb« (sonst leer)."""
    entries: dict[tuple[str, str], str] = {}
    section = ""
    for line in config.splitlines():
        line = line.strip()
        if line.startswith("["):
            section = line
        elif "=" in line:
            key, value = line.split("=", 1)
            entries.setdefault((section, key.strip()), value.strip())
    for wanted in (("[General]", "AccentColor"), ("[Colors:Selection]", "BackgroundNormal")):
        try:
            parts = [int(part) for part in entries.get(wanted, "").split(",")[:3]]
        except ValueError:
            continue
        if len(parts) == 3 and all(0 <= part <= 255 for part in parts):
            return "#" + "".join(f"{part:02x}" for part in parts)
    return ""


def kde_accent() -> str:
    folder = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    try:
        return parse_kde_accent((folder / "kdeglobals").read_text(encoding="utf-8", errors="replace"))
    except OSError:
        return ""
