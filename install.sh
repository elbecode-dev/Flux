#!/usr/bin/env bash
# Installiert die App Flux für den aktuellen Benutzer (kein root nötig).
#   ./install.sh              installieren / aktualisieren
#   ./install.sh --uninstall  entfernen (der Verlauf bleibt erhalten)
set -euo pipefail

src="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
data="${XDG_DATA_HOME:-$HOME/.local/share}"
app_dir="$data/flux-app/app"
desktop="$data/applications/flux-app.desktop"
icon="$data/icons/hicolor/scalable/apps/flux-app.svg"
bin="$HOME/.local/bin/flux-app"

# Meldungen auf Deutsch bei deutschem System, sonst Englisch.
say() {
    case "${LC_ALL:-${LC_MESSAGES:-${LANG:-}}}" in
        de*) echo "$1" ;;
        *) echo "$2" ;;
    esac
}

refresh_menu() {
    update-desktop-database "$data/applications" 2>/dev/null || true
    kbuildsycoca6 2>/dev/null || true
}

if [[ "${1:-}" == "--uninstall" ]]; then
    rm -rf -- "$app_dir"
    rm -f -- "$desktop" "$icon" "$bin"
    refresh_menu
    say "Deinstalliert. Der Verlauf liegt weiterhin in $data/flux-app/history.db" \
        "Uninstalled. Your history is still in $data/flux-app/history.db"
    exit 0
fi

if ! /usr/bin/python3 -c 'import PyQt6.QtQml, PyQt6.QtQuick' 2>/dev/null; then
    say "PyQt6 fehlt. Arch/CachyOS:  sudo pacman -S python-pyqt6 qt6-declarative" \
        "PyQt6 is missing. Arch/CachyOS:  sudo pacman -S python-pyqt6 qt6-declarative" >&2
    say "Auf anderen Distributionen am einfachsten das AppImage verwenden." \
        "On other distributions the AppImage is the easiest way." >&2
    exit 1
fi

if ! /usr/bin/python3 -c 'import sys; from PyQt6.QtCore import QT_VERSION; sys.exit(QT_VERSION < 0x060900)'; then
    say "Qt ist zu alt (6.9 oder neuer nötig). Bitte das AppImage verwenden." \
        "Qt is too old (6.9 or newer needed). Please use the AppImage." >&2
    exit 1
fi

mkdir -p -- "$app_dir" "$(dirname -- "$desktop")" "$(dirname -- "$icon")" "$(dirname -- "$bin")"
rm -rf -- "$app_dir/flux_app"
cp -r -- "$src/flux_app" "$app_dir/"
cp -- "$src/LICENSE" "$app_dir/"
rm -f -- "$app_dir/LICENSE-ARTWORK.txt"
rm -rf -- "$app_dir/flux_app/__pycache__"
cp -- "$src/flux_app/icon.svg" "$icon"

cat > "$bin" <<EOF
#!/bin/sh
PYTHONPATH="$app_dir" exec /usr/bin/python3 -P -m flux_app "\$@"
EOF
chmod +x -- "$bin"

cat > "$desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Flux
GenericName=Internet Speed Test
Comment=Measure download, upload, ping and jitter
Comment[de]=Download, Upload, Ping und Jitter messen
Exec="$bin"
Icon=flux-app
Terminal=false
Categories=Network;
Keywords=internet;bandbreite;ping;
StartupNotify=true
StartupWMClass=flux-app
EOF

refresh_menu
say "Fertig. »Flux« ist jetzt im Anwendungsmenü (oder im Terminal: flux-app)." \
    "Done. Flux is now in your application menu (or run: flux-app)."
