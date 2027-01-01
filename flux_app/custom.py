"""Eigene LibreSpeed- oder OpenSpeedTest-Server, vor allem für Messungen im Heimnetz."""

from __future__ import annotations

import http.client
from urllib.parse import urlsplit, urlunsplit

from .engine import USER_AGENT, Server, _connect, _librespeed

PREFIX = "Eigener · "
TYPES = ("librespeed", "openspeedtest")


def normalize_url(text: str) -> str:
    """Macht aus »192.168.1.10:3000« eine Basisadresse mit Schema und Schrägstrich."""
    text = text.strip()
    if "://" not in text:
        text = "http://" + text
    u = urlsplit(text)
    if u.scheme not in ("http", "https") or not u.hostname or any(c.isspace() for c in u.netloc):
        raise ValueError("Bitte eine http- oder https-Adresse angeben")
    u.port  # wirft ValueError bei ungültigem Port
    path = u.path
    if "." in path.rsplit("/", 1)[-1]:  # …/index.html
        path = path.rsplit("/", 1)[0]
    return urlunsplit((u.scheme, u.netloc, path.rstrip("/") + "/", "", ""))


def _delivers_data(url: str) -> bool:
    try:
        conn, path = _connect(url)
        try:
            conn.request("GET", path, headers={"User-Agent": USER_AGENT})
            resp = conn.getresponse()
            kind = (resp.getheader("Content-Type") or "").lower()
            # Eine HTML-Seite mit Status 200 ist eine Startseite, kein Messendpunkt.
            return resp.status == 200 and not kind.startswith("text/html") and len(resp.read(2048)) >= 1024
        finally:
            conn.close()
    except (OSError, ValueError, http.client.HTTPException):
        return False


def detect(url: str) -> dict[str, str] | None:
    """Findet heraus, welche Software unter der Adresse antwortet."""
    base = normalize_url(url)
    for backend in ("backend/", ""):
        if _delivers_data(f"{base}{backend}garbage.php?ckSize=1"):
            return {"url": base, "type": "librespeed", "backend": backend}
    if _delivers_data(f"{base}downloading"):
        return {"url": base, "type": "openspeedtest", "backend": ""}
    return None


def build(entry: dict) -> Server | None:
    """Server aus einem Eintrag der config.json; None, wenn der Eintrag unbrauchbar ist."""
    try:
        base = normalize_url(str(entry["url"]))
    except (KeyError, TypeError, ValueError):
        return None
    name = PREFIX + (str(entry.get("name") or "").strip() or urlsplit(base).netloc)[:40]
    kind = entry.get("type")
    if kind not in TYPES:
        found = detect(base)
        if found is None:
            # Nicht erreichbar oder unbekannt: trotzdem zeigen, als LibreSpeed versuchen.
            found = {"type": "librespeed", "backend": "backend/"}
        kind, entry = found["type"], {**entry, "backend": found["backend"]}
    if kind == "openspeedtest":
        # Das mitgelieferte nginx nimmt höchstens 35 MB je Upload an.
        return Server(name, base, (base + "downloading",), base + "upload",
                      up_bytes=25_000_000, local=True)
    backend = entry.get("backend", "backend/")
    server = _librespeed(name, base, f"{backend}garbage.php", f"{backend}empty.php")
    return Server(server.name, server.ping_url, server.down_urls, server.up_url, local=True)
