# 07 - Distributed Data Processing — Cheatsheet

- **Narrow:** `map`, `filter` (no shuffle) | **Wide:** `groupBy`, `join` (shuffle)
- **Skew fix:** Salted keys + two-stage aggregation; broadcast small tables
