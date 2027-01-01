"""Tests ohne Internet: `python -m unittest discover tests` (braucht PyQt6)."""

from __future__ import annotations

import csv
import json
import os
import re
import socket
import sqlite3
import sys
import tempfile
import threading
import time
import unittest
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

from PyQt6.QtCore import QUrl
from PyQt6.QtGui import QColor, QGuiApplication
from PyQt6.QtQml import QQmlComponent, QQmlEngine

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from flux_app import custom, desktop, engine, i18n, netmeta, probes, report  # noqa: E402
from flux_app.config import COLOR_THEMES, Config  # noqa: E402
from flux_app.history import HistoryModel  # noqa: E402


class FakeSpeedServer(BaseHTTPRequestHandler):
    """Spielt LibreSpeed unter /libre/ und OpenSpeedTest unter /ost/."""

    protocol_version = "HTTP/1.1"
    blob = bytes(512 * 1024)

    def log_message(self, *args):
        pass

    def _send(self, body: bytes, kind: str, status: int = 200):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except ConnectionError:
            pass

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/libre/backend/garbage.php", "/ost/downloading"):
            self._send(self.blob, "application/octet-stream")
        elif path.startswith("/page/"):
            self._send(b"<html>" + b"x" * 5000, "text/html")
        else:
            self._send(b"nix", "text/plain", 404)

    def do_POST(self):
        left = int(self.headers["Content-Length"])
        try:
            while left:
                part = self.rfile.read(min(left, 65536))
                if not part:
                    return
                left -= len(part)
        except ConnectionError:
            return
        self._send(b"", "text/plain")


class QuietServer(ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):
        pass  # der Test bricht Übertragungen absichtlich ab


def record(**values) -> dict:
    base = {"ts": 1_800_000_000.0, "server": "Cloudflare · FRA", "ping": 13.8, "jitter": 1.2,
            "down": 205.4, "up": 38.4, "loaded": 30.0, "loss": None, "network": "LAN",
            "local": 0, "background": 0.0}
    return base | values


class ReportTest(unittest.TestCase):
    def test_one_liner(self):
        self.assertEqual(
            report.one_liner(record()),
            "Flux · CF·FRA · ↓ 205 Mbps · ↑ 38.4 Mbps · 13.8 ms · Bufferbloat A",
        )

    def test_one_liner_with_loss_without_upload_in_megabytes(self):
        text = report.one_liner(record(up=-1.0, loss=1.5, loaded=None), "MB/s")
        self.assertEqual(text, "Flux · CF·FRA · ↓ 25.7 MB/s · 13.8 ms · 1.5 % Paketverlust")

    def test_statistics_use_last_ten_internet_results(self):
        rows = [record(down=100.0 + i, ping=10.0 + i) for i in range(12)]
        rows.insert(0, record(down=9000.0, local=1))
        stats = report.statistics_of(rows)
        self.assertEqual(stats["count"], 10)
        self.assertAlmostEqual(stats["avg_down"], 104.5)
        self.assertEqual((stats["best_down"], stats["best_ping"]), (109.0, 10.0))

    def test_statistics_without_upload(self):
        stats = report.statistics_of([record(up=-1.0)])
        self.assertEqual((stats["avg_up"], stats["best_up"]), (-1.0, -1.0))

    def test_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows = [record(server="=HYPERLINK(1)", up=-1.0, loss=0.5)]
            path = report.export(rows, "csv", Path(tmp))
            with path.open(encoding="utf-8-sig", newline="") as file:
                header, line = list(csv.reader(file, delimiter=";"))
            values = dict(zip(header, line))
            self.assertEqual(values["Server"], "'=HYPERLINK(1)")
            self.assertEqual(values["Download Mbps"], "205,4")
            self.assertEqual(values["Upload Mbps"], "")
            self.assertEqual(values["Bufferbloat"], "A")
            data = json.loads(report.export(rows, "json", Path(tmp)).read_text(encoding="utf-8"))
            self.assertIsNone(data[0]["up"])
            self.assertEqual(data[0]["loss"], 0.5)


SOURCES = Path(__file__).resolve().parent.parent / "flux_app"
LITERALS = r'\(\s*((?:"(?:[^"\\\n]|\\.)*"\s*\+?\s*)+)[),]'


def source_strings() -> set[str]:
    """Alle Texte, die im Quellcode durch qsTr() oder tr() laufen."""
    found = set()
    for pattern, call in (("qml/*.qml", "qsTr"), ("*.py", r"(?<![\w.])tr")):
        for path in SOURCES.glob(pattern):
            for match in re.finditer(call + LITERALS, path.read_text(encoding="utf-8")):
                found.add("".join(re.findall(r'"((?:[^"\\\n]|\\.)*)"', match[1])))
    return found


