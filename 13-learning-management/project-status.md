# Project Readiness, How to Run and Why Each Project Matters

## Short answer

The **MP1–MP9** (`01-foundations`), **DMP1–DMP6** (`02-data`), **AP1–AP9** (`06-apis-backend`), and the **16 modules across `03-genai-llm`, `04-rag`, `05-vision`, `07-devops-mlops`, and `08-security-governance`** all have runnable local code, `solutions_code.py`, and unit tests. They are educational labs, not production deployments. The **P01–P10 entries in `09-projects` remain project briefs/specifications**, ready to implement one at a time via Prompt 8 in [next-chapter-prompts.md](next-chapter-prompts.md).

## Readiness at a glance

| Group | Current status | Verification / caveat | Why it matters |
|---|---|---|---|
| MP1–MP3 | Runnable shell labs; scripts were executed | Local Linux tools required | Terminal, OS, shell automation and log-processing foundations |
| MP4 | GitLab script and scenarios are present, but not yet verified end-to-end | Git is not installed in the current environment; README says syntax-only verification | Branching, conflict resolution, recovery, rebasing and repository hygiene |
| MP5–MP9 | Runnable Python mini-projects with tests | 70 tests across these five projects passed during authoring | Networking, Python, data analysis, tested package design and ML fundamentals |
| DMP1–DMP6 | Runnable local data projects | 68 tests passed; Docker/Postgres, live Redis, real OCR and cloud storage are optional and were not verified | SQL/search, cache, Parquet, pipelines, parsing/PII/chunking and data quality; these feed RAG |
| AP1–AP9 | Runnable API/backend labs | 50 tests passed; primarily SQLite and FakeRedis; live Redis/Postgres and Docker are not required for core tests | Contracts, FastAPI, async, auth, persistence, jobs and reliability; AP9 integrates DMP5 |
| Tracks `03`, `04`, `05`, `07`, `08` | Complete modules (`01`–`04`/`05`) with `solutions_code.py` + `mini-project/` labs | 91 unit tests passed (`03`: 33, `04`: 21, `05`: 11, `07`: 21, `08`: 5) using Python 3.12 stdlib; live Docker/GPU/K8s/cloud APIs not run | LLM APIs, serving, fine-tuning, MCP agents, RAG, vector DBs, evals, CV, Document AI, Docker, CI/CD, observability, MLOps, K8s, security |
| P01–P10 | Design briefs only; not runnable yet | Markdown project plans, not app repositories | Portfolio-scale integrations to implement after the related chapters |

**Important distinction:** “Runnable” means the included example or test suite can run with its listed dependencies. It does not mean every optional extension is implemented, a live service has been configured, or the project is production-ready.

## More precise API project status

| Project | Tests | Implemented core | Not included or not production-verified |
|---|---:|---|---|
| AP1 HTTP/REST | 4 | OpenAPI contract and contract checks | No production service |
| AP2 FastAPI | 10 | CRUD, validation, error mapping, pagination, health/readiness | In-memory repository; no persistent DB |
| AP3 Async | 6 | Bounded fan-out, partial failures, retries, cancellation | Upstream services are mocked |
| AP4 Streaming/files | 4 | SSE example and bounded PDF/PNG upload | WebSocket chat and download are lesson/extension work, not implemented in the mini-project |
| AP5 Auth | 5 | Demo API-key auth, scopes, tenant-scoped reads | No production key lifecycle or full OAuth/JWT implementation |
| AP6 Database | 4 | SQLAlchemy + SQLite, constraints, Alembic upgrade test | PostgreSQL integration not run |
| AP7 Jobs | 5 | Redis Streams adapter, status, retries and dead-letter tests with FakeRedis | Live Redis, stale-pending reclaim and backoff/lease operations need extension |
| AP8 Reliability | 4 | Token bucket, idempotency and circuit-breaker unit tests | State is process-local; Locust load run not performed; `X-Tenant` is test-only |
| AP9 Capstone | 8 | Upload/auth, SQLite/Alembic, outbox, FakeRedis worker, DMP5 parser, PII-redacted chunks, SSE status | Live Redis/Postgres, object storage, malware scanning and production key management not verified |

The API project tests total 50. The individual project READMEs describe exact setup, test and run steps, plus production limitations.

## How to run a learning project

1. **Open its project README first.** It is the source of truth for prerequisites, paths, setup and commands. Do not assume one project's dependencies cover another.
2. **Use a project-local virtual environment** for Python labs; install only the listed `requirements.txt`.
3. **Run tests before changing code.** This confirms the starter project works in your environment and teaches you what its contract guarantees.
4. **Run the demo/service command from that README.** Try its sample input and inspect the output, files or database it creates.
5. **Read the implementation and trace one request/record end-to-end.** Relate code to the module notes; then attempt the worksheet without opening solutions.
6. **Do one extension** and add a test for it. Record what you changed, what passed, what was unavailable, and a short explanation in your lab notes.
7. **Clean generated data/caches** only after you know which output is disposable. Keep datasets, credentials and generated artifacts out of Git unless the project explicitly expects them.

For most Python mini-projects, the pattern is: change directory into that mini-project, create/activate a virtual environment, install that project's requirements, and run `python -m pytest -q`. Some projects also have a demo, CLI or server command; use the README for that exact command. Shell labs use `bash` scripts and their README's usage instructions.

### Special prerequisites and boundaries

- **MP4:** install Git before trying its setup/check scenarios. Its script creates disposable repositories; follow its `reset`/cleanup instructions.
- **DMP1/DMP2:** default SQLite/in-memory or fake backends are testable locally. Compose Postgres/pgvector and live Redis are optional service integrations.
- **AP9:** its tests use SQLite and FakeRedis. Running the live API/worker needs Redis, a database migration, and the sibling DMP5 parser path; follow [AP9's README](../09-apis-backend/11-integration-capstone/README.md).
- **P01–P10:** do not look for a `pytest` command yet. Their current files describe goals and acceptance criteria; implement each project using the project prompt only after its supporting chapters are learned.
- **API keys, cloud credentials, GPUs and paid model endpoints:** optional. Use mocks or small local fixtures first; never put secrets in source code or logs.

## Project significance and the reuse chain

- **MP1–MP9** teach the tools and coding habits that make later systems debuggable.
- **DMP1–DMP6** supply persistent data, caching, orchestration, document parsing, chunk metadata and trustworthy evaluation data.
- **AP1–AP9** turn those data capabilities into service contracts, authenticated APIs, durable jobs and safe operations. AP9 already demonstrates an end-to-end document ingestion flow.
- **P01–P10** are the next larger portfolio builds. They should reuse the tested components instead of replacing them: P02/P03 use DMP5 and LLM/RAG chapters; P05 combines P03 and P04; P07 uses P03/P06 plus security; P10 combines P05 and P09.

The value is not merely “the app runs.” A strong project proves you can explain a design, test failure cases, measure quality/latency/cost, identify limitations and reproduce the result. For your personal learning status, mark a tracker item only after you can rebuild or explain the relevant part without copying the solution.
