#!/usr/bin/env bash
set -euo pipefail
# Local/server deploy helper. Run on the target machine inside the repo.
git pull --ff-only
docker compose up -d --build
python3 scripts/smoke_test.py "http://127.0.0.1:${HTTP_PORT:-8080}"
docker compose ps
