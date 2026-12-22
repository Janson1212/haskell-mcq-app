"""Tests for the receiver, on a spare port with a temporary data folder: python tools/sync/test_server.py"""
import json
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import server

APP = "https://janson1212.github.io"


def progress(seen=1):
    return {"q": {"Q04": {"seen": seen, "right": 1, "wrong": 0, "run": 1, "pending": False}},
            "days": {"last": "2026-12-22", "streak": 1}, "exams": {}, "settings": {}}


class ReceiverTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.token = server.get_token(self.dir)
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), server.make_handler(server.Store(self.dir), self.token, server.ORIGINS))
        server.BaseHTTPRequestHandler.log_message = lambda *a: None
        self.srv.RequestHandlerClass.log_message = lambda *a: None
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()
        self.tmp.cleanup()

    def call(self, path="/progress", body=None, token=None, method="POST", raw=None, **headers):
        data = raw if raw is not None else json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(f"http://127.0.0.1:{self.srv.server_port}{path}", data=data, method=method)
        req.add_header("Authorization", "Bearer " + (self.token if token is None else token))
        for k, v in headers.items():
            req.add_header(k.replace("_", "-"), v)
        try:
            with urllib.request.urlopen(req, timeout=5) as r:
                return r.status, r.read().decode(), r.headers
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode(), e.headers

    def send(self, p, device="phone0001", **kw):
        return self.call(body={"device": device, "version": "x", "progress": p}, **kw)

    def test_saves_latest_and_daily_copy(self):
        self.assertEqual(self.send(progress())[0], 200)
        d = self.dir / "phone0001"
        self.assertEqual(json.loads((d / "latest.json").read_text())["progress"], progress())
        self.assertEqual(len(list(d.glob("day-*.json"))), 1)

    def test_prefix_also_works(self):
        self.assertEqual(self.send(progress(), path="/quiz/progress")[0], 200)

    def test_wrong_token_writes_nothing(self):
        for t in ("", "nope", "\u00e9"):
            self.assertEqual(self.send(progress(), token=t)[0], 401)
        self.assertFalse((self.dir / "phone0001").exists())

    def test_bad_bodies_are_refused(self):
        good = {"device": "phone0001", "progress": progress()}
        bad = [[], {}, dict(good, device="../../evil"), dict(good, device=None), dict(good, progress={"q": {}}),
               dict(good, progress=dict(progress(), q={"a": {"seen": "3"}})), dict(good, progress=dict(progress(), days=[]))]
        for b in bad:
            self.assertEqual(self.call(body=b)[0], 400, b)
        self.assertEqual(self.call(raw=b"{not json")[0], 400)
        self.assertEqual([x.name for x in self.dir.iterdir()], ["token.txt"])

    def test_too_large(self):
        self.assertEqual(self.call(raw=b"", Content_Length=str(server.MAX_BODY + 1))[0], 413)

    def test_reset_keeps_the_old_copy(self):
        self.send(progress(9))
        self.send(progress(10))
        d = self.dir / "phone0001"
        self.assertEqual(list(d.glob("before-reset-*")), [])
        self.send(progress(1))
        kept = list(d.glob("before-reset-*"))
        self.assertEqual(len(kept), 1)
        self.assertEqual(json.loads(kept[0].read_text())["progress"], progress(10))

    def test_devices_do_not_overwrite_each_other(self):
        self.send(progress(5))
        self.send(progress(1), device="laptop001")
        self.assertEqual(json.loads((self.dir / "phone0001/latest.json").read_text())["progress"], progress(5))

    def test_only_the_app_gets_cors(self):
        ok = self.call(method="OPTIONS", Origin=APP)[2]
        self.assertEqual(ok["Access-Control-Allow-Origin"], APP)
        self.assertEqual(ok["Access-Control-Allow-Private-Network"], "true")
        self.assertIsNone(self.call(method="OPTIONS", Origin="https://evil.example")[2]["Access-Control-Allow-Origin"])

    def test_send_page_never_holds_the_token(self):
        code, page, _ = self.call("/quiz/send", method="GET")
        self.assertEqual(code, 200)
        self.assertNotIn(self.token, page)
        self.assertIn(f'["{APP}"].includes(back.origin)', page)

    def test_code_shows_only_while_pairing_and_only_on_tailscale(self):
        page = lambda host: self.call("/", method="GET", Host=host)[1]
        self.assertNotIn(self.token, page("pc.tail1.ts.net"))
        (self.dir / "pair-until.txt").write_text(str(time.time() + 60))
        self.assertIn(f"https://pc.tail1.ts.net/quiz#{self.token}", page("pc.tail1.ts.net"))
        self.assertNotIn(self.token, page("evil.example"))
        (self.dir / "pair-until.txt").write_text(str(time.time() - 1))
        self.assertNotIn(self.token, page("pc.tail1.ts.net"))


if __name__ == "__main__":
    unittest.main()
