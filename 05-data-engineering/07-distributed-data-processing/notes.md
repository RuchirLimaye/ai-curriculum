# 07 - Distributed Data Processing — Notes

## 1. Problem Statement
Process terabyte-scale datasets across clusters while avoiding shuffle bottlenecks and partition skew.

## 2. Prerequisites
[01-sql-and-databases](../01-sql-and-databases/notes.md), [04-data-pipelines](../04-data-pipelines/notes.md)

## 3. Intuitive Explanation
Distributed engines (Spark, Ray Data, Dask) split data into partitions processed in parallel. Narrow transformations (map, filter) stay local; wide transformations (groupBy, join) trigger expensive network shuffles.

## 4. Formal Definition
- **Speedup (Amdahl):** $S(N) = \frac{1}{(1-p) + p/N}$.
- **Skew factor:** $\text{max\_partition\_size} / \text{median\_partition\_size}$.

## 5. Mathematical Derivation
If 1% of work is serial ($1-p=0.01$), even infinite cores ($N\to\infty$) cap speedup at $100\times$.

### Detailed Mechanics
1. **Narrow vs. Wide Transformations:** `map`/`filter` stay within each partition; `groupBy`/`join` require a network shuffle.
2. **Mitigating Skew:** Two-stage salted aggregation appends random `0..k-1` to hot keys, aggregates locally, then strips the salt for final merge.

## 6. Worked Examples
Salting a hot key `"user_0"` into `"user_0#0".."user_0#9"` spreads a 10M-row skew across 10 workers before a two-stage aggregation.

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
