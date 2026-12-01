"""
target.py - small server for performance practice (SIS 4 variant of the course target).

Run it:   python3 target.py
It listens on http://127.0.0.1:8000 (loopback only). Never point a load test at
a machine you do not own.

What I changed against the course version (all values can be set by environment
variables, so a change needs no editing of code):
  * WORKERS            course: 5, here: 8
  * three operations with different cost instead of one:
        GET /items       FAST_SECONDS  (default 0.04 s)
        GET /items/<id>  FAST_SECONDS
        GET /report      SLOW_SECONDS  (default 0.30 s, deliberately slow)
  * GET /health answers at once and does not use a worker (used to see that the
    server is up)
  * the listen backlog is raised from 5 to 128, so that a burst of new
    connections at the start of a test is not an artefact of the test
"""
import json
import os
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WORKERS = int(os.getenv("WORKERS", "8"))
FAST_SECONDS = float(os.getenv("FAST_SECONDS", "0.04"))
SLOW_SECONDS = float(os.getenv("SLOW_SECONDS", "0.30"))
PORT = int(os.getenv("PORT", "8000"))

gate = threading.Semaphore(WORKERS)   # only WORKERS requests are worked on at once

ROUTES = [
    (re.compile(r"^/items$"), FAST_SECONDS),
    (re.compile(r"^/items/\d+$"), FAST_SECONDS),
    (re.compile(r"^/report$"), SLOW_SECONDS),
]


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _send(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/health":
            self._send(200, {"ok": True})
            return
        for pattern, seconds in ROUTES:
            if pattern.match(path):
                with gate:
                    time.sleep(seconds)
                    self._send(200, {"ok": True, "path": path})
                return
        self._send(404, {"ok": False, "path": path})

    def log_message(self, *args):
        pass                      # quiet, watch Locust instead


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128

    def handle_error(self, request, client_address):
        pass                      # a client that closes the connection is not news


if __name__ == "__main__":
    print(f"listening on http://127.0.0.1:{PORT}")
    print(f"workers={WORKERS} fast={FAST_SECONDS}s slow={SLOW_SECONDS}s")
    Server(("127.0.0.1", PORT), Handler).serve_forever()