class LanguageTest(unittest.TestCase):
    def tearDown(self):
        i18n.set_language("de")

    def test_every_text_has_an_english_version(self):
        texts = source_strings() | {title for _, title in report.EXPORT_COLUMNS}
        self.assertGreater(len(texts), 100)
        self.assertEqual(sorted(texts - set(i18n.EN)), [])

    def test_placeholders_survive_translation(self):
        marks = re.compile(r"%\d|\{\w+\}")
        for german, english in i18n.EN.items():
            self.assertEqual(sorted(marks.findall(german)), sorted(marks.findall(english)), german)

    def test_language_follows_system_unless_set(self):
        self.assertEqual(i18n.resolve("auto", ["de-AT", "en"]), "de")
        self.assertEqual(i18n.resolve("auto", ["en-US", "de"]), "en")
        self.assertEqual(i18n.resolve("auto", []), "en")
        self.assertEqual(i18n.resolve("de", ["en-US"]), "de")

    def test_month_names_do_not_follow_the_system(self):
        when = datetime(2026, 12, 31, 0, 5)
        self.assertEqual(i18n.short_time(when), "31.12. 00:05")
        i18n.set_language("en")
        self.assertEqual(i18n.short_time(when), "Dec 31 00:05")

    def test_english_one_liner_and_csv(self):
        i18n.set_language("en")
        self.assertTrue(report.one_liner(record(loss=1.5)).endswith("1.5 % packet loss"))
        with tempfile.TemporaryDirectory() as tmp:
            path = report.export([record(network="WLAN")], "csv", Path(tmp))
            self.assertTrue(path.name.startswith("flux-history-"))
            with path.open(encoding="utf-8-sig", newline="") as file:
                header, line = list(csv.reader(file))
        values = dict(zip(header, line))
        self.assertEqual((values["Download Mbps"], values["Connection"]), ("205.4", "Wi-Fi"))


class LocationTest(unittest.TestCase):
    def test_names_from_the_public_list(self):
        for raw, code, name in (
            ("Los Angeles, United States (1) (Clouvider)", "US", "US · Los Angeles (Clouvider)"),
            ("Grand Rapids, Michigan (RackGenius)", "US", "US · Grand Rapids (RackGenius)"),
            ("Argalasti, Magnesia, Greece (Cosmote)", "GR", "GR · Argalasti (Cosmote)"),
            ("Irgendwo ohne Land", "", "Irgendwo ohne Land"),
        ):
            self.assertEqual(engine._parse_name(raw), (code, name))

    def _discover(self, country: str):
        cities = [f"City{n}, United States (US{n})" for n in range(12)]
        cities += [f"Stadt{n}, Germany (DE{n})" for n in range(12)]
        listing = [{"name": name, "server": f"https://s{n}.example/", "dlURL": "garbage.php",
                    "ulURL": "empty.php"} for n, name in enumerate(cities)]

        def text(url):
            return f"colo=XXX\nloc={country}\n" if "cdn-cgi" in url else json.dumps(listing)

        def latency(url):
            number = re.match(r"https://s(\d+)\.", url)
            if number:  # die deutschen sind von hier aus die schnelleren
                return 100.0 + int(number[1]) if int(number[1]) < 12 else 10.0 + int(number[1])
            return 5.0 if "cloudflare" in url else None

        with mock.patch.object(engine, "_get_text", text), mock.patch.object(engine, "_quick_latency", latency):
            return [server.name[:2] for server, _ in engine.discover_servers()[0][1:]]

    def test_servers_of_the_own_country_come_first_choice(self):
        american = self._discover("US")
        self.assertEqual((american.count("US"), american.count("DE")), (10, 4))
        german = self._discover("DE")
        self.assertEqual((german.count("DE"), german.count("US")), (10, 4))

    def test_tags_of_new_names(self):
        self.assertEqual(engine.server_tag("US · Ashburn (Hetzner)"), "IAD")
        self.assertEqual(engine.server_tag("US · New York (Clouvider)"), "NYC")
        self.assertEqual(engine.server_tag("Eigener · Alter NAS"), "AlterN")


