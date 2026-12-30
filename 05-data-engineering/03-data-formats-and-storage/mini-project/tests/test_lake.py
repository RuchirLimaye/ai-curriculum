from __future__ import annotations

import gzip
import json
from datetime import date
from pathlib import Path

import pyarrow.parquet as pq
import pytest

import lake


@pytest.fixture
def root(tmp_path: Path) -> Path:
    for d in (date(2025, 3, 10), date(2025, 3, 11)):
        lake.generate_raw(tmp_path, d, n=3000, seed=1)
    return tmp_path


def raw_count(root: Path, day: str) -> int:
    return sum(1 for f in (root / "bronze" / f"day={day}").glob("*.gz") for _ in gzip.open(f, "rt"))


def test_clean_records_rejects_and_normalises():
    lines = [
        json.dumps({"request_id": "a", "ts": "2025-03-10T10:00:00+00:00", "tenant": " ACME ", "model": "small-model",
                    "status": "ok", "prompt_tokens": 1000, "completion_tokens": 100, "latency_ms": 12.5}),
        json.dumps({"request_id": "a", "ts": "2025-03-10T10:00:00+00:00", "tenant": "acme", "model": "small-model",
                    "status": "ok", "prompt_tokens": 1000, "completion_tokens": 100, "latency_ms": 12.5}),
        json.dumps({"request_id": "b", "ts": "2025-03-10T10:00:00+00:00", "model": "x", "status": "ok",
                    "prompt_tokens": 1, "completion_tokens": 1, "latency_ms": 1}),
        json.dumps({"request_id": "c", "ts": "2025-03-10T10:00:00+00:00", "tenant": "acme", "model": "x",
                    "status": "ok", "prompt_tokens": "n/a", "completion_tokens": 1, "latency_ms": 1}),
        "{broken json",
    ]
    rows, rejects = lake.clean_records(lines)
    assert [r["request_id"] for r in rows] == ["a"]
    assert rows[0]["tenant"] == "acme"
    assert rows[0]["cost_usd"] == pytest.approx((1000 * 0.15 + 100 * 0.60) / 1e6)
    assert rejects == {"bad_json": 1, "missing_field": 1, "bad_type": 1, "duplicate": 1}


def test_cache_hits_cost_nothing():
    line = json.dumps({"request_id": "a", "ts": "2025-03-10T10:00:00+00:00", "tenant": "t", "model": "large-model",
                       "status": "ok", "prompt_tokens": 5000, "completion_tokens": 500, "latency_ms": 3, "cache_hit": True})
    assert lake.clean_records([line])[0][0]["cost_usd"] == 0.0


def test_build_silver_accounts_for_every_raw_line(root):
    report = lake.build(root)
    for day, r in report.items():
        assert r["rows"] + sum(v for k, v in r.items() if k != "rows") == raw_count(root, day)
        assert r["duplicate"] > 0 and r["bad_type"] > 0 and r["missing_field"] > 0


def test_silver_schema_partitioning_and_uniqueness(root):
    lake.build(root)
    parts = sorted(p.name for p in (root / "silver" / "llm_calls").iterdir())
    assert parts == ["day=2025-03-10", "day=2025-03-11"]
    t = pq.read_table(root / "silver" / "llm_calls" / "day=2025-03-10" / "part-0.parquet")
    assert t.schema.equals(lake.SILVER_SCHEMA)
    assert pq.ParquetFile(root / "silver" / "llm_calls" / "day=2025-03-10" / "part-0.parquet").metadata.row_group(0).column(0).compression == "ZSTD"
    (dups,) = lake.query(root, "SELECT COUNT(*) - COUNT(DISTINCT request_id) FROM silver")[0]
    assert dups == 0
    assert set(r[0] for r in lake.query(root, "SELECT DISTINCT tenant FROM silver")) == set(lake.TENANTS)


def test_rebuild_is_idempotent_and_picks_up_new_raw_files(root):
    lake.build(root)
    (n1,) = lake.query(root, "SELECT COUNT(*) FROM silver")[0]
    lake.build(root)                                           # rerun: same result, no duplicates
    (n2,) = lake.query(root, "SELECT COUNT(*) FROM silver")[0]
    assert n1 == n2
    lake.generate_raw(root, date(2025, 3, 10), n=500, seed=99)  # late-arriving file for an existing day
    lake.build(root)
    (n3,) = lake.query(root, "SELECT COUNT(*) FROM silver")[0]
    assert n3 > n2
    assert not list((root / "silver" / "llm_calls").glob(".*"))  # no staging/old directories left behind


def test_gold_matches_silver(root):
    lake.build(root)
    (gold_cost,) = lake.query(root, "SELECT SUM(cost_usd) FROM gold")[0]
    (silver_cost,) = lake.query(root, "SELECT SUM(cost_usd) FROM silver")[0]
    (groups,) = lake.query(root, "SELECT COUNT(*) FROM gold")[0]
    assert gold_cost == pytest.approx(silver_cost, abs=groups * 0.00005)   # gold rounds each group to 4 decimals
    (req,) = lake.query(root, "SELECT SUM(requests) FROM gold")[0]
    (n,) = lake.query(root, "SELECT COUNT(*) FROM silver")[0]
    assert req == n
    (p95_ok,) = lake.query(root, "SELECT BOOL_AND(p95_latency_ms >= p50_latency_ms) FROM gold")[0]
    assert p95_ok


def test_partition_pruning_reads_one_day(root):
    lake.build(root)
    (n_day,) = lake.query(root, "SELECT COUNT(*) FROM silver WHERE day = '2025-03-11'")[0]
    t = pq.read_table(root / "silver" / "llm_calls" / "day=2025-03-11" / "part-0.parquet")
    assert n_day == t.num_rows


def test_bench_reports_sizes(root):
    lake.build(root)
    b = lake.bench(root)
    assert b["parquet_mb"] < b["csv_mb"]
    assert b["csv"] > 0 and b["parquet"] > 0


def test_cli(tmp_path, capsys):
    r = str(tmp_path / "lk")
    assert lake.main(["--root", r, "generate", "--days", "1", "--per-day", "500"]) == 0
    assert lake.main(["--root", r, "build"]) == 0
    assert lake.main(["--root", r, "report"]) == 0
    assert "cost by tenant" in capsys.readouterr().out
