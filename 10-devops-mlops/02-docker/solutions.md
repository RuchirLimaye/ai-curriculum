# 01 - Docker: Solutions

## Part A: Concepts
1. **Layer caching:** Docker caches each instruction until a file in `COPY` or a command changes. Copying `requirements.txt` first lets Docker reuse the slow `pip install` layer whenever only application code changes.
2. **Build context:** Everything in the directory passed to `docker build` is tarred and sent to the Docker daemon. Without `.dockerignore`, `.venv/`, `.git/`, large datasets, and `.env` files are sent to the daemon (slowing builds and risking secret exposure via `COPY . .`).
3. **`ARG` vs `ENV`:** `ARG` is only available during `docker build`; `ENV` persists into the running container. `ARG API_KEY=...` is unsafe because build args are recorded in image metadata (`docker history`).
4. **`ENTRYPOINT` vs `CMD` & exec form:** `ENTRYPOINT` sets the main executable; `CMD` sets default arguments (easily overridden at `docker run`). Exec form (`["..."]`) runs your process as PID 1 directly so `SIGTERM` triggers graceful shutdown, whereas shell form wraps it in `/bin/sh -c` which can swallow signals.
5. **Model weights:** Baking multi-GB weights into the app image makes every code deploy push/pull gigabytes and breaks layer reuse. Mount a named volume / PVC or pull from a separate versioned model artifact store at startup.
6. **Port binding:** `127.0.0.1:8000:8000` binds only to localhost (safe for local dev); `8000:8000` binds `0.0.0.0`, exposing the port on all network interfaces.

## Part B: Debugging
1. **Exit code 137:** `128 + 9 (SIGKILL)` — typically **OOMKilled** by the kernel cgroup limit. Inspect `docker inspect <id>` (`OOMKilled: true`), `docker stats`, and container `--memory` limits / batch size.
2. **Two Compose bugs:**
   - Inside a container, `localhost` refers to the `api` container itself, not `redis`. Use the Compose service DNS name: `redis://redis:6379`.
   - `depends_on: [redis]` only waits for container start, not readiness. Add a `healthcheck` on `redis` and `depends_on: redis: condition: service_healthy`.
3. **Deleted `.env`:** No! Docker layers are additive/immutable—`.env` still exists in the earlier `COPY . .` layer and can be extracted from the image. Never `COPY` `.env` at all (exclude it in `.dockerignore`).

## Part C: Hands-on
See [mini-project/README.md](mini-project/README.md) and [mini-project/tests/test_container_app.py](mini-project/tests/test_container_app.py).
