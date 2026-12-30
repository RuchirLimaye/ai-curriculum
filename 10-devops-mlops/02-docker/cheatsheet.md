# 01 - Docker: Cheatsheet

## Build & inspect
```bash
docker build -t my-api:0.1.0 .
docker images my-api:0.1.0                # check image size
docker history my-api:0.1.0               # inspect layer sizes / leaked ARGs
```

## Run safely
```bash
docker run --rm -d \
  --name my-api \
  -p 127.0.0.1:8000:8000 \
  --memory 512m --cpus 1.0 \
  --env-file .env \
  -v model_cache:/home/appuser/.cache \
  my-api:0.1.0
```

## Debug & cleanup
```bash
docker ps -a
docker logs -f --tail 100 my-api
docker exec -it my-api sh
docker stats --no-stream
docker system df
docker system prune -f
```

## Compose
```bash
docker compose up -d --build
docker compose ps
docker compose logs -f api
docker compose down                       # keep named volumes
docker compose down -v                    # also delete named volumes
```

## Dockerfile rules of thumb
- Pin base tag (`python:3.12-slim`), never `:latest` in prod.
- Copy `requirements.txt` / `pyproject.toml` **before** `COPY app/` for layer caching.
- Always include `.dockerignore` (`.venv`, `.git`, `.env`, `__pycache__`, `*.db`).
- Use multi-stage builds + `--no-cache-dir`.
- Drop root privileges (`USER appuser`) and add `HEALTHCHECK`.
- Use JSON exec form for `CMD`/`ENTRYPOINT` so `SIGTERM` works.
