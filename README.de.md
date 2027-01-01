<div align="center">

[English](README.md) · **Deutsch**

<img src="docs/art/banner-de.svg" width="100%" alt="Flux: ein kleiner hüpfender Tropfen namens Fluxi. Liegt's am Internet oder an mir? Fragen wir Fluxi.">

<br><br>

![Lizenz: GPL-3.0](https://img.shields.io/badge/Lizenz-GPL--3.0-2a56d8?style=flat-square)
![Plattform: Linux und Windows](https://img.shields.io/badge/Gemacht_für-Linux_%7C_Windows-0f7c93?style=flat-square)
![Gemacht mit Python, PyQt6 und QML](https://img.shields.io/badge/Gemacht_mit-Python_%2B_PyQt6_%2B_QML-cf5a22?style=flat-square)
[![Buy me a coffee](https://img.shields.io/badge/Kaffee-spendieren-7b3fb5?style=flat-square&logo=buymeacoffee&logoColor=white)](https://buymeacoffee.com/elbecode)
[![Webseite](https://img.shields.io/badge/Web-www.elbecode.dev-22b8cf?style=flat-square)](https://www.elbecode.dev)

[**Installieren**](#-installieren) · [**So geht’s**](#-gemessen-in-drei-schritten) · [**Umschauen**](#-ein-kleiner-rundgang) · [**Manieren**](#-ein-speedtest-mit-manieren) · [**Fragen**](#-häufig-gefragt)

</div>

## 👋 Hallo!

Das Video lädt nach. Der Download kriecht. Aus dem Nebenzimmer ruft jemand: „Ist das Internet kaputt?“ Das wüsstest du auch gern.

**Flux misst deine Leitung und sagt dir in einem Fenster, wie es ihr geht:** Download, Upload, Ping, Jitter und wie nervös dein Ping wird, wenn die Leitung voll ist. Ein großer Knopf, keine Werbung, keine blinkenden Banner, kein „Ihr PC ist möglicherweise langsam!“.

## 💧 Das ist Fluxi

<div align="center">
<img src="docs/art/fluxi-de.svg" width="760" alt="Fluxi wartend, beim Messen mit Fahrtwind und fröhlich, wenn alles fertig ist">
</div>

Fluxi ist ein Tropfen, der Bandbreite persönlich nimmt. Wohnt neben dem Namen der App, hält still, solange du liest, und bekommt beim Messen den Fahrtwind ins Gesicht. Anstupsen erlaubt.

## 🚀 Gemessen in drei Schritten

| 1. Drücken | 2. Zuschauen | 3. Bescheid wissen |
|:---:|:---:|:---:|
| <img src="docs/images/step-1.webp" width="250" alt="Flux vor dem Test mit großem Start-Knopf und Verlauf"> | <img src="docs/images/step-2.webp" width="270" alt="Flux beim Messen des Downloads mit Live-Wert und Graph"> | <img src="docs/images/step-3.webp" width="270" alt="Fertiger Test mit Download, Upload, Ping, Jitter und Note"> |
| <kbd>Leertaste</kbd> oder der große Knopf. Der schnellste öffentliche Server ist schon ausgesucht. | Die Zahl zählt, der Graph wächst, und deine Leitung arbeitet mal richtig. | Dein Ergebnis, eine Note, ein Platz im Verlauf und ein Einzeiler zum Weiterschicken. |

Die Note gilt dem **Bufferbloat**: wie viel länger ein Ping braucht, während die Leitung voll ist. Davon hängt ab, ob dein Videoanruf stottert, sobald jemand anders etwas herunterlädt.

| Note | Zusätzliche Wartezeit unter Last | Fühlt sich an wie |
|:---:|---|---|
| 🟢&nbsp;**A+ / A** | unter 30 ms | Anrufen, spielen und laden, alles zugleich. |
| 🟡&nbsp;**B / C** | 30 bis 200 ms | „Sorry, du warst kurz eingefroren.“ |
| 🔴&nbsp;**D / F** | 200 ms und mehr | Alle warten auf den Download. |

## 🏠 Ein kleiner Rundgang

| | |
|:---:|:---:|
| <img src="docs/images/servers.webp" alt="Serverliste nach Ping sortiert, oben ein eigener Server"> | <img src="docs/images/tooltip.webp" alt="Hinweis mit Anbieter, IPv4 und IPv6 und maskierter öffentlicher IP"> |
| **Die Haustür: Server**<br>Passend zu deinem Standort und nach Ping sortiert. Cloudflare und öffentliche LibreSpeed-Server, dazu deine eigenen. | **Das Klingelschild: LAN / WLAN**<br>Drüberfahren zeigt Anbieter, IPv4/IPv6 und deine öffentliche IP, anständig maskiert. Ein Klick kopiert sie. |
| <img src="docs/images/export.webp" alt="Verlauf mit Durchschnitt, Bestwert und Export-Menü"> | <img src="docs/images/own-server.webp" alt="Dialog für einen eigenen LibreSpeed- oder OpenSpeedTest-Server"> |
| **Das Tagebuch: Verlauf**<br>Mit Durchschnitt und Bestwert. Export als CSV oder JSON, praktisch beim Anruf bei der Störungsstelle. | **Das Gästezimmer: Eigener Server**<br>Trag einen LibreSpeed- oder OpenSpeedTest-Server ein, zum Beispiel auf deinem NAS, und teste dein Heimnetz. |

*Alle Screenshots zeigen erfundene Beispieldaten.*

<img src="docs/images/themes.webp" alt="Flux in den Themes Ozean, Wald und Rose sowie hell mit Bernstein"><br>
**Vier Outfits:** Ozean, Wald, Rose und ein helles Bernstein. Deins wählst du über den Regler-Knopf in der Titelleiste.

## 🕵️ Ehrliche Ergebnisse

Ein Speedtest lässt sich leicht täuschen. Flux gibt sich Mühe, es nicht zu sein.

**Benutzt gerade jemand die Leitung?** Vor jedem Test horcht Flux eine Sekunde lang. Ist dein Rechner schon beschäftigt (Spiele-Update, Cloud-Abgleich), sagt es dir Bescheid:

<div align="center">
<img src="docs/images/warning.webp" width="560" alt="Warnung: 42 Mbps Hintergrundlast erkannt, Ergebnis eventuell verfälscht">
</div>

**Gehen Pakete verloren?** Flux pingt während des Tests den Testserver. Bei 0 % siehst du gar nichts. Darüber erscheint eine kleine Marke:

<div align="center">
<img src="docs/images/loss.webp" width="560" alt="Ping-Feld mit kleiner Marke: 1,5 Prozent Paketverlust">
</div>

**Und noch ein paar Kleinigkeiten:**

- 🌍 **Spricht Deutsch und Englisch:** wie dein System, umschaltbar in den Einstellungen.
- 🎨 **Deine Farben:** hell, dunkel oder wie dein System, dazu sechs Farbthemen. Derselbe Tropfen in neuen Outfits.
- 📋 **Angeben in einer Zeile:** `Flux · CF·FRA · ↓ 205 Mbps · ↑ 38.4 Mbps · 13.8 ms · Bufferbloat A`
- 📏 **Vorher und nachher:** Ein Klick auf einen Eintrag im Verlauf lässt ihn als Referenzlinie im Graphen stehen. Neuer Router, neues Kabel, neue Ausreden.
- 🔢 **Mbps oder MB/s:** Ein Klick auf die Download- oder Upload-Karte wechselt.
- 💸 **Kriegst du, was du bezahlst?** Trag deinen Tarif in die Einstellungsdatei ein, und er erscheint als gestrichelte Linie.
- ⚡ **Leichtfüßig:** kein verkleideter Webbrowser, kein Symbol im Systemabschnitt, und nach dem Schließen läuft nichts weiter.

## 📦 Installieren

**Einfach herunterladen** aus dem [neuesten Release](https://github.com/elbecode-dev/Flux/releases/latest):

| Du nutzt | Nimm | Dann |
|---|---|---|
| **Linux** (x86_64, ab glibc 2.34) | `Flux-x86_64.AppImage` | `chmod +x Flux-x86_64.AppImage` und starten. Python und Qt sind dabei. |
| **Windows** | `Flux-Windows.zip` | Entpacken, dann im Ordner `Flux` die `Flux.exe` doppelklicken. Der Ordner muss zusammenbleiben. Sie ist nicht signiert, deshalb warnt Windows beim ersten Start. |

Unter X11 fehlt auf manchen Systemen noch `libxcb-cursor0`.

**Oder unter Linux ins Anwendungsmenü**, aus dem Quellcode (Python 3, PyQt6 und Qt 6.9 oder neuer):

```bash
git clone https://github.com/elbecode-dev/Flux.git
cd Flux
./install.sh
```

Unter Arch und CachyOS heißen die beiden Pakete `python-pyqt6` und `qt6-declarative`.

| Ich will … | Dann … |
|---|---|
| **aktualisieren** | `git pull`, dann noch einmal `./install.sh` |
| **Tschüss sagen** | `./install.sh --uninstall`. Der Verlauf bleibt, falls du Fluxi vermisst. |
| **die Downloads selbst bauen** | AppImage: `./packaging/build-appimage.sh`. Windows: **Actions → Windows-Build → Run workflow**. |

| Du nutzt | So gut kennen wir das |
|---|---|
| CachyOS | Hier ist Flux zu Hause, gebaut und ausprobiert. |
| Anderes Linux | Dafür gibt es das AppImage, ausprobiert haben wir es dort aber noch nicht. Meld dich! |
| Windows | GitHub baut es, lässt die Tests laufen und öffnet das Fenster. Der Alltag ist noch ungetestet. |

## 🤝 Ein Speedtest mit Manieren

- **Er ist hungrig und sagt es auch.** Ein Test überträgt viele hundert Megabyte, bei schnellen Anschlüssen mehrere Gigabyte. Am Handy-Hotspot lieber zweimal überlegen.
- **Kein Konto, kein Tracking, keine Werbung.**
- **Du weißt, mit wem er spricht:** librespeed.org für die Serverliste, die öffentlichen Server für einen kurzen Ping, Cloudflare und den gewählten Server für den Test. Jeder davon sieht deine IP-Adresse, wie jede Webseite auch.
- **Die Anbieter-Abfrage wartet auf dich.** Erst wenn du über das LAN/WLAN-Zeichen fährst, fragt Flux bei [ipinfo.io](https://ipinfo.io) nach. Mit `"isp_lookup": false` schaltest du das ab. Die IP wird weder gespeichert noch exportiert.
- **Dein Verlauf bleibt zu Hause**, in einer kleinen Datei auf deinem Rechner.

## 💬 Häufig gefragt

**Warum liegt mein Ergebnis unter dem, was im Vertrag steht?**<br>
WLAN, eine volle Leitung oder ein weit entfernter Server. Probier ein Kabel und einen zweiten Server, bevor du irgendwo anrufst.

**Warum sind zwei Tests verschieden?**<br>
Das Internet teilen sich viele. Dafür gibt es den Durchschnitt unter dem Verlauf.

**Warum zeigt mein Server keinen Paketverlust?**<br>
Manche Server antworten nicht auf Ping. Dann zeigt Flux lieber nichts als eine Vermutung.

**Misst Flux im Hintergrund?**<br>
Nein. Es misst, wenn du es sagst.

**Wurden Tropfen verletzt?**<br>
Nein. Jeder Testtropfen wird vollständig wiederverwertet.

## ⌨️ Für Tastaturmenschen

| Taste | Wirkung |
|---|---|
| <kbd>Leertaste</kbd> | Test starten oder abbrechen |
| <kbd>R</kbd> | Server neu prüfen und sortieren |
| <kbd>Strg</kbd>+<kbd>C</kbd> | Letztes Ergebnis als Einzeiler kopieren |
| <kbd>Esc</kbd> | Dialog schließen, Referenzlinie lösen |

<details>
<summary>⚙️ Einstellungsdatei</summary>

<br>

`config.json` liegt unter `~/.local/share/flux-app/` (Windows: `%LOCALAPPDATA%\flux-app\`), daneben der Verlauf.

```json
{
  "plan_download_mbps": 250,
  "plan_upload_mbps": 40,
  "language": "auto",
  "appearance": "dark",
  "color_theme": "aurora",
  "isp_lookup": true,
  "custom_servers": [{"name": "NAS", "url": "http://192.168.1.10:3000"}]
}
```

Eigene Server wählt Flux nie von selbst aus.

</details>

## 🛠️ Hilf mit

Fehler gefunden oder eine Idee? Mach ein [Issue](https://github.com/elbecode-dev/Flux/issues) auf, auf Deutsch oder Englisch, oder schreib an [hallo@elbecode.dev](mailto:hallo@elbecode.dev). Wir freuen uns über jede Nachricht.

<details>
<summary>Für Entwickler: starten, testen, zurechtfinden</summary>

<br>

```bash
python -m flux_app                    # aus dem Quellordner starten
python -m unittest discover tests     # Tests, ohne Internet
python packaging/smoke.py --measure   # Fenster laden und kurz echt messen
```

- `flux_app/engine.py`: Server und Messung, reines Python
- `flux_app/probes.py`: Paketverlust und Hintergrundlast
- `flux_app/app.py`: verbindet beides mit der Oberfläche
- `flux_app/qml/`: das Fenster; `Mascot.qml` ist Fluxi

</details>

## ☕ Kaffee

<a href="https://buymeacoffee.com/elbecode"><img src="docs/art/coffee-qr.webp" align="right" width="170" alt="QR-Code zu buymeacoffee.com/elbecode"></a>

Flux ist kostenlos und bleibt es. Hat es einen Streit ums WLAN geschlichtet und du magst Danke sagen? Dann [spendier uns einen Kaffee](https://buymeacoffee.com/elbecode). Fluxi trinkt ohnehin nur Wasser.

<br clear="right">

<div align="center">

<sub>© 2026 Christian ([elbecode.dev](https://www.elbecode.dev)) · [GPL-3.0](LICENSE): Du darfst Flux benutzen, ändern und weitergeben. Eine geänderte Fassung bleibt dabei unter derselben Lizenz offen.</sub>

</div>
