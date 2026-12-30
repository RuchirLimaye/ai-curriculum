# 06 - Database Access and Migrations: Notes

Goal: connect FastAPI to a relational database with explicit session/transaction lifetime, safe SQL, constraints, migrations and predictable concurrency.

## 1. Relational data and constraints
Model entities and relationships; normalize to avoid update anomalies, then denormalize only with measured need. Put invariants in DB constraints: primary/foreign keys, `NOT NULL`, `CHECK`, `UNIQUE`. Application checks improve messages but cannot prevent concurrent races; unique constraint is final arbiter.

For multi-tenant data, include `tenant_id` in rows, unique constraints, indexes, join predicates and all read/update/delete queries. Database row-level security can add defense in depth but requires careful connection/session tenant context and pooled-connection reset.

## 2. SQLAlchemy 2.x structure
- `Engine`: connection pool and dialect; create once per process/app lifespan, not per request.
- `Session`: identity map + unit of work; request-scoped; not thread-safe and not shared across concurrent tasks.
- `SessionLocal`: factory configured with `expire_on_commit`, autoflush policy.
- ORM model: typed `Mapped[T]`, `mapped_column`.
- Repository/service: isolates persistence details; avoid leaking Session into unrelated layers.

```python
engine = create_engine(url, pool_pre_ping=True)
SessionLocal = sessionmaker(engine, expire_on_commit=False)

def get_session():
    with SessionLocal() as session:
        yield session
```
Use sync route + sync engine for sync DB driver; async route + `AsyncSession`/async driver for async DB. Never call blocking sync DB from an async event loop. An `AsyncSession` is not safe for concurrent `asyncio.gather` tasks; create one session per task/transaction.

## 3. Unit of work and transactions
A transaction groups changes atomically. Use `with session.begin():` or explicit `commit`/`rollback`; do not commit inside a low-level repository method when caller needs to coordinate multiple writes. HTTP request dependency closes session; service owns transaction boundary. After a DB error, rollback before reusing session. Translate known integrity violations (e.g. unique source) to 409; don't expose SQL/constraint internals.

```python
try:
    with session.begin():
        session.add(row)
except IntegrityError as exc:
    # transaction has rolled back; map known constraint to conflict
    raise DuplicateSource() from exc
```
Avoid holding transactions open while calling external APIs/LLMs; write state, commit, then enqueue or use outbox pattern.

## 4. Query safety and performance
- ORM parameters bind values; raw SQL must use parameters, never string concat.
- Avoid N+1: eager load deliberately (`selectinload`/`joinedload`), inspect query count.
- Index fields used by filters/sorts/joins; composite order matters. Include tenant first where queries filter by tenant.
- Cursor/keyset pagination scales better than deep OFFSET. Sort by stable unique tuple (`created_at,id`) and index it.
- Use projections and bounded page size; do not load unbounded rows/blobs.
- Use `EXPLAIN (ANALYZE, BUFFERS)` carefully with representative production-like data.

## 5. Migrations (Alembic)
Schema changes are versioned source code; deploy migration before code requiring new column, use expand/migrate/contract for zero downtime. Review autogenerate output; it doesn't detect all renames/data transformations/check changes. Use transaction where supported; plan locks, table rewrite and backfill on large tables. Never run `create_all()` as production migration strategy.

Typical flow: change model -> `alembic revision --autogenerate` -> review script -> test upgrade from empty and prior version -> deploy migration -> deploy app -> later remove deprecated column. Downgrade should be understood; data loss may be irreversible.

## 6. Pooling, lifecycle and failure modes
Set pool size/max overflow based on DB connection budget across replicas. `pool_pre_ping` handles stale connections; pool timeout makes overload explicit. With serverless/forked workers, create engine after fork or use supported pooler. Dispose on app shutdown. A session must not outlive request/task.

Handle transient serialization/deadlock errors with bounded retry around the entire idempotent transaction, not arbitrary statement replay. Unique conflicts may need application-level idempotency.

## 7. SQLite vs production DB
SQLite is useful for local labs, but differs in concurrency, locking, types, JSON behavior, migrations, isolation and SQL support. SQLite `:memory:` may create per-connection databases; use `StaticPool` or file DB for tests. Test production migrations/queries on target database in CI.

## 8. Async jobs, outbox and consistency
DB update + queue publish are not one atomic transaction. A crash between commit and publish loses the job; publish-before-commit may enqueue nonexistent state. Transactional outbox writes job/event row in same DB transaction; relay publishes reliably with idempotent consumers. AP7 expands this pattern.

## 9. Testing strategy
- Unit tests for service/repository with isolated DB; use rollback/fixtures.
- Integration tests for real DB dialect and migrations; assert constraints, isolation and transaction rollback.
- Test two concurrent creates of same unique resource (only one succeeds).
- Test tenant scope on every query, page boundaries, optimistic concurrency where needed.
- Migration test upgrades clean schema and an older populated schema.

## 10. Checklist
- Engine lifespan-managed; one session per request/task; connection budget known.
- Transaction ownership explicit; external call outside transaction.
- Tenant predicate in repository; constraints/indexes reviewed.
- SQL parameterized; bounded result sets; no N+1 surprises.
- Alembic migrations tested and reviewed; no production `create_all`.
- Integrity errors mapped safely; logs redact SQL params/PII as configured.
