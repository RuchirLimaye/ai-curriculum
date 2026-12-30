# Lab 01 — Distributed Systems: Saga Compensation & Exponential Backoff

## Objectives
1. Simulate a multi-step workflow where step 2 raises an error and verify step 1's compensating rollback runs in reverse order.
2. Verify `backoff_cap` caps wait times at `cap` to prevent unbounded retry delays.

## Steps
1. Run `python3 -m unittest discover -s tests`.
2. Run `python3 -m code.experiments`.
