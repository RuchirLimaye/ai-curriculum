# AP4 - SSE generation and safe bounded upload

**Module:** 06 APIs / 04 Streaming and files | **Needs:** Python 3.10+, FastAPI, python-multipart, httpx, pytest

## Goal
Serve an incremental SSE event sequence, then accept a strictly bounded PDF/PNG upload without trusting the client filename or MIME type. Generated storage keys are opaque and files are stored outside the app's static tree.

## Run
```bash
cd mini-project
pip install -r requirements.txt
pytest -q
uvicorn app.main:app --reload
```

## Routes
- `GET /v1/generate?prompt=...`: demonstration stream with `meta`, token, `done`; the fake producer keeps test output deterministic. Replace with an async model client and propagate cancellation.
- `POST /v1/uploads`: multipart `file`, max 1 MiB actual received bytes; validates PDF/PNG signatures; writes a generated `.pdf`/`.png` identifier into a configurable temp storage directory. No download route is exposed in this minimal lab.

## How it works
SSE yields framed UTF-8 events through `StreamingResponse` with no-cache and proxy-buffering headers. The test reads the full body and checks event order; production clients should consume incrementally. Uploads are read in bounded chunks and counted; a content-length check is only an optimization. The original filename is not used as a path or storage key. On size/type failure, temp artifacts are removed.

## Tests
- event stream content type and event sequence
- upload accepts valid small PDF/PNG signatures
- rejects spoofed magic and oversized input
- generated key never includes submitted filename/path

## Production caveats
This is educational, not a malware scanner. Add ingress limits, virus scanning/quarantine, parser limits, tenant authentication/authorization, retention, object storage, audit logs, rate limits and integration tests through the deployed proxy. Never stream a user-controlled prompt into provider logs.
