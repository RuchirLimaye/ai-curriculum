"""minilake: raw JSONL.gz LLM-call logs -> bronze -> silver Parquet (partitioned, deduped) -> gold metrics.

python lake.py generate --days 3 --per-day 50000      # synthetic raw logs into lake/bronze
python lake.py build                                  # bronze -> silver (idempotent per day) -> gold
python lake.py report                                 # DuckDB queries over silver/gold
python lake.py bench                                  # CSV vs Parquet query timings
"""
from __future__ import annotations

import argparse
import gzip
import json
import shutil
import sys
import time
import uuid
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import duckdb
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

MODELS = {"small-model": (0.15, 0.60), "large-model": (2.50, 10.00)}   # USD per 1M input / output tokens
TENANTS = ["acme", "globex", "initech", "umbrella"]

SILVER_SCHEMA = pa.schema([
    ("request_id", pa.string()),
    ("ts", pa.timestamp("ms", tz="UTC")),
    ("tenant", pa.dictionary(pa.int32(), pa.string())),
    ("model", pa.dictionary(pa.int32(), pa.string())),
    ("status", pa.dictionary(pa.int32(), pa.string())),
    ("prompt_tokens", pa.int32()),
    ("completion_tokens", pa.int32()),
    ("latency_ms", pa.float32()),
    ("cache_hit", pa.bool_()),
    ("cost_usd", pa.float64()),
])


# ---------------------------------------------------------------- bronze (raw, immutable)
def generate_raw(root: Path, day: date, n: int, seed: int = 0, dup_rate: float = 0.01) -> Path:
    """Write one gzip JSONL file of raw events for `day`, including messy records and duplicates."""
    rng = np.random.default_rng(seed + day.toordinal())
    out = root / "bronze" / f"day={day.isoformat()}" / f"events-{uuid.uuid4().hex[:8]}.jsonl.gz"
    out.parent.mkdir(parents=True, exist_ok=True)
    start = datetime(day.year, day.month, day.day, tzinfo=timezone.utc)
    seconds = np.sort(rng.integers(0, 86400, n))
    models = rng.choice(list(MODELS), n, p=[0.8, 0.2])
    with gzip.open(out, "wt", encoding="utf-8") as f:
        for i in range(n):
            rec = {
                "request_id": f"{day:%Y%m%d}-{i:07d}",
                "ts": (start + timedelta(seconds=int(seconds[i]))).isoformat(),
                "tenant": str(rng.choice(TENANTS, p=[0.5, 0.25, 0.15, 0.1])),
                "model": str(models[i]),
                "status": str(rng.choice(["ok", "error", "timeout"], p=[0.96, 0.03, 0.01])),
                "prompt_tokens": int(rng.integers(50, 4000)),
                "completion_tokens": int(rng.integers(10, 800)),
                "latency_ms": round(float(rng.gamma(2.0, 400.0 if models[i] == "large-model" else 150.0)), 1),
                "cache_hit": bool(rng.random() < 0.25),
            }
            r = rng.random()
            if r < 0.002:
                rec["prompt_tokens"] = "n/a"                     # type error to be rejected
            elif r < 0.004:
                rec.pop("tenant")                                 # missing required field
            elif r < 0.006:
                rec["tenant"] = rec["tenant"].upper() + " "       # inconsistent casing/whitespace
            f.write(json.dumps(rec) + "\n")
            if rng.random() < dup_rate:                           # at-least-once delivery -> duplicates
                f.write(json.dumps(rec) + "\n")
    return out


# ---------------------------------------------------------------- silver (clean, typed, deduped)
def _cost(model: str, p: int, c: int) -> float:
    price_in, price_out = MODELS.get(model, (0.0, 0.0))
    return (p * price_in + c * price_out) / 1_000_000


def clean_records(lines) -> tuple[list[dict], dict[str, int]]:
    """Parse and validate raw JSON lines. Returns good rows and a reject report by reason."""
    good: dict[str, dict] = {}
    rejects = {"bad_json": 0, "missing_field": 0, "bad_type": 0, "duplicate": 0}
    required = ("request_id", "ts", "tenant", "model", "status", "prompt_tokens", "completion_tokens", "latency_ms")
    for line in lines:
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            rejects["bad_json"] += 1
            continue
        if any(k not in rec for k in required):
            rejects["missing_field"] += 1
            continue
        try:
            row = {
                "request_id": str(rec["request_id"]),
                "ts": datetime.fromisoformat(rec["ts"]),
                "tenant": str(rec["tenant"]).strip().lower(),
                "model": str(rec["model"]),
                "status": str(rec["status"]),
                "prompt_tokens": int(rec["prompt_tokens"]),
                "completion_tokens": int(rec["completion_tokens"]),
                "latency_ms": float(rec["latency_ms"]),
                "cache_hit": bool(rec.get("cache_hit", False)),
            }
        except (TypeError, ValueError):
            rejects["bad_type"] += 1
            continue
        if row["request_id"] in good:
            rejects["duplicate"] += 1
            continue
        row["cost_usd"] = 0.0 if row["cache_hit"] else _cost(row["model"], row["prompt_tokens"], row["completion_tokens"])
        good[row["request_id"]] = row
    return list(good.values()), rejects


