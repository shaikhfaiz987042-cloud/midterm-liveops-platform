#!/usr/bin/env bash
set -euo pipefail
# Usage: scripts/rollback.sh <git-commit>
if [ $# -ne 1 ]; then echo "Usage: $0 <git-commit>"; exit 1; fi
git checkout "$1"
docker compose up -d --build
python3 scripts/smoke_test.py "http://127.0.0.1:${HTTP_PORT:-8080}"
