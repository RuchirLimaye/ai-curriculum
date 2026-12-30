# 08 - Streaming Systems — Notes

## 1. Problem Statement
Ingest and process unbounded event streams with ordering guarantees, consumer-group scaling, and schema evolution.

## 2. Prerequisites
[01-sql-and-databases](../01-sql-and-databases/notes.md), [04-data-pipelines](../04-data-pipelines/notes.md)

## 3. Intuitive Explanation
Kafka models streams as append-only partitioned logs. Ordering is guaranteed *within* a partition; consumer groups scale horizontally up to the number of partitions; offsets track progress for replay.

## 4. Formal Definition
- **Delivery semantics:** At-most-once (commit before process), At-least-once (process then commit; requires idempotency), Exactly-once (transactional/idempotent sink).
- **Schema compatibility:** Backward (new reader reads old), Forward (old reader reads new), Full (both).

## 5. Mathematical Derivation
Idempotent consumer invariant: $f(f(e)) = f(e)$ via deduplication on `event_id` ensures at-least-once delivery achieves effectively-once state.

### Detailed Mechanics
1. **Ordering & Partition Keys:** Kafka guarantees strict FIFO order *only* within a single partition; use `tenant_id` or `doc_id` as partition key so related events land in order.
2. **Consumer Rebalancing & Replay:** Resetting offsets to `earliest` replays historical events; idempotent consumers ensure replay never duplicates side effects.

## 6. Worked Examples
A 4-partition topic with 4 consumers in one group assigns 1 partition each; adding a 5th consumer leaves it idle.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Real-time feature pipelines, embedding ingestion queues, and large-scale corpus deduplication.

## 9. Limitations & Failure Modes
Partition skew, consumer lag spikes, poison-pill events, and breaking schema changes.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Kleppmann, *Designing Data-Intensive Applications* (Ch. 10–11).
