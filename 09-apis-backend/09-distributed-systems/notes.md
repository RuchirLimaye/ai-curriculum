# 09 - Distributed Systems — Notes

## 1. Problem Statement
Handle network partitions, partial failures, retries, and multi-step workflows across distributed services.

## 2. Prerequisites
[08-background-jobs-and-messaging](../08-background-jobs-and-messaging/notes.md)

## 3. Intuitive Explanation
Under a network partition (P), a distributed system must choose between Consistency (C) and Availability (A). Multi-step workflows replace 2PC with Sagas (local transactions + compensating actions) and use exponential backoff with jitter to avoid thundering herds.

## 4. Formal Definition
- **CAP:** During a partition, choose CP (reject stale/split writes) or AP (serve available, possibly stale state).
- **Full-jitter backoff:** $\text{sleep} \sim \text{Uniform}(0, \min(cap, base \cdot 2^{\text{attempt}}))$.

## 5. Mathematical Derivation
Without jitter, 1000 clients failing at $t=0$ retry simultaneously at $t=1, 2, 4\text{ s}$, causing synchronized retry storms.

### Detailed Mechanics
1. **Saga Execution:** Execute local steps $T_1, T_2, \dots$; on failure at $T_k$, run compensating actions $C_{k-1}, \dots, C_1$ in reverse order.
2. **Backpressure:** Propagate `429`/`503` or bounded-queue rejection upstream instead of buffering unboundedly.

## 6. Worked Examples
Saga for document ingestion: `create_record -> upload_blob -> enqueue_job`; if `enqueue_job` fails, compensate by `delete_blob -> mark_failed`.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Distributed locks (fencing tokens), idempotent retries with jitter, Saga orchestration, backpressure.

## 9. Limitations & Failure Modes
Distributed locks without fencing tokens are unsafe under GC pauses or clock skew.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Martin Kleppmann, *Designing Data-Intensive Applications*; Marc Brooker, *Exponential Backoff And Jitter*.
