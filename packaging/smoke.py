"""Selbsttest für den Build: Oberfläche laden und QML-Fehler melden; mit --measure kurz messen."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def measure() -> int:
    from flux_app import engine

    engine.DURATION, engine.WARMUP = 4.0, 1.0
    latency = engine.measure_latency(engine.CLOUDFLARE, lambda: False, lambda _: None)
    print(f"Ping {latency.ping:.1f} ms")
    for upload in (False, True):
        result = engine.measure_throughput(
            engine.CLOUDFLARE, upload, lambda: False, lambda *_: None, latency.target
        )
        print("Upload" if upload else "Download", f"{result.mbps:.1f} Mbps")
    return 0


def interface() -> int:
    os.environ["XDG_DATA_HOME"] = tempfile.mkdtemp()  # echten Verlauf nicht anfassen

    from PyQt6.QtCore import QTimer, QUrl, qInstallMessageHandler
    from PyQt6.QtGui import QGuiApplication
    from PyQt6.QtQml import QQmlApplicationEngine
    from PyQt6.QtQuickControls2 import QQuickStyle

    from flux_app import probes
    from flux_app.app import Controller

    messages: list[str] = []
    qInstallMessageHandler(lambda _type, context, text: messages.append(f"{context.file}: {text}"))
    app = QGuiApplication(sys.argv[:1])
    QQuickStyle.setStyle("Basic")
    controller = Controller()
    qml = QQmlApplicationEngine()
    qml.setInitialProperties({"backend": controller})
    qml.load(QUrl.fromLocalFile(str(ROOT / "flux_app/qml/Main.qml")))
    loaded = bool(qml.rootObjects())
    if loaded:
        QTimer.singleShot(8000, app.quit)
        app.exec()
    print("Oberfläche geladen:", loaded)
    print("Server:", len(controller.servers), "| Netz:", controller.network, controller.networkInterface)
    print("Meldungen:", *messages or ["keine"], sep="\n  ")
    print("Sprache:", controller.language, "| Liste:", *controller.servers, sep=" ")
    print("Hintergrundlast:", probes.background_mbps(controller.networkInterface, lambda: False), "Mbps")
    controller.shutdown()
    del qml
    return 0 if loaded and not any(".qml" in m for m in messages) else 1


if __name__ == "__main__":
    sys.exit(measure() if "--measure" in sys.argv else interface())
