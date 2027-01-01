"""Qt-Anbindung: Worker-Threads, Controller für QML und App-Start."""

from __future__ import annotations

import signal
import sys
from pathlib import Path

from PyQt6.QtCore import QObject, QThread, QTimer, QUrl, pyqtProperty, pyqtSignal, pyqtSlot
from PyQt6.QtGui import QFontDatabase, QGuiApplication, QIcon
from PyQt6.QtQml import QQmlApplicationEngine
from PyQt6.QtQuickControls2 import QQuickStyle

from . import __version__, engine, netinfo
from .config import Config
from .history import HistoryModel

ROOT = Path(__file__).resolve().parent


class DiscoveryWorker(QThread):
    found = pyqtSignal(list, str)

    def run(self) -> None:
        self.found.emit(*engine.discover_servers())


class TestWorker(QThread):
    phaseChanged = pyqtSignal(str)
    latencyReady = pyqtSignal(float, float)
    progressed = pyqtSignal(float)
    sampled = pyqtSignal(bool, float, float, float)
    throughputReady = pyqtSignal(bool, float, float)
    completed = pyqtSignal()
    failed = pyqtSignal(str)

    def __init__(self, server: engine.Server, parent: QObject):
        super().__init__(parent)
        self.server = server

    def run(self) -> None:
        cancelled = self.isInterruptionRequested
        step = "Verbindung"
        try:
            self.phaseChanged.emit("ping")
            latency = engine.measure_latency(self.server, cancelled, self.progressed.emit)
            self.latencyReady.emit(latency.ping, latency.jitter)
            for upload in (False, True) if self.server.up_url else (False,):
                step = "Upload" if upload else "Download"
                self.phaseChanged.emit("upload" if upload else "download")

                def on_sample(frac: float, mbps: float, loaded: float | None, upload=upload) -> None:
                    self.progressed.emit(frac)
                    self.sampled.emit(upload, frac, mbps, -1.0 if loaded is None else loaded)

                result = engine.measure_throughput(
                    self.server, upload, cancelled, on_sample, latency.target
                )
                loaded = -1.0 if result.loaded_ping is None else result.loaded_ping
                self.throughputReady.emit(upload, result.mbps, loaded)
            self.completed.emit()
        except engine.Cancelled:
            pass
        except Exception as exc:
            self.failed.emit(f"{step}: {engine.describe(exc)}")


