"""Öffentliche Adresse, Anbieter und Protokoll für den Tooltip am Verbindungs-Badge."""

from __future__ import annotations

import http.client
import ipaddress
import json
import re
import socket

from .engine import MeasurementError, _get_text

PROBE_HOST = "speed.cloudflare.com"
ISP_URL = "https://ipinfo.io/json"


def _reaches(family: int) -> bool:
    try:
        infos = socket.getaddrinfo(PROBE_HOST, 443, family, socket.SOCK_STREAM)
        with socket.socket(family, socket.SOCK_STREAM) as s:
            s.settimeout(2.0)
            s.connect(infos[0][4])
        return True
    except OSError:
        return False


def _valid_ip(text: str) -> str:
    try:
        return str(ipaddress.ip_address(text.strip()))
    except ValueError:
        return ""


def lookup(ask_isp: bool = True) -> dict[str, str]:
    """{"ip", "isp", "protocols"}; unbekannte Werte bleiben leer.

    Der Anbietername kommt von ipinfo.io; mit `ask_isp=False` wird nur Cloudflare gefragt,
    das Flux ohnehin zum Messen benutzt.
    """
    result = {"ip": "", "isp": "", "protocols": ""}
    if ask_isp:
        try:
            data = json.loads(_get_text(ISP_URL))
            result["ip"] = _valid_ip(str(data.get("ip", "")))
            result["isp"] = re.sub(r"^AS\d+\s+", "", str(data.get("org", "")))[:60]
        except (OSError, http.client.HTTPException, MeasurementError, ValueError, AttributeError):
            pass
    if not result["ip"]:
        try:
            trace = _get_text(f"https://{PROBE_HOST}/cdn-cgi/trace")
            match = re.search(r"^ip=(.+)$", trace, re.MULTILINE)
            result["ip"] = _valid_ip(match[1]) if match else ""
        except (OSError, http.client.HTTPException, MeasurementError):
            pass
    found = [
        name for name, family in (("IPv4", socket.AF_INET), ("IPv6", socket.AF_INET6))
        if _reaches(family)
    ]
    result["protocols"] = " + ".join(found)
    return result


def mask(ip: str) -> str:
    """Nur der Netzanfang bleibt lesbar, damit ein Bildschirmfoto nichts verrät."""
    if not ip:
        return ""
    if ":" in ip:
        return ":".join(ipaddress.ip_address(ip).exploded.split(":")[:2]) + ":••••"
    return ".".join(ip.split(".")[:2]) + ".•••.•••"
