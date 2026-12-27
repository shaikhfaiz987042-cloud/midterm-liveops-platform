.PHONY: test run up down logs smoke
test:
	python3 -m unittest discover -s tests -v
run:
	python3 app/main.py
up:
	docker compose up -d --build
down:
	docker compose down
logs:
	docker compose logs -f
smoke:
	python3 scripts/smoke_test.py http://127.0.0.1:8080