class Controller(QObject):
    changed = pyqtSignal()
    liveChanged = pyqtSignal()
    serversChanged = pyqtSignal()
    serverIndexChanged = pyqtSignal()
    sample = pyqtSignal(bool, float, float)
    graphReset = pyqtSignal()
    unitChanged = pyqtSignal()
    referenceChanged = pyqtSignal()
    networkChanged = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._history = HistoryModel(self)
        self._config = Config()
        self._reference = (0.0, -1.0, -1.0, "")  # (Zeitstempel, Download, Upload, Beschriftung)
        self._network = netinfo.active_connection()
        self._loaded = {"down": -1.0, "up": -1.0}
        self._loaded_live = -1.0
        self._servers: list[tuple[engine.Server, float | None]] = [(engine.CLOUDFLARE, None)]
        self._index = 0
        self._worker: TestWorker | None = None
        self._discovery: DiscoveryWorker | None = None
        self._phase = "idle"
        self._error = ""
        self._progress = 0.0
        self._live = 0.0
        self._values = {"ping": -1.0, "jitter": -1.0, "down": -1.0, "up": -1.0}
        self.refreshServers()

    # --- Properties -----------------------------------------------------------

    @pyqtProperty(QObject, constant=True)
    def history(self):
        return self._history

    @pyqtProperty(str, notify=changed)
    def phase(self):
        return self._phase

    @pyqtProperty(bool, notify=changed)
    def running(self):
        return self._worker is not None

    @pyqtProperty(str, notify=changed)
    def error(self):
        return self._error

    @pyqtProperty(float, notify=changed)
    def ping(self):
        return self._values["ping"]

    @pyqtProperty(float, notify=changed)
    def jitter(self):
        return self._values["jitter"]

    @pyqtProperty(float, notify=changed)
    def download(self):
        return self._values["down"]

    @pyqtProperty(float, notify=changed)
    def upload(self):
        return self._values["up"]

    @pyqtProperty(float, notify=liveChanged)
    def progress(self):
        return self._progress

    @pyqtProperty(float, notify=liveChanged)
    def liveSpeed(self):
        return self._live

    @pyqtProperty(str, notify=unitChanged)
    def unit(self):
        return self._config.unit

    @pyqtProperty(float, notify=unitChanged)
    def unitFactor(self):
        return 0.125 if self._config.unit == "MB/s" else 1.0

    @pyqtProperty(float, constant=True)
    def planDownload(self):
        return self._config.get_float("plan_download_mbps")

    @pyqtProperty(float, constant=True)
    def planUpload(self):
        return self._config.get_float("plan_upload_mbps")

    @pyqtProperty(float, notify=referenceChanged)
    def refTs(self):
        return self._reference[0]

    @pyqtProperty(float, notify=referenceChanged)
    def refDownload(self):
        return self._reference[1]

    @pyqtProperty(float, notify=referenceChanged)
    def refUpload(self):
        return self._reference[2]

    @pyqtProperty(str, notify=referenceChanged)
    def refLabel(self):
        return self._reference[3]

    @pyqtProperty(str, notify=networkChanged)
    def network(self):
        return self._network[0]

    @pyqtProperty(str, notify=networkChanged)
    def networkInterface(self):
        return self._network[1]

    @pyqtProperty(float, notify=changed)
    def loadedPing(self):
        """Ping unter Last: live während des Tests, danach der schlechtere der beiden Werte."""
        if self._worker and self._phase in ("download", "upload"):
            return self._loaded_live
        return max(self._loaded.values())

    @pyqtProperty(str, notify=changed)
    def bufferbloat(self):
        delta = self._bloat_delta()
        return "" if delta is None else engine.bufferbloat_grade(delta)

    @pyqtProperty(float, notify=changed)
    def bufferbloatDelta(self):
        return self._bloat_delta() or 0.0

    @pyqtProperty(list, notify=serversChanged)
    def servers(self):
        return [s.name if ms is None else f"{s.name}  —  {ms:.0f} ms" for s, ms in self._servers]

    @pyqtProperty(bool, notify=serversChanged)
    def discovering(self):
        return self._discovery is not None

    @pyqtProperty(int, notify=serverIndexChanged)
    def serverIndex(self):
        return self._index

    @serverIndex.setter
    def serverIndex(self, value: int):
        if 0 <= value < len(self._servers) and value != self._index:
            self._index = value
            self.serverIndexChanged.emit()

    def _bloat_delta(self) -> float | None:
        loaded = max(self._loaded.values())
        ping = self._values["ping"]
        return None if loaded < 0 or ping < 0 else max(loaded - ping, 0.0)

    # --- Aktionen -------------------------------------------------------------

    @pyqtSlot()
    def toggleUnit(self) -> None:
        self._config.set_unit("Mbps" if self._config.unit == "MB/s" else "MB/s")
        self.unitChanged.emit()

    @pyqtSlot(float, float, float, str)
    def toggleReference(self, ts: float, down: float, up: float, label: str) -> None:
        self._reference = (0.0, -1.0, -1.0, "") if ts == self._reference[0] else (ts, down, up, label)
        self.referenceChanged.emit()

    @pyqtSlot()
    def refreshServers(self) -> None:
        if self._discovery or self._worker:
            return
        self._discovery = DiscoveryWorker(self)
        self._discovery.found.connect(self._on_servers)
        self._discovery.start()
        self.serversChanged.emit()

    @pyqtSlot()
    def toggle(self) -> None:
        if self._worker:
            self._worker.requestInterruption()
            return
        self._values = dict.fromkeys(self._values, -1.0)
        self._loaded = dict.fromkeys(self._loaded, -1.0)
        self._loaded_live = -1.0
        self._network = netinfo.active_connection()
        self.networkChanged.emit()
        self._error = ""
        self._progress = self._live = 0.0
        self.graphReset.emit()

        w = TestWorker(self._servers[self._index][0], self)
        w.phaseChanged.connect(self._on_phase)
        w.latencyReady.connect(self._on_latency)
        w.progressed.connect(self._on_progress)
        w.sampled.connect(self._on_sample)
        w.throughputReady.connect(self._on_throughput)
        w.completed.connect(self._on_completed)
        w.failed.connect(self._on_failed)
        w.finished.connect(self._on_finished)
        self._worker = w
        self._phase = "ping"
        self.changed.emit()
        self.liveChanged.emit()
        w.start()

    @pyqtSlot()
    def clearHistory(self) -> None:
        self._history.clear()
        if self._reference[0]:
            self._reference = (0.0, -1.0, -1.0, "")
            self.referenceChanged.emit()

    def shutdown(self) -> None:
        if self._worker:
            self._worker.requestInterruption()
            self._worker.wait(4000)
        if self._discovery:
            self._discovery.wait(4000)

    # --- Worker-Callbacks (laufen im GUI-Thread) ------------------------------

    @pyqtSlot(list, str)
    def _on_servers(self, servers: list, warning: str) -> None:
        if not self._worker and (warning or self._phase == "idle"):
            self._error = warning
            self.changed.emit()
        selected = self._servers[self._index][0]
        self._servers = servers
        urls = [s.down_urls for s, _ in servers]
        self._index = urls.index(selected.down_urls) if selected.down_urls in urls else 0
        worker, self._discovery = self._discovery, None
        worker.wait()
        worker.deleteLater()
        self.serversChanged.emit()
        self.serverIndexChanged.emit()

    @pyqtSlot(str)
    def _on_phase(self, phase: str) -> None:
        self._phase = phase
        self._progress = self._live = 0.0
        self._loaded_live = -1.0
        self.changed.emit()
        self.liveChanged.emit()

    @pyqtSlot(float, float)
    def _on_latency(self, ping: float, jitter: float) -> None:
        self._values.update(ping=ping, jitter=jitter)
        self.changed.emit()

    @pyqtSlot(float)
    def _on_progress(self, frac: float) -> None:
        self._progress = frac
        self.liveChanged.emit()

    @pyqtSlot(bool, float, float, float)
    def _on_sample(self, upload: bool, frac: float, mbps: float, loaded: float) -> None:
        self._live = mbps
        if loaded >= 0 and loaded != self._loaded_live:
            self._loaded_live = loaded
            self.changed.emit()
        self.liveChanged.emit()
        self.sample.emit(upload, frac, mbps)

    @pyqtSlot(bool, float, float)
    def _on_throughput(self, upload: bool, mbps: float, loaded: float) -> None:
        self._values["up" if upload else "down"] = mbps
        self._loaded["up" if upload else "down"] = loaded
        self.changed.emit()

    @pyqtSlot()
    def _on_completed(self) -> None:
        v = self._values
        self._phase = "done"
        try:
            loaded = max(self._loaded.values())
            self._history.add(
                self._worker.server.name, v["ping"], v["jitter"], v["down"], v["up"],
                loaded if loaded >= 0 else None,
            )
        except Exception as exc:
            self._error = f"Verlauf konnte nicht gespeichert werden: {exc}"

    @pyqtSlot(str)
    def _on_failed(self, message: str) -> None:
        self._phase = "error"
        self._error = message

    @pyqtSlot()
    def _on_finished(self) -> None:
        if self._phase not in ("done", "error"):
            self._phase = "idle"
        self._worker.deleteLater()
        self._worker = None
        self._progress = self._live = 0.0
        self.changed.emit()
        self.liveChanged.emit()


def main() -> int:
    app = QGuiApplication(sys.argv)
    app.setApplicationName("flux-app")
    app.setApplicationDisplayName("Flux")
    app.setApplicationVersion(__version__)
    app.setDesktopFileName("flux-app")
    app.setWindowIcon(QIcon(str(ROOT / "icon.svg")))
    QQuickStyle.setStyle("Basic")
    if "Inter" in QFontDatabase.families():
        font = app.font()
        font.setFamily("Inter")
        app.setFont(font)

    signal.signal(signal.SIGINT, lambda *_: app.quit())
    heartbeat = QTimer()
    heartbeat.timeout.connect(lambda: None)
    heartbeat.start(500)

    controller = Controller()
    qml = QQmlApplicationEngine()
    qml.setInitialProperties({"backend": controller})
    qml.load(QUrl.fromLocalFile(str(ROOT / "qml" / "Main.qml")))
    if not qml.rootObjects():
        controller.shutdown()
        return 1

    code = app.exec()
    controller.shutdown()
    del qml
    return code
