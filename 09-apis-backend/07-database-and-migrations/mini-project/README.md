# AP6 - SQLAlchemy catalogue and Alembic migration

**Goal:** persist tenant-scoped documents, enforce uniqueness in the database, manage one session per request, and version schema with Alembic.

## Run
```bash
cd mini-project
pip install -r requirements.txt
pytest -q
```

The tests use a fresh SQLite file under pytest's temporary directory. They do not need PostgreSQL, Redis or Docker.

## Layout
- `app/db.py`: SQLAlchemy 2.x model, engine/session factory, session dependency.
- `app/main.py`: app factory, tenant-scoped endpoints and safe duplicate handling.
- `alembic.ini`, `migrations/env.py`, `migrations/versions/0001_documents.py`: migration configuration and initial migration.
- `tests/test_db_api.py`: persistence, tenant scoping, uniqueness and rollback tests.

## How it works
Engine/session factory are created once for the app. A request dependency opens and closes one Session; the service endpoint owns the transaction. `Document` has a composite unique constraint `(tenant_id, source_uri)` so concurrent duplicate requests cannot both commit. Queries include the server-derived demo tenant. In this focused DB lab, tenant identity is fixed to `tenant-demo`; replace with AP5's verified principal dependency, never a caller-controlled tenant header.

The tests create schema with `Base.metadata.create_all()` only for isolated tests. Production schema changes are applied with Alembic migrations, not `create_all`. The migration creates the same table and index; autogenerate output must be reviewed.

## Extensions
1. Replace demo tenant with AP5 dependency and add two-tenant fixture.
2. Add cursor pagination by `(created_at, id)`.
3. Add outbox table and relay with at-least-once delivery/idempotency.
4. Run migrations against PostgreSQL in CI and test concurrent duplicate inserts.

## Production caveats
Set pool size across replicas within DB budget, configure SSL/credentials from a secret manager, add migration rollout/rollback plan, observability and backups. Never hold an open transaction while calling an LLM or external API.
