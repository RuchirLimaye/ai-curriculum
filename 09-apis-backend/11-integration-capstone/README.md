# AP9 - Secure Document-Ingestion API Capstone

**Purpose:** integrate the 06 APIs course with DMP5's parser. A tenant-authenticated client uploads a supported document; the API stores it safely, commits document + outbox event + idempotency record, returns `202`, and a worker publishes/processes the job. The worker extracts, redacts PII, chunks with section/page metadata and persists tenant-scoped chunks. Clients poll status or subscribe to SSE status events.

## Architecture

```mermaid
flowchart LR
    C[Client with API key] -->|multipart + Idempotency-Key| A[FastAPI]
    A --> V[Validate size, extension and signature]
    V --> S[Opaque private storage key]
    A --> DB[(SQL database<br/>documents, chunks, idempotency, outbox)]
    DB -->|outbox relay| R[(Redis Stream)]
    R --> W[Worker]
    W --> P[DMP5 parser + PII redaction + chunker]
    P --> DB
    C -->|poll / SSE| A
```

## Run locally
Requires Python 3.11+, Redis (or Fakeredis in tests), and the sibling DMP5 module at `../../05-data-engineering/05-document-processing/mini-project`.
```bash
cd 09-capstone
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
export REDIS_URL=redis://localhost:6379/0
export DATABASE_URL=sqlite:///./capstone.db
export UPLOAD_DIR=./private_uploads
alembic upgrade head
uvicorn app.main:app --reload
```
In another terminal, run `python -m app.worker` to start the reference worker. API key is injected via environment `CAPSTONE_API_KEY` and maps to the demo tenant only. Do not deploy the example key/config.

## API contract
| Route | Auth | Result |
|---|---|---|
| `POST /v1/documents` multipart `file` + `Idempotency-Key` | `documents:write` | 202 with document/job ID, status URL, event URL; same key+content replays; changed content -> 409 |
| `GET /v1/documents/{id}` | `documents:read` | tenant-scoped status/metadata |
| `GET /v1/documents/{id}/chunks` | `documents:read` | bounded tenant-scoped redacted chunks |
| `GET /v1/documents/{id}/events` | `documents:read` | SSE status/progress events; terminal ready/failed event |

Unsupported file bytes, extension mismatch and oversize uploads are rejected before enqueue. Original filename is display metadata only; storage key is random. Authentication determines tenant; caller cannot set `tenant_id`.

## How each stage works
1. **Auth and limits:** resolve API key digest to principal and scope; tenant is trusted server-side identity. Enforce per-tenant limits at gateway and app.
2. **Upload:** stream bounded chunks into an exclusive temporary file; hash while reading; inspect actual signature; reject mismatches. Move to opaque private storage key.
3. **Atomic acceptance:** one DB transaction stores document, idempotency request hash/response and outbox row. A duplicate idempotency key with same hash returns prior job; different hash is conflict.
4. **Outbox relay:** publishes outbox event to Redis Stream and marks it sent. Crash between publish and marking may duplicate the event; worker is idempotent by document ID/status.
5. **Worker:** claims a stream delivery; validates job/document; marks processing; invokes DMP5 `load`, `redact_pii`, `chunk_document`; replaces chunk rows in one transaction and marks indexed. Retry is bounded; poison jobs become failed/DLQ. A production worker must reclaim stale pending deliveries and apply backoff.
6. **Status/SSE:** ordinary GET is source of truth. SSE emits current state, not an ephemeral claim of guaranteed replay. Worker status transition is persisted before message ack.
7. **Privacy/access:** PII redaction occurs before chunks persist; queries include `tenant_id`. Re-auth and tenant-scope every status/chunk request. Keep uploaded raw files in private storage under retention policy.

## Tests
```bash
pytest -q
```
Tests use SQLite temporary database, FakeRedis, a synthetic PDF and a temporary private directory; no live service required. They cover auth, tenant isolation, validation, idempotent replay/conflict, outbox dispatch, parser/PII/chunk persistence, retries and SSE terminal events. An Alembic upgrade test checks the initial schema migration.

## Production hardening / acceptance
- Replace API key demo with AP5/OIDC, rotate/revoke secrets; add scopes and audit.
- Move raw files to encrypted object storage with malware scan/quarantine and retention.
- Use the included Alembic migration (PostgreSQL in production); Redis TLS/ACL/persistence; outbox relay leases and stale-message reclaim.
- Add bounded concurrency, per-tenant quotas, AP8 distributed rate limiter, provider circuit breakers and cost budgets.
- Add parser sandbox/time/memory limits, OCR queue, DOCX/PPTX policy, extraction quality checks and dead-letter operations.
- Keep vector indexing as a separate idempotent stage; apply tenant ACL before retrieval (AP9 extension).
- Add observability: request/job IDs, queue age, stage latency, retries/DLQ, PII counts and cost; redact content and credentials.

## Extension tasks
1. Add a migration from an existing populated schema and test expand/migrate/contract rollout.
2. Add Redis `XAUTOCLAIM`, scheduled backoff and an audited DLQ replay command.
3. Use MinIO/S3 multipart presigned uploads and malware scanning.
4. Index chunks into pgvector; tenant-filter every query; implement deletion propagation.
5. Add API key rotation, read/write scopes and per-tenant token budget from AP5/AP8.
6. Benchmark p95/p99 upload-to-index latency and report throughput/cost at realistic file sizes.
