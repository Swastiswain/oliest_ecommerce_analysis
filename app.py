"""Serve the dashboard and the public SQL exports with python app.py."""
import csv
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = {
    "/": ("index.html", "text/html"),
    "/app.js": ("app.js", "text/javascript"),
    "/style.css": ("style.css", "text/css"),
}


def dashboard_data():
    data = {}
    for path in sorted((ROOT / "results").glob("*.csv")):
        with path.open(encoding="utf-8-sig", newline="") as source:
            data[path.stem] = list(csv.DictReader(source))
    return data


class Dashboard(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.partition("?")[0]
        if path == "/data.json":
            content = json.dumps(dashboard_data()).encode()
            mime = "application/json"
        elif path in ASSETS:
            name, mime = ASSETS[path]
            content = (ROOT / "web" / name).read_bytes()
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8501), Dashboard) as server:
        print("Open http://127.0.0.1:8501", flush=True)
        server.serve_forever()
