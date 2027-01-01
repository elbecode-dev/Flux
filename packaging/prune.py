"""Entfernt aus dem mitgelieferten Python und Qt alles, was die App nicht braucht."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

PYTHON = Path(sys.argv[1])
STDLIB = next(PYTHON.glob("lib/python3.*"))
PYQT = STDLIB / "site-packages/PyQt6"
QT = PYQT / "Qt6"

MODULES = {"QtCore", "QtGui", "QtNetwork", "QtQml", "QtQuick", "QtQuickControls2"}
PLUGINS = {
    "platforms": ("libqxcb", "libqwayland", "libqoffscreen"),
    "wayland-decoration-client": ("",),
    "wayland-graphics-integration-client": ("",),
    "wayland-shell-integration": ("",),
    "xcbglintegrations": ("",),
    "imageformats": ("libqsvg",),
    "iconengines": ("libqsvgicon",),
    "platforminputcontexts": ("",),
    "platformthemes": ("libqxdgdesktopportal",),
}
# QML-Ordner: True behält auch alle Unterordner.
QML = {
    "QtQml": False, "QtQml/Base": True, "QtQml/Models": True, "QtQml/WorkerScript": True,
    "QtQuick": False, "QtQuick/Window": True, "QtQuick/Layouts": True, "QtQuick/Shapes": False,
    "QtQuick/Effects": True, "QtQuick/Templates": True, "QtQuick/Controls": False,
    "QtQuick/Controls/Basic": True, "QtQuick/Controls/impl": True,
}


def remove(path: Path) -> None:
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    else:
        path.unlink(missing_ok=True)


def prune_qml(directory: Path) -> None:
    for entry in list(directory.iterdir()):
        name = entry.relative_to(QT / "qml").as_posix()
        if entry.is_dir():
            if QML.get(name):
                continue
            if name in QML or any(key.startswith(name + "/") for key in QML):
                prune_qml(entry)
            else:
                remove(entry)
        elif directory == QT / "qml":
            remove(entry)


def needed(binary: Path) -> list[str]:
    out = subprocess.run(["readelf", "-d", binary], capture_output=True, text=True, check=True).stdout
    return [line.split("[", 1)[1].rstrip("]") for line in out.splitlines() if "(NEEDED)" in line]


# Python-Beiwerk
for pattern in ("include", "share", "lib/tcl*", "lib/tk*", "lib/itcl*", "lib/thread*", "lib/libtcl*", "lib/libtk*"):
    for path in PYTHON.glob(pattern):
        remove(path)
for name in ("tkinter", "idlelib", "ensurepip", "turtledemo", "test", "turtle.py"):
    remove(STDLIB / name)
for path in [*STDLIB.glob("lib-dynload/_tkinter*"), *STDLIB.glob("site-packages/pip*")]:
    remove(path)

# PyQt6: nur die benutzten Module
for path in list(PYQT.iterdir()):
    if path.suffix == ".so" and path.name.startswith("Qt") and path.name.split(".")[0] not in MODULES:
        remove(path)
    elif path.suffix == ".pyi" or path.name in ("bindings", "lupdate", "uic"):
        remove(path)

# Qt: Plugins und QML-Module
for path in (QT / "translations", QT / "libexec", QT / "qsci"):
    remove(path)
for folder in list((QT / "plugins").iterdir()):
    if folder.name not in PLUGINS:
        remove(folder)
        continue
    for plugin in list(folder.iterdir()):
        if not plugin.name.startswith(PLUGINS[folder.name]):
            remove(plugin)
prune_qml(QT / "qml")

# Qt-Bibliotheken: nur was die verbliebenen Binärdateien (auch indirekt) verlangen
libs = {path.name: path for path in (QT / "lib").iterdir()}
queue = [*PYQT.glob("*.so"), *(QT / "plugins").rglob("*.so"), *(QT / "qml").rglob("*.so")]
keep: set[str] = set()
while queue:
    for name in needed(queue.pop()):
        if name in libs and name not in keep:
            keep.add(name)
            queue.append(libs[name])
for name, path in libs.items():
    if name not in keep:
        remove(path)
print(f"{len(keep)} Qt-Bibliotheken behalten, {len(libs) - len(keep)} entfernt")
