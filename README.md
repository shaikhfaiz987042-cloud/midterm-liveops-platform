# LiveOps Platform — Mid-Term DevOps Project

A small live-match score API used to practise a fuller DevOps workflow:
Docker, Docker Compose, Nginx reverse proxy, GitHub Actions CI, manual CD,
Prometheus metrics/alerts, smoke tests and rollback.

> Honest scope: this is a **learning/portfolio project**, not production
> experience. Data is in memory, there is no database/auth, and the CD
> workflow intentionally does not deploy until a real server + secrets exist.

## Idea (simple words)

Faiz ke sports-operations background se idea liya: live match score API.
User match dekh/add kar sakta hai. Asli seekh app nahi, uske around ka
system hai — code push ho to test/build/smoke automatic, app container mein
chale, Nginx front door bane, Prometheus health/metrics dekhe, deploy manual
approval se ho aur problem aaye to rollback ready ho.

## Workflow

```mermaid
flowchart LR
    Dev[Developer push / PR] --> CI[GitHub Actions CI]
    CI --> Test[Unit tests]
    Test --> Build[Docker image build]
    Build --> Smoke[Container smoke test]
    Smoke -->|green| Merge[Merge to main]
    Merge --> CD[Manual CD workflow]
    CD --> Server[Server: docker compose up]
    Server --> Nginx[Nginx :8080]
    Nginx --> App[Python API :8000]
    Prom[Prometheus :9090] -->|scrape /metrics| App
    Prom --> Alert[Alert rules: app down / errors]
    Server -->|smoke fails| Rollback[Rollback previous commit]
```

## Run live demo

Without Docker:

```bash
python3 app/main.py
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/api/matches
curl -X POST http://127.0.0.1:8000/api/matches \
  -H 'Content-Type: application/json' \
  -d '{"home":"Pune","away":"Goa","home_score":10,"away_score":9}'
curl http://127.0.0.1:8000/metrics
```

With Docker (full stack):

```bash
docker compose up -d --build
python3 scripts/smoke_test.py http://127.0.0.1:8080
# App via Nginx: http://127.0.0.1:8080
# Prometheus:    http://127.0.0.1:9090
docker compose down
```

## Test

```bash
python3 -m unittest discover -s tests -v
```

## What I practised

- Python API with validation, health/readiness and Prometheus-style metrics
- Slim non-root Docker image + HEALTHCHECK
- Compose stack: app + Nginx + Prometheus, health-gated startup
- CI on push/PR: tests → image build → container smoke test
- Manual CD with environment choice and secret-gated real deploy
- Alert rules, deploy/rollback scripts, Makefile, env example

## Next steps

Database (Postgres), image registry + tagged releases, HTTPS, Grafana
dashboard, then Kubernetes basics.
