"""Smoke test: python scripts/smoke_test.py [base_url]"""
import json
import sys
import urllib.request

base = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080").rstrip("/")
for path in ("/health", "/api/matches"):
    with urllib.request.urlopen(base + path, timeout=5) as response:
        print(path, response.status, json.loads(response.read()))
with urllib.request.urlopen(base + "/metrics", timeout=5) as response:
    assert b"http_requests_total" in response.read()
print("smoke test: OK")