class ThemeTest(unittest.TestCase):
    """Lädt Theme.qml und rechnet alle Kombinationen durch."""

    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls.app = QGuiApplication.instance() or QGuiApplication([])
        cls.engine = QQmlEngine()
        component = QQmlComponent(cls.engine, QUrl.fromLocalFile(str(SOURCES / "qml" / "Theme.qml")))
        cls.theme = component.create()
        assert cls.theme is not None, component.errorString()

    def colors(self, appearance: str, scheme: str, accent: str = "") -> dict:
        for name, value in (("appearance", appearance), ("scheme", scheme), ("desktopAccent", accent)):
            self.theme.setProperty(name, value)
        names = ("surface", "popover", "text", "muted", "down", "up", "primary", "actionFrom", "actionTo")
        return {name: self.theme.property(name) for name in names}

    def test_everything_stays_readable(self):
        def contrast(one, two):
            def light(c):
                parts = (c.redF(), c.greenF(), c.blueF())
                linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in parts]
                return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

            high, low = sorted((light(one), light(two)), reverse=True)
            return (high + 0.05) / (low + 0.05)

        accents = [("", scheme) for scheme in COLOR_THEMES]
        accents += [(accent, "desktop") for accent in ("#ffff00", "#000000", "#ffffff", "#3daee9", "#8b1a1a")]
        for appearance in ("dark", "light"):
            for accent, scheme in accents:
                c = self.colors(appearance, scheme, accent)
                with self.subTest(appearance=appearance, scheme=scheme, accent=accent):
                    for name in ("text", "muted", "down", "up", "primary"):
                        self.assertGreaterEqual(contrast(c[name], c["surface"]), 4.5, name)
                    for name in ("actionFrom", "actionTo"):  # weiße Schrift auf dem Startknopf
                        self.assertGreaterEqual(contrast(QColor("white"), c[name]), 4.5, name)

    def test_aurora_dark_is_the_original_look(self):
        c = self.colors("dark", "aurora")
        self.assertEqual([c[n].name() for n in ("surface", "down", "up", "primary", "actionFrom", "actionTo")],
                         ["#161c2e", "#22b8d6", "#9a8cff", "#4c9bf5", "#0f7c93", "#2a56d8"])

    def test_dialog_offers_exactly_the_known_themes(self):
        text = (SOURCES / "qml" / "SettingsDialog.qml").read_text(encoding="utf-8")
        codes = re.findall(r'code: "(\w+)", label: qsTr', text)
        self.assertEqual(codes, ["system", "light", "dark", *COLOR_THEMES])

    def test_unknown_settings_fall_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "config.json").write_text('{"appearance": "neon", "color_theme": 5}', encoding="utf-8")
            with mock.patch("flux_app.config.data_dir", lambda: Path(tmp)):
                config = Config()
            self.assertEqual((config.appearance, config.color_theme), ("dark", "aurora"))

    def test_kde_accent(self):
        scheme = "[Colors:View]\nBackgroundNormal=1,2,3\n[Colors:Selection]\nBackgroundNormal=98,78,157\n"
        self.assertEqual(desktop.parse_kde_accent(scheme), "#624e9d")
        self.assertEqual(desktop.parse_kde_accent(scheme + "[General]\nAccentColor=233,61,88,255\n"), "#e93d58")
        self.assertEqual(desktop.parse_kde_accent(scheme + "[General]\nAccentColor=rot\n"), "#624e9d")
        self.assertEqual(desktop.parse_kde_accent("[General]\nAccentColor=300,0,0"), "")


