"""Run python3 -m studio from the repository root."""

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import catalog

HERE = Path(__file__).parent


def pages():
    files = {
        "/": ("text/html", "index.html"),
        "/style.css": ("text/css", "style.css"),
        "/app.js": ("text/javascript", "app.js"),
    }
    return {
        route: (kind, (HERE / name).read_bytes())
        for route, (kind, name) in files.items()
    } | {"/catalog.json": ("application/json", json.dumps(catalog()).encode())}


class Reader(BaseHTTPRequestHandler):
    def do_GET(self):
        entry = self.server.pages.get(self.path)
        if not entry:
            self.send_error(404)
            return
        kind, content = entry
        self.send_response(200)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'",
        )
        self.end_headers()
        self.wfile.write(content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    with ThreadingHTTPServer(("127.0.0.1", parser.parse_args().port), Reader) as server:
        server.pages = pages()
        print(
            f"Open http://127.0.0.1:{server.server_port}/ · Ctrl+C to stop", flush=True
        )
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
