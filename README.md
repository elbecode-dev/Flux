# Flux

Kleine Speedtest-App für Linux und Windows in Python mit PyQt6 und QML: Download, Upload,
Ping, Jitter und Ping unter Last (Bufferbloat), mit Live-Graph und Verlauf.

Gemessen wird gegen Cloudflare und öffentliche LibreSpeed-Server. Ein Test überträgt je
nach Leitung viele hundert Megabyte, bei schnellen Anschlüssen auch mehrere Gigabyte.

## Bedienung

| Taste | Wirkung |
|---|---|
| Leertaste | Test starten oder abbrechen |
| R | Server neu prüfen und nach Ping sortieren |
| Strg+C | Letztes Ergebnis als Einzeiler kopieren |
| Esc | Dialog schließen, Referenzlinie lösen |

Im Verlauf setzt ein Klick auf eine Zeile die Referenzlinie, das Symbol rechts kopiert sie.
**Export** legt den ganzen Verlauf als CSV (Semikolon, Dezimalkomma) oder JSON in den
Download-Ordner.

Vor jedem Test schaut Flux eine Sekunde lang, ob schon Verkehr läuft, und warnt ab 5 Mbps.
Paketverlust wird während des Tests per Ping an den Testserver gemessen und nur angezeigt,
wenn er über 0 % liegt. Antwortet ein Server nicht auf Ping, bleibt der Wert leer.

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

Eigene Server (LibreSpeed oder OpenSpeedTest, etwa ein NAS im Heimnetz) trägt man über
**+ Eigenen Server** in der Serverliste ein oder direkt in die Datei:

```json
"custom_servers": [{"name": "NAS", "url": "http://192.168.1.10:3000"}]
```

Flux wählt eigene Server nie von selbst aus.

## Datenschutz

Beim Überfahren des LAN/WLAN-Zeichens fragt Flux bei [ipinfo.io](https://ipinfo.io) nach
Anbieter und öffentlicher IP, nicht vorher. Mit `"isp_lookup": false` unterbleibt das; die
IP kommt dann von Cloudflare. Die IP wird nicht gespeichert und nicht exportiert.

## Lizenz

GPL-3.0, siehe [LICENSE](LICENSE).

## Tests

```bash
python -m unittest discover tests
```
