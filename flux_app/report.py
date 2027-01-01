"""Ergebnisse weitergeben: Einzeiler, Durchschnitt und Export als CSV oder JSON."""

from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path

from .engine import bufferbloat_grade, server_tag
from .i18n import language, tr

STATS_ROWS = 10
EXPORT_COLUMNS = (
    ("date", "Datum"), ("server", "Server"), ("network", "Verbindung"), ("ping", "Ping ms"),
    ("jitter", "Jitter ms"), ("down", "Download Mbps"), ("up", "Upload Mbps"),
    ("loaded", "Ping unter Last ms"), ("bufferbloat", "Bufferbloat"), ("loss", "Paketverlust %"),
    ("background", "Hintergrundlast Mbps"),
)


def number(value: float) -> str:
    """Wie Theme.format in der Oberfläche."""
    return f"{value:.{2 if value < 10 else 1 if value < 100 else 0}f}"


def grade(record: dict) -> str:
    loaded = record.get("loaded")
    return "" if loaded is None else bufferbloat_grade(max(loaded - record["ping"], 0))


def one_liner(record: dict, unit: str = "Mbps") -> str:
    factor = 0.125 if unit == "MB/s" else 1.0
    parts = ["Flux", server_tag(record["server"]), f"↓ {number(record['down'] * factor)} {unit}"]
    if record["up"] >= 0:
        parts.append(f"↑ {number(record['up'] * factor)} {unit}")
    parts.append(f"{number(record['ping'])} ms")
    if bloat := grade(record):
        parts.append(f"Bufferbloat {bloat}")
    if (record.get("loss") or 0) > 0:
        parts.append(f"{record['loss']:.1f} % {tr('Paketverlust')}")
    return " · ".join(parts)


def statistics_of(records: list[dict]) -> dict:
    """Durchschnitt und Bestwert der letzten Messungen, neueste zuerst übergeben.

    Messungen gegen eigene Server und gegen das Internet werden nicht vermischt: es zählt
    die Art, sobald es sie gibt, Internet zuerst.
    """
    internet = [r for r in records if not r.get("local")]
    rows = (internet or records)[:STATS_ROWS]
    result: dict = {"count": len(rows)}
    for key, best in (("down", max), ("up", max), ("ping", min)):
        values = [r[key] for r in rows if r[key] >= 0]
        result[f"avg_{key}"] = sum(values) / len(values) if values else -1.0
        result[f"best_{key}"] = best(values) if values else -1.0
    return result


def _exportable(record: dict) -> dict:
    def rounded(value):
        return None if value is None or value < 0 else round(value, 2)

    return {
        "date": datetime.fromtimestamp(record["ts"]).strftime("%Y-%m-%d %H:%M:%S"),
        "server": record["server"],
        "network": tr(record.get("network") or ""),
        **{key: rounded(record.get(key)) for key in
           ("ping", "jitter", "down", "up", "loaded", "loss", "background")},
        "bufferbloat": grade(record),
    }


def _cell(value, comma: bool) -> str:
    if value is None:
        return ""
    if isinstance(value, float):
        return f"{value}".replace(".", ",") if comma else f"{value}"
    # Servernamen stammen aus fremden Listen; Tabellenprogramme sollen sie nicht ausrechnen.
    return "'" + value if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value


def export(records: list[dict], kind: str, directory: Path) -> Path:
    """Schreibt den Verlauf; CSV auf Deutsch mit Semikolon und Dezimalkomma, sonst mit Komma."""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{tr('flux-verlauf')}-{datetime.now():%Y-%m-%d_%H%M%S}.{kind}"
    rows = [_exportable(r) for r in records]
    german = language() == "de"
    if kind == "json":
        path.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    elif kind == "csv":
        with path.open("w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file, delimiter=";" if german else ",")
            writer.writerow(tr(title) for _, title in EXPORT_COLUMNS)
            writer.writerows([_cell(row[key], german) for key, _ in EXPORT_COLUMNS] for row in rows)
    else:
        raise ValueError(f"Unbekanntes Format: {kind}")
    return path
