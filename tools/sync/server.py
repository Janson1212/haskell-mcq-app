"""Revision Quiz receiver: keeps a copy of the phone's quiz progress on this PC.

The phone stays the main copy. After a round the app posts its saved progress here.

Run it:              python tools/sync/server.py
Without a window:    pythonw tools/sync/server.py --log      (writes receiver.log in the data folder)
Connect a phone:     python tools/sync/server.py --pair      (then open the address on the phone within 10 minutes)
Read the progress:   python tools/sync/report.py, or the file quiz-progress.md at the repo root (rewritten at every sync)

Everything it keeps, the token included, is in ~/.revision-quiz-sync, outside this repo. quiz-progress.md is
git-ignored and holds no token or address.
Standard library only. It listens on 127.0.0.1; `tailscale serve --set-path /quiz` puts it on
the tailnet with HTTPS, so only your own devices can reach it, and every write needs the token.
"""
import argparse
import hmac
import html
import json
import os
import re
import secrets
import sys
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT = 8790
PREFIX = "/quiz"            # the tailscale path; it is stripped before a request gets here, but accept both
MAX_BODY = 2 * 1024 * 1024
PAIR_SECONDS = 600
ORIGINS = {"https://janson1212.github.io"}   # the live app; more can be added with --origin (tests)
DEVICE_RE = re.compile(r"^[a-z0-9]{8,32}$")


def data_dir():
    d = Path(os.environ.get("QUIZ_SYNC_DIR") or Path.home() / ".revision-quiz-sync")
    d.mkdir(parents=True, exist_ok=True)
    return d


def progress_file():
    """Where quiz-progress.md goes: the repo root (git-ignored), or inside a test's own QUIZ_SYNC_DIR."""
    if os.environ.get("QUIZ_PROGRESS_FILE"):
        return Path(os.environ["QUIZ_PROGRESS_FILE"])
    if os.environ.get("QUIZ_SYNC_DIR"):
        return data_dir() / "quiz-progress.md"
    return Path(__file__).resolve().parents[2] / "quiz-progress.md"


def get_token(d):
    f = d / "token.txt"
    if not f.exists():
        f.write_text(secrets.token_urlsafe(18), encoding="ascii")
    return f.read_text(encoding="ascii").strip()


def answered(progress):
    return sum(r["seen"] for r in progress["q"].values())


def clean(body):
    """Return (device, progress), or raise ValueError when it is not the app's saved progress."""
    if not isinstance(body, dict) or not isinstance(body.get("progress"), dict):
        raise ValueError("no progress")
    device, p = body.get("device"), body["progress"]
    if not isinstance(device, str) or not DEVICE_RE.match(device):
        raise ValueError("bad device id")
    if not isinstance(p.get("q"), dict) or not all(
            isinstance(r, dict) and type(r.get("seen")) is int and r["seen"] >= 0 for r in p["q"].values()):
        raise ValueError("bad question records")
    for key in ("days", "exams", "settings"):
        if not isinstance(p.get(key), dict):
            raise ValueError("bad " + key)
    return device, p


def write_atomic(path, text):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)   # a crash half way never leaves a broken file


