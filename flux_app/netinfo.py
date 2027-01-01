"""Erkennt, über welche Schnittstelle die Standardroute läuft (LAN, WLAN oder VPN)."""

from __future__ import annotations

import socket
import sys
from pathlib import Path

SYS_NET = Path("/sys/class/net")
VPN_PREFIXES = ("tun", "tap", "wg", "ppp", "tailscale", "zt", "proton", "mullvad", "nordlynx")


def _default_routes() -> list[tuple[int, str]]:
    """(Metrik, Schnittstelle) aller Standardrouten, IPv4 und IPv6."""
    routes: list[tuple[int, str]] = []
    try:
        for line in Path("/proc/net/route").read_text().splitlines()[1:]:
            iface, dest, _gw, flags, *_rest, metric, mask, _mtu, _win, _irtt = line.split()
            if dest == "00000000" and mask == "00000000" and int(flags, 16) & 1:
                routes.append((int(metric), iface))
    except (OSError, ValueError):
        pass
    try:
        for line in Path("/proc/net/ipv6_route").read_text().splitlines():
            dest, plen, _src, _slen, _gw, metric, _ref, _use, flags, iface = line.split()
            if dest == "0" * 32 and plen == "00" and int(flags, 16) & 1 and iface != "lo":
                routes.append((int(metric, 16), iface))
    except (OSError, ValueError):
        pass
    return sorted(routes)


def _kind(iface: str) -> str:
    base = SYS_NET / iface
    if (base / "wireless").exists() or (base / "phy80211").exists():
        return "WLAN"
    if iface.startswith(VPN_PREFIXES):
        return "VPN"
    try:
        if (base / "type").read_text().strip() == "1":  # ARPHRD_ETHER
            return "LAN"
    except OSError:
        pass
    return ""


def _local_address() -> str:
    """Eigene Adresse auf der Standardroute; »connect« sendet bei UDP nichts."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("1.1.1.1", 53))
            return s.getsockname()[0]
    except OSError:
        return ""


def _qt_connection() -> tuple[str, str]:
    """Für Windows: die Schnittstelle zur eigenen Adresse bei Qt nachschlagen."""
    from PyQt6.QtNetwork import QNetworkInterface

    address = _local_address()
    if not address:
        return "", ""
    for iface in QNetworkInterface.allInterfaces():
        if all(entry.ip().toString() != address for entry in iface.addressEntries()):
            continue
        name = iface.humanReadableName()
        kind = iface.type()
        types = QNetworkInterface.InterfaceType
        words = ("vpn", "wireguard", "tailscale", "zerotier", "tap-", "proton", "mullvad", "nordlynx")
        if kind == types.Ppp or any(word in name.lower() for word in words):
            return "VPN", name
        if kind == types.Wifi:
            return "WLAN", name
        if kind == types.Ethernet:
            return "LAN", name
    return "", ""


def active_connection() -> tuple[str, str]:
    """Liefert (Art, Schnittstelle), z. B. ("WLAN", "wlan0"); leer, wenn unbekannt."""
    if sys.platform != "linux":
        return _qt_connection()
    for _metric, iface in _default_routes():
        if kind := _kind(iface):
            return kind, iface
    return "", ""
