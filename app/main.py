"""LiveOps demo API (Python standard library only).

Mid-term DevOps learning project: a tiny live-match score API used to
practise Docker, CI/CD, reverse proxy, metrics and deployment workflow.
This is a portfolio/learning project, not a production system.
"""
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

START = time.time()
LOCK = threading.Lock()
MATCHES = [
    {"id": 1, "home": "Mumbai", "away": "Delhi", "home_score": 120, "away_score": 118, "status": "live"},
]
REQUESTS = {"total": 0, "errors": 0}
VERSION = os.environ.get("APP_VERSION", "1.0.0")
ENVIRONMENT = os.environ.get("APP_ENV", "local")


def health_payload():
    return {
        "status": "ok",
        "service": "liveops-platform",
        "version": VERSION,
        "environment": ENVIRONMENT,
        "uptime_seconds": round(time.time() - START, 1),
    }


def metrics_text():
    with LOCK:
        total, errors, matches = REQUESTS["total"], REQUESTS["errors"], len(MATCHES)
    return (
        "# HELP http_requests_total Total HTTP requests\n"
        "# TYPE http_requests_total counter\n"
        f"http_requests_total {total}\n"
        "# HELP http_errors_total Total HTTP 4xx/5xx responses\n"
        "# TYPE http_errors_total counter\n"
        f"http_errors_total {errors}\n"
        "# HELP live_matches Current matches stored in memory\n"
        "# TYPE live_matches gauge\n"
        f"live_matches {matches}\n"
        "# HELP app_uptime_seconds Seconds since process start\n"
        "# TYPE app_uptime_seconds gauge\n"
        f"app_uptime_seconds {round(time.time() - START, 1)}\n"
    )


def validate_match(data):
    errors = []
    for field in ("home", "away"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            errors.append(f"{field} is required")
    for field in ("home_score", "away_score"):
        value = data.get(field, 0)
        if not isinstance(value, int) or isinstance(value, bool) or value < 0:
            errors.append(f"{field} must be a non-negative integer")
    if data.get("status", "live") not in ("scheduled", "live", "finished"):
        errors.append("status must be scheduled, live or finished")
    return errors


def create_match(data):
    errors = validate_match(data)
    if errors:
        return None, errors
    with LOCK:
        match = {
            "id": max((m["id"] for m in MATCHES), default=0) + 1,
            "home": data["home"].strip(),
            "away": data["away"].strip(),
            "home_score": data.get("home_score", 0),
            "away_score": data.get("away_score", 0),
            "status": data.get("status", "live"),
        }
        MATCHES.append(match)
    return match, []


class Handler(BaseHTTPRequestHandler):
    server_version = "LiveOps/1.0"

    def _send(self, code, body, content_type="application/json"):
        raw = body if isinstance(body, bytes) else (
            json.dumps(body).encode() if content_type == "application/json" else body.encode()
        )
        with LOCK:
            REQUESTS["total"] += 1
            if code >= 400:
                REQUESTS["errors"] += 1
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            self._send(200, {"message": "LiveOps Platform", "version": VERSION,
                             "endpoints": ["/health", "/ready", "/metrics", "/api/matches"]})
        elif path in ("/health", "/ready"):
            self._send(200, health_payload())
        elif path == "/metrics":
            self._send(200, metrics_text(), "text/plain; version=0.0.4")
        elif path == "/api/matches":
            with LOCK:
                matches = list(MATCHES)
            self._send(200, {"matches": matches})
        else:
            self._send(404, {"error": "not found", "path": path})

    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/api/matches":
            self._send(404, {"error": "not found", "path": path})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length) or b"{}")
        except (ValueError, json.JSONDecodeError):
            self._send(400, {"error": "invalid JSON"})
            return
        match, errors = create_match(data)
        if errors:
            self._send(422, {"error": "validation failed", "details": errors})
        else:
            self._send(201, {"match": match})

    def log_message(self, fmt, *args):  # structured-ish access log
        print(json.dumps({"time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                          "client": self.client_address[0], "message": fmt % args}), flush=True)


def run(port=None):
    port = port or int(os.environ.get("PORT", "8000"))
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()


if __name__ == "__main__":
    run()
