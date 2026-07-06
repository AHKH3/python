"""
Study Tracker — Local Server
=============================
يشغّل سيرفر محلي على المنفذ 5050 ويحفظ التقدم في progress.json

الاستخدام:
    python server.py

ثم افتح المتصفح على:
    http://localhost:5050
"""

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

PORT      = 5050
BASE_DIR  = Path(__file__).parent
DATA_FILE = BASE_DIR / "progress.json"
HTML_FILE = BASE_DIR / "index.html"

# ── Default data if progress.json doesn't exist ──────────────
DEFAULT_PROGRESS = {
    "student": "Abdo",
    "started": "2026-04-10",
    "lessons": {},
    "assignments": {}
}


def load_progress() -> dict:
    if DATA_FILE.exists():
        with open(DATA_FILE, encoding="utf-8") as f:
            raw = json.load(f)
        # migrate from old CLI format if needed
        if "lessons" in raw and isinstance(raw["lessons"], list):
            raw["lessons"]     = {}
            raw["assignments"] = {}
        return raw
    return dict(DEFAULT_PROGRESS)


def save_progress(data: dict) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# ── Request Handler ──────────────────────────────────────────
class Handler(BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        # quiet server — only print errors
        if int(args[1]) >= 400:
            super().log_message(format, *args)

    def send_json(self, code: int, payload) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", len(body))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, path: Path, content_type: str) -> None:
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", len(data))
        self.end_headers()
        self.wfile.write(data)

    # ── GET ──────────────────────────────────────────────────
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self.send_file(HTML_FILE, "text/html; charset=utf-8")
        elif self.path == "/progress":
            self.send_json(200, load_progress())
        else:
            self.send_response(404)
            self.end_headers()

    # ── POST ─────────────────────────────────────────────────
    def do_POST(self):
        if self.path == "/progress":
            length = int(self.headers.get("Content-Length", 0))
            body   = self.rfile.read(length)
            try:
                data = json.loads(body)
                save_progress(data)
                self.send_json(200, {"ok": True})
                print(f"  💾  Progress saved → {DATA_FILE.name}")
            except Exception as e:
                self.send_json(400, {"error": str(e)})
        else:
            self.send_response(404)
            self.end_headers()

    # ── OPTIONS (CORS preflight) ─────────────────────────────
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()


# ── Main ─────────────────────────────────────────────────────
if __name__ == "__main__":
    server = HTTPServer(("localhost", PORT), Handler)
    print(f"\n{'─'*46}")
    print(f"  📚  Study Tracker — Local Server")
    print(f"  🌐  http://localhost:{PORT}")
    print(f"  💾  Data file: {DATA_FILE}")
    print(f"  ⛔  Stop: Ctrl+C")
    print(f"{'─'*46}\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Server stopped.")
