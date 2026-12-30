# Dockerized API + Compose Lab

A minimal, production-shaped containerized service that prepares you for [P01 - Dockerised ML Inference API](../../../12-projects/P01-dockerised-ml-api/README.md).

## Files
- `Dockerfile`: Multi-stage build (`python:3.12-slim`), virtual env in `/opt/venv`, non-root `appuser`, `HEALTHCHECK`, exec-form `CMD`.
- `.dockerignore`: Excludes `.venv/`, `.git/`, `.env`, `__pycache__/`, and local data/tests.
- `docker-compose.yml`: Runs `api` + `redis:7-alpine` with healthchecks, `depends_on: condition: service_healthy`, named volume, memory/CPU limits, and `127.0.0.1:8000:8000` binding.
- `app/main.py`: Exposes `GET /healthz`, `GET /readyz`, and `POST /v1/predict` (uses FastAPI when installed; falls back to Python's stdlib `http.server` so local tests run with zero external packages).
- `tests/test_container_app.py`: Verifies HTTP endpoints, validation/error handling, and Dockerfile/Compose security invariants.

## Run tests locally (no Docker or `pip` required)
```bash
cd 07-devops-mlops/01-docker/mini-project
python3 -m unittest discover -s tests -v
```

## Build & run with Docker (when Docker is installed)
```bash
cd 07-devops-mlops/01-docker/mini-project
docker build -t practice-api:0.1.0 .
docker images practice-api:0.1.0
docker compose up -d --build
curl -s http://127.0.0.1:8000/healthz
curl -s -X POST http://127.0.0.1:8000/v1/predict \
  -H "Content-Type: application/json" \
  -d '{"text": "Docker layers make builds fast"}'
docker compose down
```
