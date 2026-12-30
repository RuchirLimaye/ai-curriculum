# 09 - Distributed Systems — Solutions

1. A compensation step itself can fail and be retried; idempotency prevents double-refunds or corrupt state.
2. Synchronized clients all retry at the exact same $2^k$ timestamps.
