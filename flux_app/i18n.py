"""Deutsch und Englisch. Die deutschen Texte im Quellcode sind die Schlüssel, hier steht Englisch."""

from __future__ import annotations

from datetime import datetime

LANGUAGES = ("de", "en")

_language = "de"

EN = {
    # Startknopf und Statuszeile
    "Start": "Start",
    "Nochmal": "Again",
    "Ping": "Ping",
    "Frei?": "Clear?",
    "abbrechen": "cancel",
    "Leitung …": "Line …",
    "Latenz …": "Latency …",
    "Test starten": "Start test",
    "Test abbrechen": "Cancel test",
    "Ergebnis kopieren": "Copy result",
    "Als Einzeiler kopieren (Strg+C)": "Copy as one line (Ctrl+C)",
    "⚠ {mbps} Mbps Hintergrundlast erkannt – Ergebnis evtl. verfälscht":
        "⚠ {mbps} Mbps of background traffic – result may be skewed",
    # Messwerte und Graph
    "Download": "Download",
    "Upload": "Upload",
    "Jitter": "Jitter",
    "Bufferbloat": "Bufferbloat",
    "ms": "ms",
    "%1 ms": "%1 ms",
    "unter Last": "under load",
    "%1 % Verlust": "%1 % loss",
    "<span style='color:%1'>Klick: zwischen Mbps und MB/s wechseln</span>":
        "<span style='color:%1'>Click: switch between Mbps and MB/s</span>",
    "50-GB-Spiel": "50 GB game",
    "10-GB-ISO": "10 GB ISO",
    "4K-Streams (25 Mbps)": "4K streams (25 Mbps)",
    "%1 parallel": "%1 at once",
    "reicht nicht": "not enough",
    "<b>Bufferbloat %1</b>: Der Ping steigt unter Last um %2 ms (%3 → %4 ms).<br>"
    "<span style='color:%5'>A+ &lt;5 ms · A &lt;30 · B &lt;60 · C &lt;200 · D &lt;400 · F</span>":
        "<b>Bufferbloat %1</b>: under load the ping rises by %2 ms (%3 → %4 ms).<br>"
        "<span style='color:%5'>A+ &lt;5 ms · A &lt;30 · B &lt;60 · C &lt;200 · D &lt;400 · F</span>",
    "Min.": "min",
    "Std.": "h",
    "↓ Download": "↓ Download",
    "↑ Upload": "↑ Upload",
    "··· Ref. %1": "··· Ref. %1",
    "- - Tarif": "- - Plan",
    "max %1 %2": "max %1 %2",
    "%1 %2 %3 %4": "%1 %2 %3 %4",
    # Serverwahl und Verbindung
    "Server": "Server",
    "nur ↓": "↓ only",
    "+ Eigenen Server …": "+ Add your own server …",
    "Standardroute über <b>%1</b> (%2)": "Default route via <b>%1</b> (%2)",
    "Anbieter wird ermittelt …": "Looking up provider …",
    "Anbieter: <b>%1</b>": "Provider: <b>%1</b>",
    "Protokoll: %1": "Protocol: %1",
    " (verbunden über %1)": " (connected via %1)",
    "Öffentliche IP: %1": "Public IP: %1",
    "Klick: vollständige IP kopieren": "Click: copy full IP",
    "Verbindung: %1. Öffentliche IP kopieren": "Connection: %1. Copy public IP",
    "Serverliste aktualisieren": "Refresh server list",
    "Server neu prüfen und sortieren (R)": "Check and sort servers again (R)",
    "WLAN": "Wi-Fi",
    "LAN": "LAN",
    "VPN": "VPN",
    # Verlauf
    "Verlauf": "History",
    "Export": "Export",
    "Als CSV": "As CSV",
    "Als JSON": "As JSON",
    "Leeren": "Clear",
    "Wirklich leeren?": "Really clear?",
    "Zeit": "Time",
    "Jitter %1 ms": "Jitter %1 ms",
    "Paketverlust %1 %": "Packet loss %1 %",
    "Ping unter Last %1 ms · Bufferbloat <b>%2</b>": "Ping under load %1 ms · Bufferbloat <b>%2</b>",
    "Klick: Referenz entfernen": "Click: remove reference",
    "Klick: als Referenz im Graph": "Click: use as reference in the graph",
    "Als Einzeiler kopieren": "Copy as one line",
    "Noch keine Messungen": "No measurements yet",
    "Ø letzte %1": "Ø last %1",
    "Bestwert": "Best",
    # Titelleiste, Dialoge
    "Flux": "Flux",
    "Über Flux": "About Flux",
    "Minimieren": "Minimize",
    "Schließen": "Close",
    "Version %1": "Version %1",
    "Download, Upload, Ping und Bufferbloat messen.": "Measure download, upload, ping and bufferbloat.",
    "elbecode · GPL-3.0": "elbecode · GPL-3.0",
    "Sprache": "Language",
    "Einstellungen": "Settings",
    "Design": "Appearance",
    "System": "System",
    "Hell": "Light",
    "Dunkel": "Dark",
    "Farbthema": "Color theme",
    "Aurora": "Aurora",
    "Ozean": "Ocean",
    "Wald": "Forest",
    "Bernstein": "Amber",
    "Rose": "Rose",
    "Desktop": "Desktop",
    "Ordner öffnen": "Open folder",
    "Eigener Server": "Your own server",
    "LibreSpeed oder OpenSpeedTest, zum Beispiel für Messungen im Heimnetz.":
        "LibreSpeed or OpenSpeedTest, for example to test your home network.",
    "Adresse, z. B. 192.168.1.10:3000": "Address, e.g. 192.168.1.10:3000",
    "Adresse": "Address",
    "Name (optional)": "Name (optional)",
    "Name": "Name",
    "Prüfe …": "Checking …",
    "Hinzufügen": "Add",
    "%1 entfernen": "Remove %1",
    # Meldungen
    "Noch kein Ergebnis zum Kopieren": "No result to copy yet",
    "Ergebnis kopiert": "Result copied",
    "Öffentliche IP kopiert": "Public IP copied",
    "Export fehlgeschlagen: {error}": "Export failed: {error}",
    "{kind} gespeichert in „{folder}“": "{kind} saved to “{folder}”",
    "Das ist keine gültige Adresse.": "That is not a valid address.",
    "Dort antwortet weder LibreSpeed noch OpenSpeedTest.":
        "Neither LibreSpeed nor OpenSpeedTest answers there.",
    "Verlauf konnte nicht gespeichert werden: {error}": "Could not save the history: {error}",
    "Verbindung": "Connection",
    # Messfehler
    "Server antwortet mit HTTP {status}": "Server answers with HTTP {status}",
    "Server drosselt (429), erneut in ca. {minutes} Min.":
        "Server is rate limiting (429), try again in about {minutes} min",
    "Server drosselt (429), bitte später erneut": "Server is rate limiting (429), please try again later",
    "DNS-Auflösung fehlgeschlagen, Internet verbunden?": "DNS lookup failed, is the internet connected?",
    "DNS-Auflösung fehlgeschlagen: {error}": "DNS lookup failed: {error}",
    "Zeitüberschreitung": "Timed out",
    "Verbindung abgelehnt": "Connection refused",
    "Ungültiges TLS-Zertifikat": "Invalid TLS certificate",
    "Verbindung vom Server getrennt": "Server closed the connection",
    "Netzwerkfehler": "Network error",
    "LibreSpeed-Liste nicht geladen: {error}": "Could not load the LibreSpeed list: {error}",
    "Kein Server erreichbar, Internet verbunden?": "No server reachable, is the internet connected?",
    "Server nicht erreichbar": "Server not reachable",
    "Zu viele Timeouts bei der Ping-Messung": "Too many timeouts while measuring ping",
    "Keine Daten übertragen": "No data transferred",
    "Server hat die Übertragung gestoppt": "Server stopped the transfer",
    # Einzeiler und Export
    "Paketverlust": "packet loss",
    "Datum": "Date",
    "Ping ms": "Ping ms",
    "Jitter ms": "Jitter ms",
    "Download Mbps": "Download Mbps",
    "Upload Mbps": "Upload Mbps",
    "Ping unter Last ms": "Ping under load ms",
    "Paketverlust %": "Packet loss %",
    "Hintergrundlast Mbps": "Background traffic Mbps",
    "flux-verlauf": "flux-history",
}


# Nicht strftime("%b"): das folgt der Systemsprache, nicht der in Flux gewählten.
_MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def short_time(when: datetime) -> str:
    """Zeitpunkt für die Verlaufstabelle."""
    day = f"{when:%d.%m.}" if _language == "de" else f"{_MONTHS[when.month - 1]} {when:%d}"
    return f"{day} {when:%H:%M}"


def resolve(setting: str, system: list[str]) -> str:
    """Eingestellte Sprache, sonst die des Systems: Deutsch bei deutschem System, sonst Englisch."""
    if setting in LANGUAGES:
        return setting
    return "de" if system and system[0].lower().startswith("de") else "en"


def set_language(code: str) -> None:
    global _language
    _language = code if code in LANGUAGES else "de"


def language() -> str:
    return _language


def tr(text: str) -> str:
    return EN.get(text, text) if _language == "en" else text
