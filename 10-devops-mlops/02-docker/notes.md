# 01 - Docker for AI & Backend Services

> **Prerequisites:** [01-foundations](../../01-foundations/README.md) (Linux, shell, networking), [06-apis-backend](../../09-apis-backend/README.md) (FastAPI, health probes, env config).  
> **Companion assets:** [Cheatsheet](cheatsheet.md) · [Worksheet](worksheet.md) · [Solutions](solutions.md) · [Mini-project](mini-project/README.md)  
> **Leads to:** [P01 - Dockerised ML Inference API](../../12-projects/P01-dockerised-ml-api/README.md)

## Learning outcomes
After this chapter and its lab, you should be able to:
1. Explain images, layers, build context, and why `.dockerignore` + dependency-first `COPY` speed up builds.
2. Write a **multi-stage** `Dockerfile` with a non-root user, `HEALTHCHECK`, pinned base/dependencies, and zero baked-in secrets.
3. Run containers with explicit port bindings (`127.0.0.1:...`), volumes, resource limits (`--memory`, `--cpus`), and env config.
4. Orchestrate an API + dependency (e.g., Redis) using `docker-compose.yml` with healthchecks and `depends_on: condition: service_healthy`.
5. Handle AI-specific constraints (large weights, CPU-only wheels, NVIDIA Container Toolkit / `--gpus all`) without bloating images.

---

## 1. Why Docker
Reproducible environments, dependency isolation (Python, CUDA, system libs), identical dev/CI/prod behavior, and the packaging unit Kubernetes schedules.

## 2. Core concepts [Must]

| Topic | Details |
|---|---|
| Image vs container | An **image** is an immutable, layered filesystem + config template; a **container** is a running/stopped writable instance of that image |
| Layers & caching | Each `RUN`/`COPY`/`ADD` creates a read-only layer. Put rarely changing steps (OS packages, `requirements.txt`) *before* `COPY src/` so code edits reuse cached dependency layers |
| Build context | `docker build .` sends the entire `.` directory to the daemon. Always add `.dockerignore` (`.venv/`, `__pycache__/`, `.git/`, `*.db`, `.env`, large data/weights) |
| `Dockerfile` instructions | `FROM`, `RUN`, `COPY`, `ENV` (runtime + build), `ARG` (build-time only), `WORKDIR`, `EXPOSE` (metadata only), `ENTRYPOINT` vs `CMD`, `HEALTHCHECK`, `USER` |
| Multi-stage builds | Build/compile wheels or `.venv` in a `builder` stage, then `COPY --from=builder` into a slim runtime image—dropping `gcc`, headers, and build caches |
| Networking | Default bridge vs user-defined bridge networks; on a user-defined/Compose network, containers resolve each other by **service name** (e.g., `redis://redis:6379`) |
| Ports | `-p 127.0.0.1:8000:8000` binds to localhost only (safe default for local dev); `-p 8000:8000` exposes on all interfaces |
| Storage | **Named volumes** persist DB/model caches across container restarts; **bind mounts** (`-v ./src:/app/src`) share host files in dev; **tmpfs** holds ephemeral in-memory data |
| Resource limits | `--memory 512m --cpus 1.0` (or Compose `deploy.resources.limits`) prevent one runaway inference worker from OOM-killing the host |
| Security | Non-root `USER`, no secrets in `ARG`/`ENV`/`COPY`, pin base tags (or digests), scan with Trivy/Grype, `--read-only` root FS where possible |
| Debugging | `docker logs -f`, `docker exec -it <c> sh`, `docker inspect`, `docker stats`, `docker system df`, `docker image prune` |

### `ENTRYPOINT` vs `CMD` and `ARG` vs `ENV`
- **`ENTRYPOINT`** defines the fixed executable (e.g., `["uvicorn", "app.main:app"]`); **`CMD`** provides default arguments (e.g., `["--host", "0.0.0.0", "--port", "8000"]`) that `docker run <img\> --port 9000` can override. Always use **exec form** (`["cmd", "arg"]`) so `SIGTERM` reaches your app cleanly instead of being swallowed by `/bin/sh`.
- **`ARG`** exists only during `docker build` (never use it for API keys—`ARG` values remain visible in `docker history`). **`ENV`** persists into the running container; inject runtime secrets via `--env-file` or a secret manager, never `ENV API_KEY=...` in the `Dockerfile`.

---

## 3. AI-specific Docker [Must]
- **GPU containers (no GPU required to learn the pattern):**
  - Host needs the NVIDIA driver + **NVIDIA Container Toolkit**; containers use `docker run --gpus all` (or Compose `reservations.devices`).
  - Match the container's CUDA userspace (`nvidia/cuda`, `pytorch/pytorch`) to a compatible host driver.
- **Large model weights:**
  - **Do not** `COPY` multi-GB weights into your app image (slow pushes, busted layer cache).
  - Instead, mount a persistent volume (e.g., `-v hf_cache:/home/app/.cache/huggingface`) or bake/mount a separate versioned model artifact.
- **Image size hygiene:**
  - Use CPU-only PyTorch wheels (`--index-url https://download.pytorch.org/whl/cpu`) for CPU APIs to avoid pulling 2+ GB of CUDA libraries.
  - Combine `pip install --no-cache-dir` with multi-stage builds and `.dockerignore`.
- **Reproducibility:** Pin base image versions (e.g., `python:3.12.8-slim`) and lock dependencies (`requirements.txt` / `uv.lock`).
- **Common ecosystem images:** `vllm/vllm-openai`, `ollama/ollama`, `qdrant/qdrant`, `pgvector/pgvector:pg16`, `redis:7-alpine`, `minio/minio`.

---

## 4. Multi-stage `Dockerfile` & Compose example

```dockerfile
FROM python:3.12-slim AS builder
WORKDIR /build
RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

FROM python:3.12-slim AS runtime
RUN useradd --create-home --shell /bin/bash appuser
WORKDIR /app
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY --chown=appuser:appuser app ./app
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz')"
CMD ["python", "-m", "app.main"]
```

```mermaid
flowchart LR
    subgraph compose[docker compose network]
        API[api:8000<br/>non-root, healthcheck, mem limit] -->|redis:6379| RD[(redis:7-alpine<br/>named volume + healthcheck)]
    end
    HOST[Host 127.0.0.1:8000] --> API
```

---

## 5. Lab: Containerized API + Compose ([mini-project](mini-project/README.md))
The lab in [mini-project/](mini-project/README.md) packages a FastAPI-compatible service (with a zero-dependency stdlib fallback server so tests run even without `pip`/`docker`) alongside a multi-stage `Dockerfile`, `.dockerignore`, `docker-compose.yml` (API + Redis), and automated unit/contract tests.

---

## Checklist
- [ ] Multi-stage image `< 300 MB` for a CPU API with non-root `USER` and `HEALTHCHECK`
- [ ] `.dockerignore` excludes `.venv/`, `__pycache__/`, `.env`, `.git/`, and local data
- [ ] Compose stack with `healthcheck`, `depends_on: condition: service_healthy`, named volume, and localhost-only port binding
- [ ] Trivy scan in CI with failing threshold on `HIGH`/`CRITICAL`
- [ ] Explain difference between `CMD` vs `ENTRYPOINT`, and `ENV` vs `ARG`
- [ ] Explain how to handle GPU (`--gpus all`) and multi-GB model weights without baking them into the image
