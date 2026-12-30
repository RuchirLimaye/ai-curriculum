# 06 - Database Access: Solutions

## A
1. Engine manages dialect/pool; Session is a unit-of-work/identity-map for one transaction scope; sessionmaker creates Sessions.
2. Session tracks mutable transaction/identity-map state and is not safe for concurrent operations; use a session per task.
3. At service/use-case boundary, where all related writes are known. Hidden repository commits prevent composing atomic operations.
4. Concurrent requests can both pass an app check; DB uniqueness serializes/enforces invariant.
5. Known conflict -> stable 409 Problem response; unknown DB failures -> generic 500, logged internally without exposing query details.
6. One query per parent then one per child; detect via SQL/query-count instrumentation; eager load or batch.
7. OFFSET is simple but deep pages scan/shift and concurrent inserts cause duplicates/skips; keyset is stable/efficient with indexed unique ordering but needs cursor state.
8. Prevent cross-tenant collision/leak and ensure all filters/uniqueness are scoped to tenant.
9. It does not version/coordinate schema evolution, review locking/backfills or safely handle existing populated production schemas.
10. Add compatible new schema, deploy code that handles both, backfill, then later remove old schema after old code is gone.
11. Write domain change and outbox event in one DB transaction; relay publishes later and retries, avoiding dual-write crash gap.
12. Dialects differ in concurrency, types, locking, SQL and migrations; SQLite can't validate production behavior.

## B
AP6 project implements a request-scoped SQLAlchemy repository on SQLite and a versioned Alembic migration. Use the coding prompts to extend keyset paging and outbox.

## C
The same mutable Session is used concurrently, which is unsupported; DB work called from async context may block loop. Close session at request/task scope and do not `gather` on one session. Also holding a transaction while awaiting LLM increases lock duration and consumes a connection; read needed state, close/commit transaction, call model, then open a separate transaction for results (use optimistic version checks if state can change).

## D
1. No; bind parameters.
2. Service/use-case transaction boundary.
3. No.
4. Expand/migrate/contract.
