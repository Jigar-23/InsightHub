.PHONY: up down logs load-test compile

up:
	docker compose up --build

down:
	docker compose down

logs:
	docker compose logs -f

load-test:
	k6 run k6/search.js

compile:
	PYTHONPYCACHEPREFIX=/tmp/insighthub-pycache python3 -m compileall .

