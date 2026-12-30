# 06 - Database Access: Worksheet

## A. Concepts
1. What are Engine, Session and sessionmaker?
2. Why should a Session not be shared by concurrent async tasks?
3. Where should transaction boundary live? Why avoid commit inside repository?
4. Why is DB UNIQUE needed when app checks for duplicates?
5. How should known integrity failure map to HTTP?
6. What is N+1 and how do you detect/fix it?
7. Offset vs keyset pagination: tradeoffs.
8. Why include tenant ID in unique constraints and every query?
9. Why is production `create_all()` insufficient?
10. Explain expand/migrate/contract.
11. What is the transactional outbox and what failure does it solve?
12. Why test on target DB in addition to SQLite?

## B. Coding
1. Define SQLAlchemy 2.x Document model with id, tenant, source URI, title, created timestamp, status, unique tenant/source.
2. Implement request-scoped Session dependency and app lifespan engine disposal.
3. Create and retrieve documents with tenant-scoped predicates.
4. Map duplicate-source IntegrityError to 409 after rollback.
5. Add keyset pagination by `(created_at,id)` and tests for duplicates and insert-between-pages.
6. Write Alembic migration and test upgrade from empty schema.
7. Add a transaction that stores document and outbox row atomically; simulate relay crash/retry.
8. Simulate concurrent duplicate creates and assert only one survives.

## C. Debug
```python
async def endpoint():
    session = SessionLocal()
    return await asyncio.gather(service(session, 1), service(session, 2))

with session.begin():
    row = session.get(Document, id)
    await llm_call(row.text)
```
Identify lifecycle/concurrency/locking risks and redesign.

## D. Quick quiz
1. Is SQL string interpolation safe for user values?
2. Who owns transaction commit?
3. Is Session thread-safe?
4. Which strategy supports blue/green schema evolution?
