# Flux

Kleine Speedtest-App für Linux und Windows in Python mit PyQt6 und QML: Download, Upload,
Ping, Jitter und Ping unter Last (Bufferbloat), mit Live-Graph und Verlauf.

Gemessen wird gegen Cloudflare und öffentliche LibreSpeed-Server. Ein Test überträgt je
nach Leitung viele hundert Megabyte, bei schnellen Anschlüssen auch mehrere Gigabyte.

## Linux

**AppImage** (bringt Python und Qt selbst mit, x86_64, ab glibc 2.34):

```bash
./packaging/build-appimage.sh
./dist/Flux-x86_64.AppImage
```

Unter X11 fehlt auf manchen Systemen das Paket `libxcb-cursor0`.

**Installation ins Anwendungsmenü** mit den Paketen der Distribution (Qt 6.9 oder neuer):

```bash
./install.sh              # installieren oder aktualisieren
./install.sh --uninstall  # entfernen, der Verlauf bleibt
```

## Windows

Die `Flux.exe` baut GitHub: unter **Actions → Windows-Build → Run workflow** starten und
danach das Artefakt `Flux-Windows` herunterladen. Die Datei ist nicht signiert, Windows
warnt deshalb beim ersten Start.

## Einstellungen

`config.json` liegt unter `~/.local/share/flux-app/` (Windows: `%LOCALAPPDATA%\flux-app\`),
daneben der Verlauf. Wer `plan_download_mbps` und `plan_upload_mbps` setzt, bekommt den
gebuchten Tarif als gestrichelte Linie in den Graphen.

## Lizenz

GPL-3.0, siehe [LICENSE](LICENSE).