class HistoryTest(unittest.TestCase):
    def test_database_from_version_1_0_is_extended(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict("os.environ", XDG_DATA_HOME=tmp):
            folder = Path(tmp) / "flux-app"
            folder.mkdir()
            with sqlite3.connect(folder / "history.db") as db:
                db.execute("CREATE TABLE results (id INTEGER PRIMARY KEY, ts REAL, server TEXT, "
                           "ping REAL, jitter REAL, down REAL, up REAL, loaded REAL)")
                db.execute("INSERT INTO results VALUES (1, 1.0, 'Alt', 10, 1, 100, 20, 30)")
            db.close()
            model = HistoryModel()
            self.assertIsNone(model.latest()["loss"])
            model.add(server="Neu", ping=9.0, jitter=1.0, down=200.0, up=40.0, loss=1.0, local=0)
            self.assertEqual([r["server"] for r in model.all_records()], ["Neu", "Alt"])
            self.assertEqual(model.summary["best_down"], 200.0)


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = QuietServer(("127.0.0.1", 0), FakeSpeedServer)
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()
        cls.base = f"127.0.0.1:{cls.httpd.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def test_normalize_url(self):
        self.assertEqual(custom.normalize_url(" nas:3000 "), "http://nas:3000/")
        self.assertEqual(custom.normalize_url("https://a.de/speed/index.html"), "https://a.de/speed/")
        for bad in ("ftp://x", "http://", "nas:abc", "a b"):
            with self.assertRaises(ValueError):
                custom.normalize_url(bad)

    def test_detect(self):
        self.assertEqual(custom.detect(f"{self.base}/libre")["type"], "librespeed")
        self.assertEqual(custom.detect(f"{self.base}/ost")["type"], "openspeedtest")
        self.assertIsNone(custom.detect(f"{self.base}/page"))  # nur eine Webseite
        self.assertIsNone(custom.detect(f"{self.base}/nichts"))

    def test_broken_config_entry_is_ignored(self):
        self.assertIsNone(custom.build({"name": "x"}))
        self.assertIsNone(custom.build({"url": "ftp://x"}))

    def test_measure_against_own_servers(self):
        for folder in ("libre", "ost"):
            server = custom.build({"name": folder, "url": f"{self.base}/{folder}"})
            self.assertTrue(server.local)
            with mock.patch.object(engine, "DURATION", 1.2), mock.patch.object(engine, "WARMUP", 0.3):
                latency = engine.measure_latency(server, lambda: False, lambda _: None)
                for upload in (False, True):
                    result = engine.measure_throughput(
                        server, upload, lambda: False, lambda *_: None, latency.target
                    )
                    self.assertGreater(result.mbps, 10, (folder, upload))

    def test_sorting_and_preselection(self):
        own = custom.build({"name": "NAS", "url": "http://nas/", "type": "librespeed"})
        times = {own.name: 0.3, "Cloudflare": 12.0, "DE · Hamburg (wilhelm.tel)": 8.0}

        def text(url):
            if "cdn-cgi" in url:
                return "colo=FRA\n"
            return "[]"

        def latency(url):
            return {"http://nas/": 0.3, "https://speed.cloudflare.com/": 12.0,
                    "https://speedtest.wtnet.de/": 8.0, "https://nbg1-speed.hetzner.com/100MB.bin": 5.0}.get(url)

        with mock.patch.object(engine, "_get_text", text), mock.patch.object(engine, "_quick_latency", latency):
            servers, warning = engine.discover_servers(own=(own,))
        self.assertEqual(warning, "")
        self.assertEqual([ms for _, ms in servers], [times[own.name], 5.0, 8.0, 12.0])
        # Nicht der eigene und nicht der reine Download-Server.
        self.assertEqual(servers[engine.fastest_index(servers)][0].name, "DE · Hamburg (wilhelm.tel)")
        self.assertEqual(engine.server_tag(own.name), "NAS")


class ProbeTest(unittest.TestCase):
    @unittest.skipUnless(sys.platform == "linux", "Zähler aus /proc")
    def test_counters_of_loopback(self):
        self.assertIsNotNone(probes.interface_counters("lo"))
        self.assertIsNone(probes.interface_counters("gibtsnicht"))
        self.assertIsNone(probes.background_mbps("gibtsnicht", lambda: False, 0.1))

    def test_background_rate(self):
        readings = iter([(0, 0), (5_000_000, 1_250_000)])
        with mock.patch.object(probes, "interface_counters", lambda _: next(readings)):
            self.assertAlmostEqual(probes.background_mbps("x", lambda: False, 0.5), 100, delta=20)

    def _probe(self, address: str) -> float | None:
        probe = probes.LossProbe((socket.AF_INET, (address, 80)))
        probe.start()
        time.sleep(2.5)
        return probe.result()

    def test_no_loss_on_loopback(self):
        loss = self._probe("127.0.0.1")
        if loss is None:
            self.skipTest("ICMP ist hier ohne Root nicht erlaubt")
        self.assertEqual(loss, 0.0)

    def test_silent_target_counts_as_unknown(self):
        self.assertIsNone(self._probe("192.0.2.1"))  # Dokumentationsnetz, antwortet nie


class NetMetaTest(unittest.TestCase):
    def test_mask(self):
        self.assertEqual(netmeta.mask("203.0.113.201"), "203.0.•••.•••")
        self.assertEqual(netmeta.mask("2a02:8108:1:2::5"), "2a02:8108:••••")
        self.assertEqual(netmeta.mask(""), "")

    def test_lookup_without_isp_asks_only_cloudflare(self):
        asked = []

        def text(url):
            asked.append(url)
            return "ip=203.0.113.201\n"

        with mock.patch.object(netmeta, "_get_text", text), mock.patch.object(netmeta, "_reaches", lambda f: f == socket.AF_INET):
            info = netmeta.lookup(ask_isp=False)
        self.assertEqual(info, {"ip": "203.0.113.201", "isp": "", "protocols": "IPv4"})
        self.assertEqual(asked, ["https://speed.cloudflare.com/cdn-cgi/trace"])


if __name__ == "__main__":
    unittest.main()
