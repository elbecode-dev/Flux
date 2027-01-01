"""Einstellungen in ~/.local/share/flux-app/config.json (von Hand editierbar)."""

from __future__ import annotations

import json
import os
from typing import Any

from .history import data_dir

APPEARANCES = ("system", "light", "dark")
COLOR_THEMES = ("aurora", "ocean", "forest", "amber", "rose", "desktop")

DEFAULTS: dict[str, Any] = {
    "language": "auto",  # "de", "en" oder "auto" (wie das System); umschaltbar im Über-Dialog
    "appearance": "dark",  # "system", "light" oder "dark"
    "color_theme": "aurora",  # eines aus COLOR_THEMES
    "unit": "Mbps",  # "Mbps" oder "MB/s"; wird beim Umschalten in der App gespeichert
    "plan_download_mbps": 0,  # gebuchter Tarif; 0 = aus, sonst gestrichelte Soll-Linie im Graph
    "plan_upload_mbps": 0,
    # Eigene Server, z. B. {"name": "NAS", "url": "http://192.168.1.10:3000"}
    "custom_servers": [],
    "isp_lookup": True,  # Anbietername für den Tooltip bei ipinfo.io erfragen
}


class Config:
    def __init__(self) -> None:
        self.path = data_dir() / "config.json"
        self.data = dict(DEFAULTS)
        try:
            loaded = json.loads(self.path.read_text())
            if isinstance(loaded, dict):
                self.data.update(loaded)
        except FileNotFoundError:
            self._write(self.data)
        except (OSError, ValueError):
            pass  # kaputte Datei nie überschreiben, Standardwerte verwenden

    def get_float(self, key: str) -> float:
        try:
            return max(float(self.data.get(key) or 0), 0.0)
        except (TypeError, ValueError):
            return 0.0

    @property
    def unit(self) -> str:
        return "MB/s" if self.data.get("unit") == "MB/s" else "Mbps"

    @property
    def language(self) -> str:
        return str(self.data.get("language", "auto"))

    @property
    def appearance(self) -> str:
        value = self.data.get("appearance")
        return value if value in APPEARANCES else "dark"

    @property
    def color_theme(self) -> str:
        value = self.data.get("color_theme")
        return value if value in COLOR_THEMES else "aurora"

    @property
    def custom_servers(self) -> list[dict]:
        entries = self.data.get("custom_servers")
        return [e for e in entries if isinstance(e, dict)] if isinstance(entries, list) else []

    def set_language(self, code: str) -> None:
        self._set("language", code)

    def set_appearance(self, value: str) -> None:
        self._set("appearance", value)

    def set_color_theme(self, value: str) -> None:
        self._set("color_theme", value)

    def set_unit(self, unit: str) -> None:
        self._set("unit", unit)

    def set_custom_servers(self, entries: list[dict]) -> None:
        self._set("custom_servers", entries)

    def _set(self, key: str, value: Any) -> None:
        self.data[key] = value
        try:  # Änderungen von Hand in der Datei erhalten
            current = json.loads(self.path.read_text())
            current[key] = value
        except (OSError, ValueError):
            current = self.data
        self._write(current)

    def _write(self, data: dict[str, Any]) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
            os.replace(tmp, self.path)
        except OSError:
            pass
