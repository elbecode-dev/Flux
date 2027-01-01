"""Einstellungen in ~/.local/share/flux-app/config.json (von Hand editierbar)."""

from __future__ import annotations

import json
import os
from typing import Any

from .history import data_dir

DEFAULTS: dict[str, Any] = {
    "unit": "Mbps",  # "Mbps" oder "MB/s"; wird beim Umschalten in der App gespeichert
    "plan_download_mbps": 0,  # gebuchter Tarif; 0 = aus, sonst gestrichelte Soll-Linie im Graph
    "plan_upload_mbps": 0,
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

    def set_unit(self, unit: str) -> None:
        self.data["unit"] = unit
        try:  # Änderungen von Hand in der Datei erhalten
            current = json.loads(self.path.read_text())
            current["unit"] = unit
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
