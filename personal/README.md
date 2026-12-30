# Personal Studio Edition

Run the interactive studio locally in Docker with persistent SQLite progress, code execution history, SM-2 flashcard scheduling, and live weekly journal editing.

## Quick Start (3 Steps)

1. Build and start the container from the repository root:
   ```bash
   docker compose -f personal/docker-compose.yml up --build
   ```

2. Open the studio in your browser:
   ```
   http://127.0.0.1:8000
   ```

3. **Security note:** `personal/docker-compose.yml` binds exclusively to `127.0.0.1:8000:8000` (localhost only). Because `/api/run` executes Python code, never expose this port to a public network or untrusted users.
