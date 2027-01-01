#!/usr/bin/env bash
# Baut dist/Flux-x86_64.AppImage: eine Datei mit eigenem Python und Qt.
# Die Bausteine werden einmal nach ~/.cache/flux-app-build geladen und geprüft.
set -euo pipefail

root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cache="${XDG_CACHE_HOME:-$HOME/.cache}/flux-app-build"
work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT

python_url="https://github.com/astral-sh/python-build-standalone/releases/download/20261215/cpython-3.13.18%2B20261215-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz"
python_sha="ff74eb4cbfedf13968cb04545b4626bbcd1c05bf976f7dbaa625cb5143ef44b7"
tool_url="https://github.com/AppImage/appimagetool/releases/download/1.9.1/appimagetool-x86_64.AppImage"
tool_sha="ed4ce84f0d9caff66f50bcca6ff6f35aae54ce8135408b3fa33abfc3cb384eb0"

# fetch <url> <sha256> <ziel>
fetch() {
    if [[ ! -f $3 ]] || ! echo "$2  $3" | sha256sum --check --status; then
        mkdir -p -- "$(dirname -- "$3")"
        curl --fail --location --proto '=https' --output "$3.part" "$1"
        echo "$2  $3.part" | sha256sum --check --status || { echo "Prüfsumme falsch: $1" >&2; exit 1; }
        mv -- "$3.part" "$3"
    fi
}

python_tar="$cache/python/python.tar.gz"
tool="$cache/tool/appimagetool"
fetch "$python_url" "$python_sha" "$python_tar"
fetch "$tool_url" "$tool_sha" "$tool"
chmod +x -- "$tool"

appdir="$work/AppDir"
mkdir -p -- "$appdir/usr/app"
tar -xzf "$python_tar" -C "$appdir/usr"
python="$appdir/usr/python/bin/python3"

wheels="$cache/wheels"
"$python" -I -m pip --disable-pip-version-check download --quiet --only-binary=:all: \
    --require-hashes --dest "$wheels" -r "$root/packaging/requirements-appimage.txt"
"$python" -I -m pip --disable-pip-version-check install --quiet --only-binary=:all: \
    --require-hashes --no-index --find-links "$wheels" --no-compile \
    -r "$root/packaging/requirements-appimage.txt"

cp -r -- "$root/flux_app" "$appdir/usr/app/"
cp -- "$root/LICENSE" "$appdir/usr/app/"
find "$appdir/usr/app" -name __pycache__ -prune -exec rm -rf -- {} +
cat > "$appdir/usr/app/run.py" <<'PY'
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from flux_app.app import main

sys.exit(main())
PY

/usr/bin/python3 -I "$root/packaging/prune.py" "$appdir/usr/python"

cp -- "$root/packaging/AppRun" "$appdir/AppRun"
chmod +x -- "$appdir/AppRun"
cp -- "$root/flux_app/icon.svg" "$appdir/flux-app.svg"
cp -- "$root/flux_app/icon.svg" "$appdir/.DirIcon"
cat > "$appdir/flux-app.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=Flux
GenericName=Internet Speed Test
Comment=Measure download, upload, ping and jitter
Comment[de]=Download, Upload, Ping und Jitter messen
Exec=flux-app
Icon=flux-app
Terminal=false
Categories=Network;
DESKTOP

# Die Start-Laufzeit steckt vorn in appimagetool selbst; so wird nichts nachgeladen.
head -c "$("$tool" --appimage-offset)" "$tool" > "$work/runtime"

mkdir -p -- "$root/dist"
out="$root/dist/Flux-x86_64.AppImage"
ARCH=x86_64 "$tool" --appimage-extract-and-run --no-appstream \
    --runtime-file "$work/runtime" "$appdir" "$out"
echo "Fertig: $out"
