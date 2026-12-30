# 06 - Database Access: Cheatsheet

## SQLAlchemy lifecycle
```python
engine = create_engine(url, pool_pre_ping=True)  # once
SessionLocal = sessionmaker(engine, expire_on_commit=False)
def get_session():
    with SessionLocal() as s: yield s             # request-scoped
```
Sync DB -> sync route. Async DB -> async engine/session. Session is not thread-safe or task-safe; never share across `gather`.

## Transaction
```python
with session.begin():
    session.add(row)
```
Service owns transaction; repository does not secretly commit. Catch known `IntegrityError` and map to stable 409; transaction rolls back. Don't hold transaction across LLM/network call.

## Data integrity
- Put invariants in DB: PK/FK/NOT NULL/CHECK/UNIQUE; app check alone races.
- Tenant in every query, join, unique key, cache and index.
- Bind SQL values; no string-concatenated SQL.
- Bounded page, select needed fields; avoid N+1; index common predicate/sort.

## Pagination
Stable keyset `(created_at, id)`; encode/sign cursor; use same ordering and tenant filter on next page.

## Migrations
Model change -> Alembic autogenerate -> review -> test upgrade from empty + prior version -> deploy. Expand/migrate/contract for zero downtime. `create_all()` is test/dev only.

## Production checks
Pool size × replicas <= DB connection budget; `pool_pre_ping`; engine lifecycle; run target-dialect integration/migration tests. Outbox for DB+queue atomicity.