class Store:
    """<data>/<device>/latest.json, one copy per day, and the last copy before any reset.
    With a progress file, it also rewrites that readable report after every save."""

    def __init__(self, d, progress_file=None):
        self.dir, self.lock, self.progress_file = d, threading.Lock(), progress_file

    def save(self, device, progress, version):
        now = datetime.now()
        doc = {"receivedAt": now.isoformat(timespec="seconds"), "version": version, "progress": progress}
        text = json.dumps(doc, ensure_ascii=False)
        with self.lock:
            d = self.dir / device
            d.mkdir(exist_ok=True)
            latest = d / "latest.json"
            if latest.exists():
                old = latest.read_text(encoding="utf-8")
                if answered(progress) < answered(json.loads(old)["progress"]):   # reset on the phone: keep the old one
                    write_atomic(d / f"before-reset-{now:%Y-%m-%d-%H%M%S-%f}.json", old)
            write_atomic(latest, text)
            write_atomic(d / f"day-{now:%Y-%m-%d}.json", text)
            if self.progress_file:
                try:   # the sync is already saved: a failure here must never fail it
                    from report import progress_page
                    write_atomic(self.progress_file, progress_page(self.dir))
                except Exception as e:
                    print(f"Could not write {self.progress_file}: {e!r}", flush=True)
        return doc["receivedAt"]


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Connect Revision Quiz</title><style>body{{font:17px/1.5 system-ui,sans-serif;max-width:32rem;margin:0 auto;padding:24px 16px;color:#1c1f26;background:#f6f2e8}}
textarea{{width:100%;box-sizing:border-box;font:15px/1.4 monospace;padding:12px;border-radius:10px}}
button{{width:100%;min-height:56px;font:600 17px system-ui;border:0;border-radius:12px;background:#2f3e66;color:#fff;margin-top:12px}}</style>
{body}</html>"""
PAIR = """<h1>Your phone can reach this PC</h1><p>Copy this code. In Revision Quiz open <b>Settings</b>, paste it under
<b>Sync to my PC</b>, then tap <b>Connect</b>. Keep it private.</p><textarea id="c" rows="4" readonly>{code}</textarea>
<button onclick="var c=document.getElementById('c');c.select();navigator.clipboard.writeText(c.value).then(()=>this.textContent='Copied')">Copy code</button>"""
CLOSED = """<h1>Your phone can reach this PC</h1><p>The code is hidden. To show it for 10 minutes, run this on the PC,
then reload this page:</p><p><code>python tools/sync/server.py --pair</code></p>"""


# The app opens this page with its progress after the #. It saves it from here, so no cross-site permission is needed.
SEND = """<h1 id="h">Saving your progress...</h1><p id="m"></p><p><a id="a" hidden>Back to Revision Quiz</a></p><script>
(async function(){
  var q=new URLSearchParams(location.hash.slice(1)), h=document.getElementById("h"), m=document.getElementById("m"), a=document.getElementById("a");
  history.replaceState(null,"",location.pathname);                      // the code must not stay in the address
  try{
    var back=new URL(q.get("r")); if(!ORIGINS.includes(back.origin)) throw new Error("This did not come from Revision Quiz.");
    a.href=back.origin+back.pathname; a.hidden=false;
    var u=Uint8Array.from(atob(q.get("b")),function(c){return c.charCodeAt(0);});
    var body=await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream("gzip"))).text();
    var r=await fetch("progress",{method:"POST",headers:{"Content-Type":"application/json","Authorization":"Bearer "+q.get("t")},body:body});
    if(r.status===401) throw new Error("The PC refused this code. In the app, tap Disconnect and connect again.");
    if(!r.ok) throw new Error("The PC could not save it. Your progress is still safe in the app.");
    h.textContent="Saved on your PC"; m.textContent="Taking you back..."; a.href+="#synced="+parseInt(q.get("n"),10);
    setTimeout(function(){ location.replace(a.href); },1200);
  }catch(e){ h.textContent="Not saved"; m.textContent=e.message; }
})();
</script>"""


def make_handler(store, token, origins):
    class Handler(BaseHTTPRequestHandler):
        server_version, sys_version = "RevisionQuizSync", ""

        def setup(self):
            super().setup()
            self.connection.settimeout(20)

        def path_only(self):
            p = self.path.split("?")[0]
            return (p[len(PREFIX):] if p == PREFIX or p.startswith(PREFIX + "/") else p) or "/"

        def reply(self, code, body, kind="application/json"):
            data = body.encode() if isinstance(body, str) else json.dumps(body).encode()
            self.send_response(code)
            origin = self.headers.get("Origin")
            if origin in origins:
                self.send_header("Access-Control-Allow-Origin", origin)
                self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
                self.send_header("Access-Control-Allow-Methods", "POST")
                self.send_header("Access-Control-Allow-Private-Network", "true")
            self.send_header("Vary", "Origin")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_OPTIONS(self):
            self.reply(200, {})

        def do_GET(self):
            if self.path_only() == "/send":
                return self.reply(200, PAGE.format(body=SEND.replace("ORIGINS", json.dumps(sorted(origins)))), "text/html")
            if self.path_only() != "/":
                return self.reply(404, {"error": "not found"})
            f = store.dir / "pair-until.txt"
            is_open = f.exists() and time.time() < float(f.read_text() or 0)
            host = self.headers.get("X-Forwarded-Host") or self.headers.get("Host") or ""
            if is_open and re.match(r"^[a-z0-9.-]+\.ts\.net$", host):
                body = PAIR.format(code=html.escape(f"https://{host}{PREFIX}#{token}"))
            else:
                body = CLOSED
            self.reply(200, PAGE.format(body=body), "text/html")

        def do_POST(self):
            try:
                size = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                size = -1
            if not 0 < size <= MAX_BODY:
                self.close_connection = True
                return self.reply(413, {"error": "too large or empty"})
            raw = self.rfile.read(size)
            if not hmac.compare_digest((self.headers.get("Authorization") or "").encode(), f"Bearer {token}".encode()):
                return self.reply(401, {"error": "wrong code"})
            if self.path_only() != "/progress":
                return self.reply(404, {"error": "not found"})
            try:
                body = json.loads(raw)
                device, progress = clean(body)
            except (ValueError, KeyError, TypeError, RecursionError) as e:
                return self.reply(400, {"error": str(e)[:100]})
            self.reply(200, {"ok": True, "receivedAt": store.save(device, progress, str(body.get("version"))[:20])})

        def log_message(self, fmt, *args):
            print(f"{datetime.now():%Y-%m-%d %H:%M:%S} from {self.headers.get('X-Forwarded-For', 'this PC') if hasattr(self, 'headers') else '?'}: {fmt % args}", flush=True)

    return Handler


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=PORT)
    ap.add_argument("--origin", action="append", default=[], help="also accept the app from this address (tests)")
    ap.add_argument("--pair", action="store_true", help="show the connection code on the pairing page for 10 minutes")
    ap.add_argument("--log", action="store_true", help="write to receiver.log instead of the screen")
    a = ap.parse_args()
    d = data_dir()
    if a.pair:
        (d / "pair-until.txt").write_text(str(time.time() + PAIR_SECONDS))
        return print("The pairing page shows the code for the next 10 minutes.")
    if a.log:
        sys.stdout = sys.stderr = open(d / "receiver.log", "a", encoding="utf-8", buffering=1)
    ThreadingHTTPServer.allow_reuse_address = False   # on Windows, reuse would let two receivers share the port
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), make_handler(Store(d, progress_file()), get_token(d), ORIGINS | set(a.origin)))
    print(f"Receiver on http://127.0.0.1:{a.port}, saving in {d}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