def build_silver_day(root: Path, day: str) -> dict[str, int]:
    """Rebuild silver/day=<day> from all bronze files of that day. Safe to rerun (atomic partition swap)."""
    bronze_dir = root / "bronze" / f"day={day}"
    lines = (line for f in sorted(bronze_dir.glob("*.jsonl.gz")) for line in gzip.open(f, "rt", encoding="utf-8"))
    rows, rejects = clean_records(lines)
    rows.sort(key=lambda r: (r["tenant"], r["ts"]))              # clustering improves stats and compression
    table = pa.Table.from_pylist(rows, schema=SILVER_SCHEMA)

    final = root / "silver" / "llm_calls" / f"day={day}"
    staging = final.with_name(f".staging-day={day}-{uuid.uuid4().hex[:6]}")
    staging.mkdir(parents=True)
    pq.write_table(table, staging / "part-0.parquet", compression="zstd", row_group_size=64_000)
    if final.exists():
        old = final.with_name(f".old-day={day}-{uuid.uuid4().hex[:6]}")
        final.rename(old)
        staging.rename(final)
        shutil.rmtree(old)
    else:
        staging.rename(final)
    return {"rows": table.num_rows, **rejects}


# ---------------------------------------------------------------- gold (aggregates)
def build_gold(root: Path) -> Path:
    silver = root / "silver" / "llm_calls"
    out = root / "gold" / "daily_tenant_metrics.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.execute(f"""
        COPY (
          SELECT day, tenant, model,
                 COUNT(*)                                       AS requests,
                 AVG(CASE WHEN status <> 'ok' THEN 1 ELSE 0 END) AS error_rate,
                 AVG(CASE WHEN cache_hit THEN 1 ELSE 0 END)     AS cache_hit_rate,
                 SUM(prompt_tokens + completion_tokens)         AS tokens,
                 ROUND(SUM(cost_usd), 4)                        AS cost_usd,
                 quantile_cont(latency_ms, 0.5)                 AS p50_latency_ms,
                 quantile_cont(latency_ms, 0.95)                AS p95_latency_ms
          FROM read_parquet('{silver}/**/*.parquet', hive_partitioning = true)
          GROUP BY day, tenant, model ORDER BY day, tenant, model
        ) TO '{out}' (FORMAT parquet, COMPRESSION zstd)""")
    return out


def build(root: Path) -> dict[str, dict[str, int]]:
    days = sorted(p.name.split("=", 1)[1] for p in (root / "bronze").glob("day=*"))
    report = {d: build_silver_day(root, d) for d in days}
    build_gold(root)
    return report


# ---------------------------------------------------------------- queries
def query(root: Path, sql: str) -> list[tuple]:
    """Run SQL where `silver` and `gold` are views over the lake."""
    con = duckdb.connect()
    con.execute(f"CREATE VIEW silver AS SELECT * FROM read_parquet('{root}/silver/llm_calls/**/*.parquet', hive_partitioning = true)")
    con.execute(f"CREATE VIEW gold AS SELECT * FROM read_parquet('{root}/gold/daily_tenant_metrics.parquet')")
    return con.execute(sql).fetchall()


def bench(root: Path) -> dict[str, float]:
    """Same aggregate on CSV vs Parquet (all columns vs pushdown-friendly)."""
    csv = root / "bench" / "llm_calls.csv"
    csv.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    src = f"read_parquet('{root}/silver/llm_calls/**/*.parquet', hive_partitioning = true)"
    con.execute(f"COPY (SELECT * FROM {src}) TO '{csv}' (HEADER)")
    q = "SELECT tenant, SUM(cost_usd) FROM {t} WHERE model = 'large-model' GROUP BY tenant"
    timings = {}
    for name, t in (("csv", f"read_csv('{csv}', header = true)"), ("parquet", src)):
        t0 = time.perf_counter()
        for _ in range(3):
            con.execute(q.format(t=t)).fetchall()
        timings[name] = (time.perf_counter() - t0) / 3
    timings["csv_mb"] = csv.stat().st_size / 1e6
    timings["parquet_mb"] = sum(f.stat().st_size for f in (root / "silver").rglob("*.parquet")) / 1e6
    return timings


# ---------------------------------------------------------------- CLI
def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="lake")
    p.add_argument("--root", default="lake")
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate")
    g.add_argument("--days", type=int, default=3)
    g.add_argument("--per-day", type=int, default=50_000)
    g.add_argument("--start", default="2025-03-10")
    sub.add_parser("build")
    sub.add_parser("report")
    sub.add_parser("bench")
    args = p.parse_args(argv)
    root = Path(args.root)

    if args.cmd == "generate":
        d0 = date.fromisoformat(args.start)
        for i in range(args.days):
            print("wrote", generate_raw(root, d0 + timedelta(days=i), args.per_day))
    elif args.cmd == "build":
        for day, r in build(root).items():
            print(day, r)
    elif args.cmd == "report":
        print("cost by tenant (USD):")
        for row in query(root, "SELECT tenant, ROUND(SUM(cost_usd), 2) FROM gold GROUP BY 1 ORDER BY 2 DESC"):
            print("  ", row)
        print("p95 latency by model (ms):")
        for row in query(root, "SELECT model, ROUND(quantile_cont(latency_ms, 0.95)) FROM silver GROUP BY 1 ORDER BY 1"):
            print("  ", row)
        print("error rate by day:")
        for row in query(root, "SELECT day, ROUND(AVG(CASE WHEN status <> 'ok' THEN 1 ELSE 0 END), 4) FROM silver GROUP BY 1 ORDER BY 1"):
            print("  ", row)
    elif args.cmd == "bench":
        for k, v in bench(root).items():
            print(f"{k:>11}: {v:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
