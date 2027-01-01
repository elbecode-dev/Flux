"""Messlogik über direkte HTTP-Streams (nur Standardbibliothek, kein Qt)."""

from __future__ import annotations

import http.client
import json
import re
import socket
import ssl
import statistics
import struct
import sys
import threading
import time
import unicodedata
from collections import deque
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from typing import NamedTuple
from urllib.parse import urljoin, urlsplit

from .i18n import tr

USER_AGENT = "flux-app/1.0"
LIBRESPEED_LIST = "https://librespeed.org/backend-servers/servers.php"

TIMEOUT = 6.0
PING_SAMPLES = 12
STREAMS_DOWN = 6
STREAMS_UP = 4
DURATION = 10.0
WARMUP = 2.0
CHUNK = 64 * 1024

# Nur Linux verrät, wie viel noch unversendet im Socket liegt. Anderswo zählen diese Bytes mit;
# im eingeschwungenen Zustand hebt sich das über die Messdauer weitgehend auf.
if sys.platform == "linux":
    import fcntl
    SIOCOUTQ = 0x5411
else:
    fcntl = None

_ssl_ctx = ssl.create_default_context()


class Cancelled(Exception):
    pass


class MeasurementError(Exception):
    pass


class HttpStatusError(MeasurementError):
    def __init__(self, status: int, retry_after: str | None = None):
        self.status = status
        if status != 429:
            message = tr("Server antwortet mit HTTP {status}").format(status=status)
        elif retry_after and retry_after.isdigit():
            message = tr("Server drosselt (429), erneut in ca. {minutes} Min.").format(
                minutes=-(-int(retry_after) // 60))
        else:
            message = tr("Server drosselt (429), bitte später erneut")
        super().__init__(message)


def describe(exc: Exception) -> str:
    """Kurze, lesbare Fehlerbeschreibung für die UI."""
    match exc:
        case MeasurementError():
            return str(exc)
        case socket.gaierror():
            return tr("DNS-Auflösung fehlgeschlagen, Internet verbunden?")
        case TimeoutError():
            return tr("Zeitüberschreitung")
        case ConnectionRefusedError():
            return tr("Verbindung abgelehnt")
        case ssl.SSLCertVerificationError():
            return tr("Ungültiges TLS-Zertifikat")
        case ConnectionError() | http.client.RemoteDisconnected():
            return tr("Verbindung vom Server getrennt")
        case OSError():
            return exc.strerror or tr("Netzwerkfehler")
    return str(exc) or type(exc).__name__


@dataclass(frozen=True)
class Server:
    name: str
    ping_url: str
    # Bei HTTP 429 wird zur jeweils nächsten (kleineren) Download-URL gewechselt.
    down_urls: tuple[str, ...]
    up_url: str | None
    up_bytes: int = 10_000_000
    down_streams: int = STREAMS_DOWN
    local: bool = False  # selbst eingetragener Server, etwa im Heimnetz


def _librespeed(name: str, base: str, down: str = "backend/garbage.php",
                up: str = "backend/empty.php", streams: int = STREAMS_DOWN) -> Server:
    base = base.rstrip("/") + "/"
    down = urljoin(base, down)
    return Server(
        name=name,
        ping_url=base,
        down_urls=(down + ("&" if "?" in down else "?") + "ckSize=100",),
        up_url=urljoin(base, up),
        down_streams=streams,
    )


def _download_only(name: str, url: str) -> Server:
    return Server(name=name, ping_url=url, down_urls=(url,), up_url=None,
                  down_streams=2)  # Hetzner erlaubt max. 2 parallele Abrufe pro IP


# Cloudflare limitiert große Einzelabrufe (ab ca. 10 MB) pro IP, kleinere bleiben erlaubt.
# Durch Anycast antwortet überall auf der Welt ein Standort in der Nähe.
CLOUDFLARE = Server(
    name="Cloudflare",
    ping_url="https://speed.cloudflare.com/",
    down_urls=tuple(
        f"https://speed.cloudflare.com/__down?bytes={n}" for n in (25_000_000, 5_000_000, 1_000_000)
    ),
    up_url="https://speed.cloudflare.com/__up",
    up_bytes=20_000_000,
)

# Server, die nicht in der öffentlichen LibreSpeed-Liste stehen, je mit Ländercode.
EXTRA = (
    # wilhelm.tel bedient nur wenige Verbindungen gleichzeitig; ab 3 Streams brechen die Werte ein.
    ("DE", _librespeed("DE · Hamburg (wilhelm.tel)", "https://speedtest.wtnet.de/", streams=2)),
    ("DE", _librespeed("DE · Ulm (IN-Ulm)", "https://speedtest.in-ulm.de/", "garbage.php", "empty.php")),
    ("DE", _download_only("DE · Nürnberg (Hetzner)", "https://nbg1-speed.hetzner.com/100MB.bin")),
    ("DE", _download_only("DE · Falkenstein (Hetzner)", "https://fsn1-speed.hetzner.com/100MB.bin")),
    ("US", _download_only("US · Ashburn (Hetzner)", "https://ash-speed.hetzner.com/100MB.bin")),
    ("US", _download_only("US · Hillsboro (Hetzner)", "https://hil-speed.hetzner.com/100MB.bin")),
    ("SG", _download_only("SG · Singapore (Hetzner)", "https://sin-speed.hetzner.com/100MB.bin")),
)

# So heißen die Länder in der LibreSpeed-Liste.
_COUNTRIES = dict(pair.split(":") for pair in (
    "argentina:AR australia:AU austria:AT belgium:BE brazil:BR bulgaria:BG canada:CA chile:CL "
    "china:CN croatia:HR denmark:DK england:GB estonia:EE finland:FI france:FR germany:DE "
    "greece:GR hungary:HU iceland:IS india:IN indonesia:ID ireland:IE israel:IL italy:IT japan:JP "
    "latvia:LV lithuania:LT luxembourg:LU mexico:MX netherlands:NL norway:NO poland:PL "
    "portugal:PT romania:RO russia:RU serbia:RS singapore:SG slovakia:SK slovenia:SI spain:ES "
    "sweden:SE switzerland:CH taiwan:TW turkey:TR ukraine:UA usa:US vietnam:VN"
).split()) | {
    "czech republic": "CZ", "hong kong": "HK", "new zealand": "NZ", "south africa": "ZA",
    "south korea": "KR", "united kingdom": "GB", "united states": "US",
    # Manche US-Einträge nennen nur den Bundesstaat.
    "california": "US", "florida": "US", "illinois": "US", "michigan": "US", "nevada": "US",
    "new jersey": "US", "ohio": "US", "oregon": "US", "texas": "US", "virginia": "US",
    "washington": "US",
}


def _parse_name(name: str) -> tuple[str, str]:
    """(Ländercode, Anzeigename) aus »Los Angeles, United States (1) (Clouvider)«."""
    match = re.fullmatch(r"(.+?)\s*(?:\(\d+\)\s*)?\(([^()]+)\)", name.strip())
    if match:
        parts = [part.strip() for part in match[1].split(",")]
        if len(parts) > 1 and (code := _COUNTRIES.get(parts[-1].lower())):
            return code, f"{code} · {parts[0]} ({match[2]})"
    return "", name


def _connect(url: str) -> tuple[http.client.HTTPConnection, str]:
    u = urlsplit(url)
    path = (u.path or "/") + (f"?{u.query}" if u.query else "")
    if u.scheme == "https":
        conn = http.client.HTTPSConnection(u.hostname, u.port, timeout=TIMEOUT, context=_ssl_ctx)
    else:
        conn = http.client.HTTPConnection(u.hostname, u.port, timeout=TIMEOUT)
    return conn, path


def _tcp_rtt(family: int, addr: tuple, timeout: float) -> float:
    with socket.socket(family, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        t0 = time.perf_counter()
        s.connect(addr)
        return (time.perf_counter() - t0) * 1000


def _resolve(url: str) -> list[tuple[int, tuple]]:
    u = urlsplit(url)
    port = u.port or (443 if u.scheme == "https" else 80)
    infos = socket.getaddrinfo(u.hostname, port, type=socket.SOCK_STREAM)
    return [(i[0], i[4]) for i in infos]


def _quick_latency(url: str) -> float | None:
    try:
        family, addr = _resolve(url)[0]
        return min(_tcp_rtt(family, addr, 1.5) for _ in range(2))
    except OSError:
        return None


def _get_text(url: str) -> str:
    conn, path = _connect(url)
    try:
        conn.request("GET", path, headers={"User-Agent": USER_AGENT})
        resp = conn.getresponse()
        if resp.status != 200:
            raise MeasurementError(f"HTTP {resp.status}")
        return resp.read().decode()
    finally:
        conn.close()


def discover_servers(
    limit: int = 14, own: tuple[Server, ...] = ()
) -> tuple[list[tuple[Server, float | None]], str]:
    """Eigene Server zuerst, dann die öffentlichen nach Latenz sortiert.

    Das Land verrät Cloudflare. Von dort bleiben die zehn schnellsten Server, dazu so viele aus
    dem Ausland, dass es zusammen etwa `limit` sind, mindestens aber vier. Liefert zusätzlich
    eine Warnung für die UI (leer, wenn alles geklappt hat).
    """
    cloudflare = CLOUDFLARE
    home = ""
    try:
        trace = dict(
            line.split("=", 1)
            for line in _get_text("https://speed.cloudflare.com/cdn-cgi/trace").splitlines()
            if "=" in line
        )
        home = trace.get("loc", "")
        if colo := trace.get("colo"):
            cloudflare = replace(CLOUDFLARE, name=f"Cloudflare · {colo}")
    except (OSError, http.client.HTTPException, MeasurementError):
        pass

    warning = ""
    servers: list[tuple[str, Server]] = list(EXTRA)
    try:
        for entry in json.loads(_get_text(LIBRESPEED_LIST)):
            base = entry["server"]
            if base.startswith("//"):
                base = "https:" + base
            country, name = _parse_name(entry["name"])
            server = _librespeed(name, base, entry["dlURL"], entry["ulURL"])
            host = urlsplit(server.ping_url).hostname
            if all(urlsplit(s.ping_url).hostname != host for _, s in EXTRA):
                servers.append((country, server))
    except (OSError, http.client.HTTPException, MeasurementError, ValueError, KeyError) as exc:
        warning = tr("LibreSpeed-Liste nicht geladen: {error}").format(error=describe(exc))

    candidates = [cloudflare, *(s for _, s in servers), *own]
    with ThreadPoolExecutor(max_workers=32) as pool:
        latency = dict(zip(candidates, pool.map(lambda s: _quick_latency(s.ping_url), candidates)))

    def reachable(found: list[Server]) -> list[tuple[Server, float | None]]:
        answered = [(s, ms) for s in found if (ms := latency[s]) is not None]
        return sorted(answered, key=lambda t: t[1])

    near = reachable([s for country, s in servers if country == home and home])[:10]
    abroad = reachable([s for country, s in servers if country != home or not home])
    public = reachable([cloudflare]) + near + abroad[:max(4, limit - len(near))]
    public.sort(key=lambda t: t[1])
    if not public:
        warning = tr("Kein Server erreichbar, Internet verbunden?")
        public = [(cloudflare, None)]
    # Eigene Server bleiben auch dann sichtbar, wenn sie gerade nicht antworten.
    mine = sorted(((s, latency[s]) for s in own), key=lambda t: (t[1] is None, t[1] or 0))
    return [*mine, *public], warning


def fastest_index(servers: list[tuple[Server, float | None]]) -> int:
    """Der schnellste öffentliche Server mit Upload; eigene wählt man von Hand."""
    for usable in (lambda s: not s.local and s.up_url, lambda s: not s.local):
        for index, (server, ms) in enumerate(servers):
            if ms is not None and usable(server):
                return index
    return 0


class _Transfer:
    """Parallele Down- oder Uploads; zählt die übertragenen Bytes pro Stream."""

    def __init__(self, server: Server, upload: bool):
        self.server = server
        self.upload = upload
        self.streams = STREAMS_UP if upload else server.down_streams
        self.counts = [0] * self.streams
        self.socks: list[socket.socket | None] = [None] * self.streams
        self.stop = threading.Event()
        self.last_error = ""
        self.fatal: HttpStatusError | None = None
        self.urls = (server.up_url,) if upload else server.down_urls
        self.level = 0
        self.lock = threading.Lock()
        self.threads = [
            threading.Thread(target=self._run, args=(i,), daemon=True) for i in range(self.streams)
        ]

    def _rejected(self, exc: HttpStatusError, level: int) -> bool:
        """Verarbeitet eine HTTP-Absage; True, wenn sofort erneut versucht werden darf."""
        if exc.status != 429:
            return False
        with self.lock:
            if level < self.level:
                return True
            if level + 1 < len(self.urls):
                self.level += 1
                return True
            self.fatal = exc
            self.stop.set()
            return False

    def _run(self, i: int) -> None:
        payload = memoryview(bytes(CHUNK))
        buf = bytearray(CHUNK)
        self.stop.wait(0.1 * i)  # Streams leicht versetzt starten, schont Server mit Anfragelimit
        while not self.stop.is_set():
            level = self.level
            url = self.urls[level]
            assert url is not None
            conn, path = _connect(url)
            try:
                conn.connect()
                self.socks[i] = conn.sock
                while not self.stop.is_set():
                    if self.upload:
                        conn.putrequest("POST", path)
                        conn.putheader("User-Agent", USER_AGENT)
                        conn.putheader("Content-Type", "application/octet-stream")
                        conn.putheader("Content-Length", str(self.server.up_bytes))
                        conn.endheaders()
                        left = self.server.up_bytes
                        while left and not self.stop.is_set():
                            n = min(left, CHUNK)
                            conn.send(payload[:n])
                            self.counts[i] += n
                            left -= n
                        if left:
                            break
                    else:
                        conn.request("GET", path, headers={
                            "User-Agent": USER_AGENT, "Accept-Encoding": "identity",
                        })
                    resp = conn.getresponse()
                    if not 200 <= resp.status < 300:
                        raise HttpStatusError(resp.status, resp.getheader("Retry-After"))
                    while not self.stop.is_set():
                        n = resp.readinto(buf)
                        if not n:
                            break
                        if not self.upload:
                            self.counts[i] += n
                    if resp.will_close or level != self.level:
                        break
                    self.socks[i] = conn.sock
            except (OSError, http.client.HTTPException, MeasurementError) as exc:
                if isinstance(exc, HttpStatusError) and self._rejected(exc, level):
                    continue
                if not self.stop.is_set():
                    self.last_error = describe(exc)
                    self.stop.wait(0.5)
            finally:
                self.socks[i] = None
                conn.close()

    def transferred(self) -> int:
        total = sum(self.counts)
        if self.upload and fcntl is not None:
            # Bytes, die noch im Sendepuffer des Kernels liegen, sind nicht übertragen.
            for sock in self.socks:
                try:
                    if sock is not None:
                        raw = fcntl.ioctl(sock.fileno(), SIOCOUTQ, bytes(4))
                        total -= struct.unpack("i", raw)[0]
                except (OSError, ValueError):
                    pass
        return max(total, 0)

    def close(self) -> None:
        self.stop.set()
        for sock in self.socks:
            try:
                if sock is not None:
                    sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
        deadline = time.monotonic() + 1.0
        for t in self.threads:
            t.join(max(0.0, deadline - time.monotonic()))


class Latency(NamedTuple):
    ping: float
    jitter: float
    target: tuple[int, tuple]


class Throughput(NamedTuple):
    mbps: float
    loaded_ping: float | None  # Median der Ping-Messung unter Last in ms


class _LoadedPing(threading.Thread):
    """Misst während der Übertragung laufend die Latenz (TCP-Handshake auf der gleichen Leitung)."""

    TIMEOUT = 1.5

    def __init__(self, target: tuple[int, tuple], stop: threading.Event):
        super().__init__(daemon=True)
        self.target = target
        self.stop = stop
        self.samples: list[tuple[float, float]] = []

    def run(self) -> None:
        while not self.stop.wait(0.15):
            try:
                ms = _tcp_rtt(*self.target, self.TIMEOUT)
            except TimeoutError:
                ms = self.TIMEOUT * 1000  # untere Grenze: mindestens so schlecht
            except OSError:
                continue
            self.samples.append((time.monotonic(), ms))

    def recent(self) -> float | None:
        values = [ms for _, ms in self.samples[-5:]]
        return statistics.median(values) if values else None

    def result(self, since: float) -> float | None:
        values = [ms for t, ms in self.samples if t >= since] or [ms for _, ms in self.samples]
        return statistics.median(values) if values else None


def bufferbloat_grade(delta_ms: float) -> str:
    """Note nach Zusatzlatenz unter Last (Skala wie bei Waveform)."""
    for limit, grade in ((5, "A+"), (30, "A"), (60, "B"), (200, "C"), (400, "D")):
        if delta_ms < limit:
            return grade
    return "F"


_CITY_CODES = {
    "frankfurt": "FRA", "hamburg": "HAM", "ulm": "ULM", "nurnberg": "NUE", "falkenstein": "FSN",
    "berlin": "BER", "munchen": "MUC", "leipzig": "LEJ", "amsterdam": "AMS", "prague": "PRG",
    "london": "LON", "poznan": "POZ", "belgrade": "BEG", "atlanta": "ATL", "chicago": "CHI",
    "denver": "DEN", "detroit": "DTW", "grand rapids": "GRR", "helsinki": "HEL",
    "las vegas": "LAS", "los angeles": "LAX", "new york": "NYC", "roma": "ROM", "tokyo": "TYO",
    "ashburn": "IAD", "hillsboro": "HIO", "singapore": "SIN",
}

# Vorsilben eigener Server; »Eigener · « stand bis 1.1 im Verlauf.
OWN_PREFIXES = ("⌂ ", "Eigener · ")


def server_tag(name: str) -> str:
    """Kurzkürzel für die Verlaufstabelle, z. B. »FRA« oder »CF·FRA«."""
    for prefix in OWN_PREFIXES:
        if name.startswith(prefix):
            return name.removeprefix(prefix).replace(" ", "")[:6]
    if name.startswith("Cloudflare"):
        return "CF·" + name.rpartition("· ")[2].strip()[:3].upper() if "·" in name else "CF"
    city = re.split(r"[,(]", re.sub(r"^[A-Z]{2} · ", "", name), maxsplit=1)[0].strip()
    plain = unicodedata.normalize("NFKD", city).encode("ascii", "ignore").decode().lower()
    return _CITY_CODES.get(plain) or (plain.replace(" ", "")[:3].upper() or "?")


def measure_latency(
    server: Server, cancelled: Callable[[], bool], on_progress: Callable[[float], None]
) -> Latency:
    """Liefert Ping und Jitter in ms, gemessen über TCP-Handshakes."""
    try:
        addresses = _resolve(server.ping_url)
    except OSError as exc:
        raise MeasurementError(tr("DNS-Auflösung fehlgeschlagen: {error}").format(error=exc)) from exc

    target = None
    for family, addr in addresses:
        try:
            _tcp_rtt(family, addr, 2.0)
            target = (family, addr)
            break
        except OSError:
            continue
    if target is None:
        raise MeasurementError(tr("Server nicht erreichbar"))

    samples: list[float] = []
    for n in range(PING_SAMPLES):
        if cancelled():
            raise Cancelled
        try:
            samples.append(_tcp_rtt(*target, 2.0))
        except OSError:
            pass
        on_progress((n + 1) / PING_SAMPLES)
        time.sleep(0.08)

    if len(samples) < 3:
        raise MeasurementError(tr("Zu viele Timeouts bei der Ping-Messung"))
    jitter = statistics.fmean(abs(a - b) for a, b in zip(samples, samples[1:]))
    return Latency(statistics.median(samples), jitter, target)


def measure_throughput(
    server: Server,
    upload: bool,
    cancelled: Callable[[], bool],
    on_sample: Callable[[float, float, float | None], None],
    target: tuple[int, tuple] | None = None,
) -> Throughput:
    """Durchsatz in Mbps (ohne Anlaufphase) plus Ping unter Last.

    on_sample(fortschritt, mbps, ping_unter_last_ms oder None) kommt etwa 10-mal pro Sekunde.
    """
    transfer = _Transfer(server, upload)
    loaded = _LoadedPing(target, transfer.stop) if target else None
    for t in transfer.threads:
        t.start()
    if loaded:
        loaded.start()

    start = time.monotonic()
    window: deque[tuple[float, int]] = deque([(start, 0)])
    base: tuple[float, int] | None = None
    first_byte: float | None = None
    try:
        while True:
            time.sleep(0.1)
            if cancelled():
                raise Cancelled
            if transfer.fatal:
                raise transfer.fatal
            now, total = time.monotonic(), transfer.transferred()
            elapsed = now - start

            window.append((now, total))
            while len(window) > 2 and now - window[0][0] > 0.8:
                window.popleft()
            t0, b0 = window[0]
            on_sample(
                min(elapsed / DURATION, 1.0),
                max(total - b0, 0) * 8 / (now - t0) / 1e6,
                loaded.recent() if loaded and elapsed > 0.8 else None,
            )

            if first_byte is None and total > 0:
                first_byte = now
            # Anlaufphase zählt ab dem ersten Byte, nicht ab dem Teststart.
            if base is None and first_byte is not None and now - first_byte >= WARMUP:
                base = (now, total)
            if total == 0 and elapsed > TIMEOUT and transfer.last_error:
                raise MeasurementError(transfer.last_error)
            if elapsed >= DURATION and base is not None and now - base[0] >= 3.0:
                break
            if elapsed >= DURATION + 6:  # Server mit sehr spätem Start
                break
    finally:
        transfer.close()

    if total == 0:
        raise MeasurementError(transfer.last_error or tr("Keine Daten übertragen"))
    t0, b0 = base if base and now > base[0] else (start, 0)
    mbps = max(total - b0, 0) * 8 / (now - t0) / 1e6
    if mbps < 0.01:
        raise MeasurementError(transfer.last_error or tr("Server hat die Übertragung gestoppt"))
    return Throughput(mbps, loaded.result(start + WARMUP) if loaded else None)
