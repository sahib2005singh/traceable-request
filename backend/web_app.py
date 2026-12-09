"""Small standard-library web server for the Traceable Request UI."""

from collections import defaultdict, deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import threading
import time

from request_tracer import trace_url


ROOT = Path(__file__).resolve().parent.parent
FRONTEND = ROOT / "frontend"
RATE_LIMIT = 20
RATE_WINDOW_SECONDS = 60
request_times = defaultdict(deque)
rate_lock = threading.Lock()


class BoundedThreadingHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    request_slots = threading.BoundedSemaphore(8)

    def process_request(self, request, client_address):
        self.request_slots.acquire()
        try:
            super().process_request(request, client_address)
        except Exception:
            self.request_slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.request_slots.release()


class Handler(BaseHTTPRequestHandler):
    server_version = "TraceableRequest/1.0"

    def do_GET(self):
        if self.path == "/healthz":
            self._json(200, {"status": "ok"})
            return
        pages = {
            "/": "index.html",
            "/index.html": "index.html",
            "/app": "app.html",
            "/app/": "app.html",
        }
        page_name = pages.get(self.path)
        if page_name is None:
            self.send_error(404, "Not found")
            return
        page = (FRONTEND / page_name).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(page)

    def do_POST(self):
        if self.path != "/api/trace":
            self._json(404, {"error": "Not found."})
            return
        if not self._allow_request():
            self._json(429, {"error": "Too many traces. Please wait a minute and try again."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > 4096:
                self._json(400, {"error": "Send a URL in a JSON body under 4 KB."})
                return
            payload = json.loads(self.rfile.read(length))
            url = payload.get("url", "") if isinstance(payload, dict) else ""
            if not isinstance(url, str) or not url.strip():
                self._json(400, {"error": "Enter a URL to trace."})
                return
            result = trace_url(url)
            self._json(200, result)
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._json(400, {"error": "Request body must be valid JSON."})
        except (ValueError, OSError, TimeoutError) as error:
            self._json(422, {"error": str(error) or "The request could not be completed."})
        except Exception:
            self._json(500, {"error": "The trace failed unexpectedly. Check the server log."})

    def _allow_request(self):
        now = time.monotonic()
        client = self.client_address[0]
        with rate_lock:
            recent = request_times[client]
            while recent and now - recent[0] > RATE_WINDOW_SECONDS:
                recent.popleft()
            if len(recent) >= RATE_LIMIT:
                return False
            recent.append(now)
            return True

    def _json(self, status, value):
        data = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format_string, *args):
        print(f"{self.client_address[0]} - {format_string % args}")


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    with BoundedThreadingHTTPServer((host, port), Handler) as server:
        print(f"Traceable Request UI listening on http://{host}:{port}")
        server.serve_forever()
