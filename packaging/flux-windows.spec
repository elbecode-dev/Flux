# PyInstaller-Rezept für Windows: ein Ordner mit Flux.exe statt einer Einzeldatei.
# Eine Einzeldatei packt sich bei jedem Start neu aus und braucht dafür mehrere Sekunden.
#
# Bauen (im Projektordner):  pyinstaller --noconfirm packaging/flux-windows.spec

import re
from pathlib import Path

ROOT = Path(SPECPATH).parent

# Was PyInstaller von Qt mitnimmt, Flux aber nie lädt (Gegenstück zu prune.py beim AppImage).
UNUSED = re.compile(
    r"Qt6?(Quick3D|3D|ShaderTools|QuickDialogs|Pdf|Multimedia|Designer|Help|Test|Sql|Bluetooth|Nfc"
    r"|Positioning|Location|Sensors|SerialPort|RemoteObjects|SpatialAudio|WebChannel|WebSockets"
    r"|TextToSpeech|Charts|DataVisualization|Graphs)"
    r"|Qt6QuickControls2(Fusion|Imagine|Material|Universal|FluentWinUI3)"
    r"|opengl32sw|/translations/"
    r"|qml/(QtQuick3D|QtMultimedia|QtTest|QtPositioning|QtLocation|QtSensors|QtWebChannel"
    r"|QtWebSockets|QtTextToSpeech|Qt3D|QtCharts|QtDataVisualization|QtGraphs|QtBluetooth|QtNfc"
    r"|QtRemoteObjects)/"
    r"|qml/QtQuick/(Dialogs|Pdf|Scene3D|Scene2D|Controls/(Fusion|Imagine|Material|Universal"
    r"|FluentWinUI3|Windows))/",
    re.IGNORECASE,
)


def used(entries):
    return [entry for entry in entries if not UNUSED.search(entry[0].replace("\\", "/"))]


a = Analysis(
    [str(ROOT / "packaging" / "start.py")],
    pathex=[str(ROOT)],
    datas=[
        (str(ROOT / "flux_app" / "qml"), "flux_app/qml"),
        (str(ROOT / "flux_app" / "icon.svg"), "flux_app"),
    ],
)
a.binaries = used(a.binaries)
a.datas = used(a.datas)

pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    exclude_binaries=True,
    name="Flux",
    console=False,
    icon=str(ROOT / "packaging" / "flux.ico"),
)
coll = COLLECT(exe, a.binaries, a.datas, name="Flux")
