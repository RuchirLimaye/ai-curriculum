# 01 - Docker: Worksheet

Attempt every question before opening [solutions.md](solutions.md).

## Part A: Concepts
1. Why should `COPY requirements.txt .` and `pip install` come **before** `COPY app/ ./app/`?
2. What is the Docker **build context**, and why can a missing `.dockerignore` silently leak secrets or slow down builds?
3. Explain the difference between `ARG` and `ENV` in a `Dockerfile`. Why is `ARG API_KEY=...` unsafe?
4. Explain the difference between `ENTRYPOINT` and `CMD`, and why **exec form** (`["python", "-m", "app"]`) is preferred over **shell form** (`python -m app`).
5. Why should multi-GB LLM/vision weights generally **not** be baked into the application Docker image?
6. In `docker-compose.yml`, what is the difference between `ports: ["127.0.0.1:8000:8000"]` and `ports: ["8000:8000"]`?

## Part B: Debugging
1. A container exits immediately with code `137` during inference. What happened and what two flags/settings do you inspect?
2. Your Compose `api` container starts, immediately tries to connect to `redis://localhost:6379`, and crashes with `ConnectionRefusedError`, even though `redis` is in the same `docker-compose.yml`. List **two** bugs here.
3. You put `RUN rm .env` at the end of your `Dockerfile` after `COPY . .`. Is `.env` gone from the image? Why or why not?

## Part C: Hands-on
1. Inspect [mini-project/Dockerfile](mini-project/Dockerfile) and [mini-project/.dockerignore](mini-project/.dockerignore). Identify how non-root execution, layer caching, and healthchecks are implemented.
2. Run the mini-project's local test suite (`python3 -m unittest discover -s tests -v`) to verify the app endpoints, config handling, and Dockerfile/Compose invariants.
3. (When Docker is available) Build the image, verify it runs as non-root (`docker exec ... id`), check image size (`docker images`), and run `docker compose up -d`.
