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

from .engine import bufferbloat_grade, server_tag


def data_dir() -> Path:
    base = os.environ.get("XDG_DATA_HOME")
    if not base and sys.platform == "win32":
        base = os.environ.get("LOCALAPPDATA")
    base = base or Path.home() / ".local/share"
    return Path(base) / "flux-app"


COLUMNS = ("ts", "server", "ping", "jitter", "down", "up", "loaded")


class HistoryModel(QAbstractListModel):
    ROLES = ("ts", "date", "server", "tag", "ping", "jitter", "down", "up", "loaded", "bloat")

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
        if "loaded" not in existing:  # Datenbank aus einer älteren Version
            self._execute("ALTER TABLE results ADD COLUMN loaded REAL")
        self._rows = self._execute(
            f"SELECT {', '.join(COLUMNS)} FROM results ORDER BY id DESC LIMIT 200"
        )

    def _execute(self, sql: str, args: tuple = ()) -> list[tuple]:
        with closing(sqlite3.connect(self._path)) as db, db:
            return db.execute(sql, args).fetchall()

    def add(
        self, server: str, ping: float, jitter: float, down: float, up: float, loaded: float | None
    ) -> float:
        row = (time.time(), server, ping, jitter, down, up, loaded)
        self._execute(
            f"INSERT INTO results ({', '.join(COLUMNS)}) VALUES (?, ?, ?, ?, ?, ?, ?)", row
        )
        self.beginInsertRows(QModelIndex(), 0, 0)
        self._rows.insert(0, row)
        self.endInsertRows()
        self.countChanged.emit()
        return row[0]

    def clear(self) -> None:
        self._execute("DELETE FROM results")
        self.beginResetModel()
        self._rows = []
        self.endResetModel()
        self.countChanged.emit()

    @pyqtProperty(int, notify=countChanged)
    def count(self) -> int:
        return len(self._rows)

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
        ts, server, ping, jitter, down, up, loaded = self._rows[index.row()]
        match self.ROLES[i]:
            case "ts":
                return ts
            case "date":
                return datetime.fromtimestamp(ts).strftime("%d.%m. %H:%M")
            case "server":
                return server
            case "tag":
                return server_tag(server)
            case "loaded":
                return -1.0 if loaded is None else loaded
            case "bloat":
                return "" if loaded is None else bufferbloat_grade(max(loaded - ping, 0))
            case name:
                return {"ping": ping, "jitter": jitter, "down": down, "up": up}[name]
