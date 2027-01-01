"""Beobachtungen neben der eigentlichen Messung: Paketverlust und Hintergrundlast."""

from __future__ import annotations

import os
import select
import socket
import struct
import sys
import threading
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

PROC_NET_DEV = Path("/proc/net/dev")
BACKGROUND_LIMIT_MBPS = 5.0


# --- Paketverlust ---------------------------------------------------------------

def _checksum(data: bytes) -> int:
    if len(data) % 2:
        data += b"\0"
    total = sum(struct.unpack(f"!{len(data) // 2}H", data))
    while total >> 16:
        total = (total & 0xFFFF) + (total >> 16)
    return ~total & 0xFFFF


def _echo_request(family: int, sequence: int) -> bytes:
    kind = 128 if family == socket.AF_INET6 else 8
    payload = b"flux-loss-probe."
    header = struct.pack("!BBHHH", kind, 0, 0, 0, sequence)
    # Bei IPv6 und bei ICMP-Datagrammen unter Linux setzt der Kernel die Prüfsumme selbst.
    return struct.pack("!BBHHH", kind, 0, _checksum(header + payload), 0, sequence) + payload


class LossProbe(threading.Thread):
    """Pingt den Zielserver während des Tests; ohne Root, über ICMP-Datagramme.

    `result()` liefert den Verlust in Prozent oder None, wenn er sich nicht messen lässt
    (kein Recht auf ICMP, Server beantwortet keine Pings, zu wenige Proben).
    """

    INTERVAL = 0.1
    GRACE = 1.0
    MIN_SENT = 20

    def __init__(self, target: tuple[int, tuple]):
        super().__init__(daemon=True)
        self.family, self.address = target[0], target[1][0]
        self.done = threading.Event()
        self.sent = 0
        self.received = 0

    def run(self) -> None:
        try:
            if sys.platform == "win32":
                self._run_windows()
            else:
                self._run_datagram()
        except (OSError, ValueError, AttributeError):
            self.sent = self.received = 0

    def _run_datagram(self) -> None:
        protocol = socket.IPPROTO_ICMPV6 if self.family == socket.AF_INET6 else socket.IPPROTO_ICMP
        reply = 129 if self.family == socket.AF_INET6 else 0
        with socket.socket(self.family, socket.SOCK_DGRAM, protocol) as sock:
            sock.setblocking(False)
            sock.connect((self.address, 0))
            seen: set[int] = set()
            sequence, deadline, next_send = 0, None, time.monotonic()
            while True:
                now = time.monotonic()
                if self.done.is_set() and deadline is None:
                    deadline = now + self.GRACE
                if deadline is not None and (now >= deadline or len(seen) >= self.sent):
                    break
                if deadline is None and now >= next_send:
                    sequence = (sequence + 1) & 0xFFFF
                    try:
                        sock.send(_echo_request(self.family, sequence))
                        self.sent += 1
                    except BlockingIOError:
                        pass  # Sendepuffer voll: diese Probe ging nie auf die Reise
                    next_send = now + self.INTERVAL
                if select.select([sock], [], [], 0.02)[0]:
                    try:
                        packet = sock.recv(256)
                    except OSError:
                        continue
                    if len(packet) >= 8 and packet[0] == reply:
                        seen.add(struct.unpack("!H", packet[6:8])[0])
                        self.received = len(seen)

    def _run_windows(self) -> None:
        if self.family != socket.AF_INET:
            return
        import ctypes
        from ctypes import wintypes

        api = ctypes.WinDLL("iphlpapi")
        api.IcmpCreateFile.restype = wintypes.HANDLE
        api.IcmpSendEcho.argtypes = (
            wintypes.HANDLE, wintypes.DWORD, ctypes.c_void_p, wintypes.WORD, ctypes.c_void_p,
            ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD,
        )
        api.IcmpCloseHandle.argtypes = (wintypes.HANDLE,)
        destination = struct.unpack("=I", socket.inet_aton(self.address))[0]
        handle = api.IcmpCreateFile()
        lock = threading.Lock()

        def ping() -> None:
            payload = ctypes.create_string_buffer(b"flux-loss-probe.")
            answer = ctypes.create_string_buffer(256)
            ok = api.IcmpSendEcho(handle, destination, payload, 16, None, answer, 256, 1000)
            with lock:
                self.received += bool(ok)

        try:
            with ThreadPoolExecutor(max_workers=16) as pool:
                while not self.done.is_set():
                    pool.submit(ping)
                    self.sent += 1
                    self.done.wait(self.INTERVAL)
        finally:
            api.IcmpCloseHandle(handle)

    def result(self) -> float | None:
        self.done.set()
        self.join(self.GRACE + 1.5)
        if self.sent < self.MIN_SENT or not self.received:
            return None
        return max(self.sent - self.received, 0) * 100 / self.sent


# --- Hintergrundlast ------------------------------------------------------------

def _linux_counters(interface: str) -> tuple[int, int] | None:
    for line in PROC_NET_DEV.read_text().splitlines():
        name, separator, values = line.partition(":")
        if separator and name.strip() == interface:
            fields = values.split()
            return int(fields[0]), int(fields[8])
    return None


def _windows_counters() -> tuple[int, int] | None:
    """Zähler der Schnittstelle auf der Standardroute (32 Bit, laufen über)."""
    import ctypes
    from ctypes import wintypes

    class Row(ctypes.Structure):
        _fields_ = [
            ("name", wintypes.WCHAR * 256), ("index", wintypes.DWORD),
            *((f"head{i}", wintypes.DWORD) for i in range(4)),
            ("address", ctypes.c_ubyte * 8),
            *((f"state{i}", wintypes.DWORD) for i in range(3)),
            ("in_octets", wintypes.DWORD),
            *((f"in{i}", wintypes.DWORD) for i in range(5)),
            ("out_octets", wintypes.DWORD),
            *((f"out{i}", wintypes.DWORD) for i in range(6)),
            ("description", ctypes.c_ubyte * 256),
        ]

    api = ctypes.WinDLL("iphlpapi")
    destination = struct.unpack("=I", socket.inet_aton("1.1.1.1"))[0]
    index = wintypes.DWORD()
    if api.GetBestInterface(destination, ctypes.byref(index)):
        return None
    row = Row()
    row.index = index.value
    if api.GetIfEntry(ctypes.byref(row)):
        return None
    return row.in_octets, row.out_octets


def interface_counters(interface: str) -> tuple[int, int] | None:
    try:
        if sys.platform == "win32":
            return _windows_counters()
        return _linux_counters(interface) if interface else None
    except (OSError, ValueError, IndexError, AttributeError):
        return None


def background_mbps(
    interface: str, cancelled: Callable[[], bool], seconds: float = 1.0
) -> float | None:
    """Durchsatz (Empfang plus Senden), der ohne den Test schon läuft."""
    before = interface_counters(interface)
    start = time.monotonic()
    while time.monotonic() - start < seconds:
        if cancelled():
            return None
        time.sleep(0.05)
    after = interface_counters(interface)
    if before is None or after is None:
        return None
    # Windows zählt in 32 Bit; Linux zählt 64 Bit und fällt nie zurück.
    wrap = 1 << 32 if os.name == "nt" else 0
    delta = sum(b - a if b >= a else b - a + wrap for a, b in zip(before, after))
    return max(delta, 0) * 8 / (time.monotonic() - start) / 1e6
