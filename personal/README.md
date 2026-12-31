# Personal Studio Edition

Run the interactive studio locally in Docker with persistent SQLite progress, code execution history, per-lesson SM-2 flashcard scheduling, `matplotlib` plot capture, and live weekly journal editing.

> See [PORTAL_GUIDE.md](../PORTAL_GUIDE.md) for the full feature comparison between **Public Wiki Mode** and **Personal Studio Mode**.

## Quick Start

1. Build the static frontend bundle from the repository root:
   ```bash
   python3 web/build_data.py
   ```

2. Build and start the container:
   ```bash
   docker compose -f personal/docker-compose.yml up --build
   ```

3. Open the studio in your browser:
   ```
   http://127.0.0.1:8000
   ```

## Security Note
`personal/docker-compose.yml` binds exclusively to `127.0.0.1:8000:8000` (localhost only). Because `/api/run` executes Python code, never expose this port to a public network or untrusted users.
