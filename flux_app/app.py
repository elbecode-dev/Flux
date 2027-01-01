"""Qt-Anbindung: Worker-Threads, Controller für QML und App-Start."""

from __future__ import annotations

import signal
import sqlite3
import sys
import time
from pathlib import Path

from PyQt6.QtCore import (
    QLocale, QObject, QStandardPaths, QThread, QTimer, QTranslator, QUrl, pyqtProperty,
    pyqtSignal, pyqtSlot,
)
from PyQt6.QtGui import QDesktopServices, QFontDatabase, QGuiApplication, QIcon, QPalette
from PyQt6.QtQml import QQmlApplicationEngine
from PyQt6.QtQuickControls2 import QQuickStyle

from . import __version__, custom, desktop, engine, i18n, netinfo, netmeta, probes, report
from .config import APPEARANCES, COLOR_THEMES, Config
from .history import HistoryModel
from .i18n import tr

ROOT = Path(__file__).resolve().parent


def _desktop_accent() -> str:
    """Akzentfarbe des Desktops als »#rrggbb«, leer wo keine bekannt ist."""
    if sys.platform == "win32":
        return QGuiApplication.palette().color(QPalette.ColorRole.Accent).name()
    return desktop.kde_accent()


class Translator(QTranslator):
    """Bedient qsTr() in QML aus der Tabelle in i18n.py."""

    def translate(self, context, source, disambiguation=None, n=-1) -> str:
        return i18n.tr(source)

    def isEmpty(self) -> bool:
        return False


class DiscoveryWorker(QThread):
    found = pyqtSignal(list, str)

    def __init__(self, entries: list[dict], parent: QObject):
        super().__init__(parent)
        self.entries = entries

    def run(self) -> None:
        own = tuple(server for entry in self.entries if (server := custom.build(entry)))
        self.found.emit(*engine.discover_servers(own=own))


class NetworkInfoWorker(QThread):
    found = pyqtSignal(dict)

    def __init__(self, ask_isp: bool, parent: QObject):
        super().__init__(parent)
        self.ask_isp = ask_isp

    def run(self) -> None:
        self.found.emit(netmeta.lookup(self.ask_isp))


class DetectWorker(QThread):
    detected = pyqtSignal(str, object)  # (Name, Eintrag oder None)

    def __init__(self, name: str, url: str, parent: QObject):
        super().__init__(parent)
        self.name, self.url = name, url

    def run(self) -> None:
        self.detected.emit(self.name, custom.detect(self.url))


