"""Testverlauf in SQLite unter ~/.local/share/flux-app/ (Windows: %LOCALAPPDATA%)."""

from __future__ import annotations

import os
import sqlite3
import sys
import time
from contextlib import closing
from datetime import datetime
from pathlib import Path

from PyQt6.QtCore import QAbstractListModel, QByteArray, QModelIndex, Qt, pyqtProperty, pyqtSignal

from .engine import server_tag
from .i18n import short_time
from .report import grade, statistics_of


def data_dir() -> Path:
    base = os.environ.get("XDG_DATA_HOME")
    if not base and sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA")
    base = base or Path.home() / ".local/share"
    return Path(base) / "flux-app"


COLUMNS = (
    "ts", "server", "ping", "jitter", "down", "up", "loaded", "loss", "network", "local",
    "background",
)
# In 1.0 gab es diese Spalten noch nicht.
ADDED = {"loaded": "REAL", "loss": "REAL", "network": "TEXT", "local": "INTEGER", "background": "REAL"}


class HistoryModel(QAbstractListModel):
    ROLES = ("ts", "date", "server", "tag", "ping", "jitter", "down", "up", "loaded", "bloat", "loss")

    countChanged = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        data_dir().mkdir(parents=True, exist_ok=True)
        self._path = data_dir() / "history.db"
        self._execute(
            "CREATE TABLE IF NOT EXISTS results ("
            "id INTEGER PRIMARY KEY, ts REAL, server TEXT, "
            "ping REAL, jitter REAL, down REAL, up REAL, loaded REAL)"
        )
        existing = {row[1] for row in self._execute("PRAGMA table_info(results)")}
        for column, kind in ADDED.items():
            if column not in existing:  # Datenbank aus einer älteren Version
                self._execute(f"ALTER TABLE results ADD COLUMN {column} {kind}")
        self._rows = self._select("LIMIT 200")

    def _select(self, limit: str = "") -> list[dict]:
        rows = self._execute(f"SELECT {', '.join(COLUMNS)} FROM results ORDER BY id DESC {limit}")
        return [dict(zip(COLUMNS, row)) for row in rows]

    def latest(self) -> dict | None:
        return self._rows[0] if self._rows else None

    def find(self, ts: float) -> dict | None:
        return next((row for row in self._rows if row["ts"] == ts), None)

    def all_records(self) -> list[dict]:
        return self._select()

    def _execute(self, sql: str, args: tuple = ()) -> list[tuple]:
        with closing(sqlite3.connect(self._path)) as db, db:
            return db.execute(sql, args).fetchall()

    def add(self, **values) -> float:
        record = {column: values.get(column) for column in COLUMNS}
        record["ts"] = time.time()
        self._execute(
            f"INSERT INTO results ({', '.join(COLUMNS)}) VALUES ({', '.join('?' * len(COLUMNS))})",
            tuple(record.values()),
        )
        self.beginInsertRows(QModelIndex(), 0, 0)
        self._rows.insert(0, record)
        self.endInsertRows()
        self.countChanged.emit()
        return record["ts"]

    def clear(self) -> None:
        self._execute("DELETE FROM results")
        self.beginResetModel()
        self._rows = []
        self.endResetModel()
        self.countChanged.emit()

    @pyqtProperty(int, notify=countChanged)
    def count(self) -> int:
        return len(self._rows)

    @pyqtProperty("QVariantMap", notify=countChanged)
    def summary(self) -> dict:
        return statistics_of(self._rows)

    def retranslate(self) -> None:
        """Nach einem Sprachwechsel alle Zeilen neu formatieren."""
        self.beginResetModel()
        self.endResetModel()
        self.countChanged.emit()

    def rowCount(self, parent=QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self._rows)

    def roleNames(self):
        return {
            Qt.ItemDataRole.UserRole + i: QByteArray(name.encode())
            for i, name in enumerate(self.ROLES)
        }

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        i = role - Qt.ItemDataRole.UserRole
        if not 0 <= i < len(self.ROLES):
            return None
        record = self._rows[index.row()]
        match self.ROLES[i]:
            case "date":
                return short_time(datetime.fromtimestamp(record["ts"]))
            case "tag":
                return server_tag(record["server"])
            case "loaded":
                return -1.0 if record["loaded"] is None else record["loaded"]
            case "loss":
                return -1.0 if record["loss"] is None else record["loss"]
            case "bloat":
                return grade(record)
            case name:
                return record[name]