class TestWorker(QThread):
    phaseChanged = pyqtSignal(str)
    backgroundMeasured = pyqtSignal(float)
    latencyReady = pyqtSignal(float, float)
    progressed = pyqtSignal(float)
    sampled = pyqtSignal(bool, float, float, float)
    throughputReady = pyqtSignal(bool, float, float)
    lossMeasured = pyqtSignal(float)
    completed = pyqtSignal()
    failed = pyqtSignal(str)

    def __init__(self, server: engine.Server, interface: str, parent: QObject):
        super().__init__(parent)
        self.server = server
        self.interface = interface

    def run(self) -> None:
        cancelled = self.isInterruptionRequested
        step = tr("Verbindung")
        probe = None
        try:
            # Erst schauen, ob die Leitung frei ist, bevor Flux selbst Verkehr erzeugt.
            self.phaseChanged.emit("check")
            busy = probes.background_mbps(self.interface, cancelled)
            if cancelled():
                raise engine.Cancelled
            if busy is not None:
                self.backgroundMeasured.emit(busy)
            self.phaseChanged.emit("ping")
            latency = engine.measure_latency(self.server, cancelled, self.progressed.emit)
            self.latencyReady.emit(latency.ping, latency.jitter)
            probe = probes.LossProbe(latency.target)
            probe.start()
            for upload in (False, True) if self.server.up_url else (False,):
                step = tr("Upload") if upload else tr("Download")
                self.phaseChanged.emit("upload" if upload else "download")

                def on_sample(frac: float, mbps: float, loaded: float | None, upload=upload) -> None:
                    self.progressed.emit(frac)
                    self.sampled.emit(upload, frac, mbps, -1.0 if loaded is None else loaded)

                result = engine.measure_throughput(
                    self.server, upload, cancelled, on_sample, latency.target
                )
                loaded = -1.0 if result.loaded_ping is None else result.loaded_ping
                self.throughputReady.emit(upload, result.mbps, loaded)
            loss = probe.result()
            if loss is not None:
                self.lossMeasured.emit(loss)
            self.completed.emit()
        except engine.Cancelled:
            pass
        except Exception as exc:
            self.failed.emit(f"{step}: {engine.describe(exc)}")
        finally:
            if probe:
                probe.done.set()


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
    netInfoChanged = pyqtSignal()
    toast = pyqtSignal(str, str)  # (Meldung, Ordner zum Öffnen oder leer)
    serverAdded = pyqtSignal(str)  # Fehlermeldung, leer bei Erfolg
    languageChanged = pyqtSignal()
    themeChanged = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._history = HistoryModel(self)
        self._config = Config()
        i18n.set_language(i18n.resolve(self._config.language, QLocale.system().uiLanguages()))
        self._translator = Translator(self)
        QGuiApplication.installTranslator(self._translator)
        self._desktop_accent = _desktop_accent()
        self._reference = (0.0, -1.0, -1.0, "")  # (Zeitstempel, Download, Upload, Beschriftung)
        self._network = netinfo.active_connection()
        self._loaded = {"down": -1.0, "up": -1.0}
        self._loaded_live = -1.0
        self._servers: list[tuple[engine.Server, float | None]] = [(engine.CLOUDFLARE, None)]
        self._index = 0
        self._worker: TestWorker | None = None
        self._discovery: DiscoveryWorker | None = None
        self._rediscover = False
        self._picked = False  # während der Suche von Hand gewählt
        self._detect: DetectWorker | None = None
        self._net_worker: NetworkInfoWorker | None = None
        self._net_info: dict[str, str] = {}
        self._net_age = 0.0
        self._background = 0.0
        self._loss = -1.0
        self._result_ready = False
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

    @pyqtProperty(str, notify=languageChanged)
    def language(self):
        return i18n.language()

    @pyqtProperty(str, notify=themeChanged)
    def appearance(self):
        return self._config.appearance

    @pyqtProperty(str, notify=themeChanged)
    def colorTheme(self):
        return self._config.color_theme

    @pyqtProperty(str, notify=themeChanged)
    def desktopAccent(self):
        return self._desktop_accent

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
        return tr(self._network[0])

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

    @pyqtProperty(float, notify=changed)
    def packetLoss(self):
        return self._loss

    @pyqtProperty(str, notify=changed)
    def warning(self):
        if self._background <= probes.BACKGROUND_LIMIT_MBPS:
            return ""
        text = tr("⚠ {mbps} Mbps Hintergrundlast erkannt – Ergebnis evtl. verfälscht")
        return text.format(mbps=f"{self._background:.0f}")

    @pyqtProperty(bool, notify=changed)
    def resultReady(self):
        return self._result_ready

    @pyqtProperty("QVariantMap", notify=netInfoChanged)
    def netInfo(self):
        ip = self._net_info.get("ip", "")
        return {
            "loading": self._net_worker is not None,
            "isp": self._net_info.get("isp", ""),
            "protocols": self._net_info.get("protocols", ""),
            "via": ("IPv6" if ":" in ip else "IPv4") if ip else "",
            "maskedIp": netmeta.mask(ip),
        }

    @pyqtProperty("QVariantList", notify=serversChanged)
    def customServers(self):
        return [
            {"name": str(e.get("name") or e.get("url", "")), "url": str(e.get("url", ""))}
            for e in self._config.custom_servers
        ]

    @pyqtProperty(bool, notify=serversChanged)
    def detecting(self):
        return self._detect is not None

    @pyqtProperty(list, notify=serversChanged)
    def servers(self):
        labels = []
        for server, ms in self._servers:
            name = server.name if server.up_url else f"{server.name} · {tr('nur ↓')}"
            labels.append(name if ms is None else f"{name}  —  {ms:.0f} ms")
        return labels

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
            self._picked = True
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
    def clearReference(self) -> None:
        if self._reference[0]:
            self._reference = (0.0, -1.0, -1.0, "")
            self.referenceChanged.emit()

    @pyqtSlot(str)
    def setLanguage(self, code: str) -> None:
        if code not in i18n.LANGUAGES or code == i18n.language():
            return
        i18n.set_language(code)
        self._config.set_language(code)
        self._error = ""  # steht sonst in der alten Sprache da
        self._history.retranslate()
        self.languageChanged.emit()  # lädt über qml.retranslate() alle qsTr-Texte neu
        for signal_ in (self.changed, self.serversChanged, self.serverIndexChanged,
                        self.networkChanged, self.netInfoChanged, self.unitChanged):
            signal_.emit()

    @pyqtSlot(str)
    def setAppearance(self, value: str) -> None:
        if value in APPEARANCES:
            self._config.set_appearance(value)
            self.themeChanged.emit()

    @pyqtSlot(str)
    def setColorTheme(self, value: str) -> None:
        if value in COLOR_THEMES:
            self._config.set_color_theme(value)
            self.themeChanged.emit()

    @pyqtSlot()
    def refreshDesktopAccent(self) -> None:
        self._desktop_accent = _desktop_accent()
        self.themeChanged.emit()

    # --- Kopieren, Export, Netzinfo -------------------------------------------

    def _copy(self, text: str, message: str) -> None:
        QGuiApplication.clipboard().setText(text)
        self.toast.emit(message, "")

    def _copy_record(self, record: dict | None) -> None:
        if record is None:
            self.toast.emit(tr("Noch kein Ergebnis zum Kopieren"), "")
        else:
            self._copy(report.one_liner(record, self._config.unit), tr("Ergebnis kopiert"))

    @pyqtSlot()
    def copyLastResult(self) -> None:
        self._copy_record(self._history.latest())

    @pyqtSlot(float)
    def copyResult(self, ts: float) -> None:
        self._copy_record(self._history.find(ts))

    @pyqtSlot(str)
    def exportHistory(self, kind: str) -> None:
        location = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DownloadLocation)
        try:
            path = report.export(self._history.all_records(), kind, Path(location or Path.home()))
        except (OSError, ValueError, sqlite3.Error) as exc:
            self.toast.emit(tr("Export fehlgeschlagen: {error}").format(error=exc), "")
            return
        message = tr("{kind} gespeichert in „{folder}“")
        self.toast.emit(message.format(kind=kind.upper(), folder=path.parent.name), str(path.parent))

    @pyqtSlot(str)
    def openFolder(self, folder: str) -> None:
        QDesktopServices.openUrl(QUrl.fromLocalFile(folder))

    @pyqtSlot()
    def requestNetworkInfo(self) -> None:
        """Erst auf Nachfrage und höchstens alle fünf Minuten."""
        fresh = self._net_info and time.monotonic() - self._net_age < 300
        if self._net_worker or fresh:
            return
        self._net_worker = NetworkInfoWorker(bool(self._config.data.get("isp_lookup", True)), self)
        self._net_worker.found.connect(self._on_network_info)
        self._net_worker.start()
        self.netInfoChanged.emit()

    @pyqtSlot()
    def copyIp(self) -> None:
        if ip := self._net_info.get("ip"):
            self._copy(ip, tr("Öffentliche IP kopiert"))
        else:
            self.requestNetworkInfo()

    def _update_network(self) -> None:
        network = netinfo.active_connection()
        if network != self._network:
            self._network = network
            self._net_info, self._net_age = {}, 0.0
            self.netInfoChanged.emit()
        self.networkChanged.emit()

    # --- Eigene Server --------------------------------------------------------

    @pyqtSlot(str, str)
    def addServer(self, name: str, url: str) -> None:
        if self._detect:
            return
        try:
            url = custom.normalize_url(url)
        except ValueError:
            self.serverAdded.emit(tr("Das ist keine gültige Adresse."))
            return
        self._detect = DetectWorker(name.strip(), url, self)
        self._detect.detected.connect(self._on_detected)
        self._detect.start()
        self.serversChanged.emit()

    @pyqtSlot(str)
    def removeServer(self, url: str) -> None:
        self._config.set_custom_servers(
            [e for e in self._config.custom_servers if e.get("url") != url]
        )
        self.serversChanged.emit()
        self._restart_discovery()

    def _restart_discovery(self) -> None:
        if self._discovery:
            self._rediscover = True
        else:
            self.refreshServers()

    @pyqtSlot()
    def refreshServers(self) -> None:
        if self._discovery or self._worker:
            return
        self._picked = False
        self._update_network()
        self._discovery = DiscoveryWorker(self._config.custom_servers, self)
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
        self._update_network()
        self._error = ""
        self._background, self._loss = 0.0, -1.0
        self._result_ready = False
        self._progress = self._live = 0.0
        self.graphReset.emit()

        w = TestWorker(self._servers[self._index][0], self._network[1], self)
        w.backgroundMeasured.connect(self._on_background)
        w.lossMeasured.connect(self._on_loss)
        w.phaseChanged.connect(self._on_phase)
        w.latencyReady.connect(self._on_latency)
        w.progressed.connect(self._on_progress)
        w.sampled.connect(self._on_sample)
        w.throughputReady.connect(self._on_throughput)
        w.completed.connect(self._on_completed)
        w.failed.connect(self._on_failed)
        w.finished.connect(self._on_finished)
        self._worker = w
        self._phase = "check"
        self.changed.emit()
        self.liveChanged.emit()
        w.start()

    @pyqtSlot()
    def clearHistory(self) -> None:
        self._history.clear()
        self._result_ready = False
        self.changed.emit()
        self.clearReference()

    def shutdown(self) -> None:
        if self._worker:
            self._worker.requestInterruption()
            self._worker.wait(4000)
        for worker in (self._discovery, self._detect, self._net_worker):
            if worker:
                worker.wait(8000)

    # --- Worker-Callbacks (laufen im GUI-Thread) ------------------------------

    @pyqtSlot(list, str)
    def _on_servers(self, servers: list, warning: str) -> None:
        if not self._worker and (warning or self._phase == "idle"):
            self._error = warning
            self.changed.emit()
        selected = self._servers[self._index][0]
        self._servers = servers
        urls = [s.down_urls for s, _ in servers]
        # Nach jeder Suche gilt der schnellste Server. Eine eigene Wahl bleibt, wenn sie
        # während der Suche fiel, ein Test läuft oder es ein eigener Server ist.
        keep = self._picked or self._worker or selected.local
        if keep and selected.down_urls in urls:
            self._index = urls.index(selected.down_urls)
        else:
            self._index = engine.fastest_index(servers)
        worker, self._discovery = self._discovery, None
        worker.wait()
        worker.deleteLater()
        self.serversChanged.emit()
        self.serverIndexChanged.emit()
        if self._rediscover:
            self._rediscover = False
            self.refreshServers()

    @pyqtSlot(str, object)
    def _on_detected(self, name: str, found: dict | None) -> None:
        worker, self._detect = self._detect, None
        worker.wait()
        worker.deleteLater()
        if found is None:
            self.serversChanged.emit()
            self.serverAdded.emit(tr("Dort antwortet weder LibreSpeed noch OpenSpeedTest."))
            return
        entries = [e for e in self._config.custom_servers if e.get("url") != found["url"]]
        self._config.set_custom_servers([*entries, {"name": name, **found}])
        self.serversChanged.emit()
        self.serverAdded.emit("")
        self._restart_discovery()

    @pyqtSlot(dict)
    def _on_network_info(self, info: dict) -> None:
        worker, self._net_worker = self._net_worker, None
        worker.wait()
        worker.deleteLater()
        self._net_info, self._net_age = info, time.monotonic()
        self.netInfoChanged.emit()

    @pyqtSlot(float)
    def _on_background(self, mbps: float) -> None:
        self._background = mbps
        self.changed.emit()

    @pyqtSlot(float)
    def _on_loss(self, loss: float) -> None:
        self._loss = loss
        self.changed.emit()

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
                server=self._worker.server.name, ping=v["ping"], jitter=v["jitter"],
                down=v["down"], up=v["up"], loaded=loaded if loaded >= 0 else None,
                loss=self._loss if self._loss >= 0 else None, network=self._network[0],
                local=int(self._worker.server.local), background=self._background,
            )
            self._result_ready = True
        except Exception as exc:
            self._error = tr("Verlauf konnte nicht gespeichert werden: {error}").format(error=exc)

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
    controller.languageChanged.connect(qml.retranslate)
    qml.setInitialProperties({"backend": controller})
    qml.load(QUrl.fromLocalFile(str(ROOT / "qml" / "Main.qml")))
    if not qml.rootObjects():
        controller.shutdown()
        return 1

    code = app.exec()
    controller.shutdown()
    del qml
    return code
