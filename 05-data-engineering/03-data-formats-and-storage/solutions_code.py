"""Reference solutions for worksheet 02-data/03 Part B (pyarrow, duckdb, pandas, numpy).

python solutions_code.py          # writes into a temporary directory and asserts results
"""
from __future__ import annotations

import json
import os
import tempfile
import time
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq

rng = np.random.default_rng(0)
tmp = Path(tempfile.mkdtemp(prefix="ws03_"))
N = 1_000_000

# B1 build data and write in several formats
df = pd.DataFrame({
    "id": np.arange(N),
    "ts": pd.Timestamp("2025-03-10", tz="UTC") + pd.to_timedelta(rng.integers(0, 5 * 86400, N), unit="s"),
    "user_id": rng.integers(0, 10_000, N),
    "event": rng.choice(["view", "click", "cart", "purchase", "refund"], N, p=[0.6, 0.25, 0.1, 0.04, 0.01]),
    "amount": np.round(rng.gamma(2.0, 20.0, N), 2),
})
df["day"] = df["ts"].dt.strftime("%Y-%m-%d")
files = {
    "csv": tmp / "events.csv",
    "jsonl": tmp / "events.jsonl",
    "parquet_snappy": tmp / "events_snappy.parquet",
    "parquet_zstd": tmp / "events_zstd.parquet",
}
df.to_csv(files["csv"], index=False)
df.to_json(files["jsonl"], orient="records", lines=True, date_format="iso")
df.to_parquet(files["parquet_snappy"], compression="snappy", index=False)
df.to_parquet(files["parquet_zstd"], compression="zstd", index=False)
sizes = {k: os.path.getsize(v) / 1e6 for k, v in files.items()}


def timed(fn):
    t0 = time.perf_counter()
    out = fn()
    return out, time.perf_counter() - t0


_, t_csv = timed(lambda: pd.read_csv(files["csv"]))
_, t_pq = timed(lambda: pd.read_parquet(files["parquet_zstd"]))
assert sizes["parquet_zstd"] < sizes["csv"] / 2 and sizes["jsonl"] > sizes["csv"]

# B2 column pruning (timings are noisy on fast machines; the amount of data decoded is not)
two, t_two = timed(lambda: pq.read_table(files["parquet_zstd"], columns=["event", "amount"]))
full, t_all = timed(lambda: pq.read_table(files["parquet_zstd"]))
assert two.nbytes < full.nbytes / 2

# B3 metadata
meta = pq.ParquetFile(files["parquet_zstd"]).metadata
col = meta.schema.names.index("amount")
stats = meta.row_group(0).column(col).statistics
assert meta.row_group(0).column(col).compression == "ZSTD" and stats.min >= 0 and stats.max > stats.min

# B4 sorted + small row groups -> row-group skipping on user_id
sorted_tbl = pa.Table.from_pandas(df.sort_values("user_id"), preserve_index=False)
pq.write_table(sorted_tbl, tmp / "sorted.parquet", row_group_size=N // 10)
unsorted_tbl = pa.Table.from_pandas(df, preserve_index=False)
pq.write_table(unsorted_tbl, tmp / "unsorted.parquet", row_group_size=N // 10)


def groups_that_may_match(path: Path, value: int) -> int:
    md = pq.ParquetFile(path).metadata
    idx = md.schema.names.index("user_id")
    return sum(1 for i in range(md.num_row_groups)
               if md.row_group(i).column(idx).statistics.min <= value <= md.row_group(i).column(idx).statistics.max)


assert groups_that_may_match(tmp / "sorted.parquet", 42) == 1        # min/max stats let the reader skip 9 of 10
assert groups_that_may_match(tmp / "unsorted.parquet", 42) == 10     # every group spans all users: nothing skipped
assert len(pq.read_table(tmp / "sorted.parquet", filters=[("user_id", "=", 42)])) == (df.user_id == 42).sum()

# B5 hive partitioning by day
pq.write_to_dataset(pa.Table.from_pandas(df, preserve_index=False), tmp / "lake", partition_cols=["day"])
days = sorted(p.name for p in (tmp / "lake").iterdir())
assert days == [f"day=2025-03-{d}" for d in range(10, 15)]
one_day = ds.dataset(tmp / "lake", format="parquet", partitioning="hive").to_table(filter=ds.field("day") == "2025-03-12")
assert one_day.num_rows == (df.day == "2025-03-12").sum()

# B6 DuckDB on the partitioned lake
res = duckdb.sql(f"""
    SELECT day, event, ROUND(SUM(amount), 2) AS revenue
    FROM read_parquet('{tmp}/lake/**/*.parquet', hive_partitioning = true)
    WHERE event = 'purchase' GROUP BY day, event ORDER BY day""").df()
expected = df[df.event == "purchase"].groupby("day")["amount"].sum().round(2)
assert np.allclose(res["revenue"].to_numpy(), expected.to_numpy())

# B7 CSV -> Parquet with DuckDB COPY
duckdb.sql(f"COPY (SELECT * FROM read_csv('{files['csv']}', header = true)) TO '{tmp}/from_csv.parquet' (FORMAT parquet, COMPRESSION zstd)")
assert duckdb.execute(f"SELECT COUNT(*) FROM '{tmp}/from_csv.parquet'").fetchone()[0] == N

# B8 leading zeros: CSV loses type information, Parquet keeps it
codes = pd.DataFrame({"code": ["01234", "00042"]})
codes.to_csv(tmp / "codes.csv", index=False)
codes.to_parquet(tmp / "codes.parquet", index=False)
assert pd.read_csv(tmp / "codes.csv")["code"].tolist() == [1234, 42]
assert pd.read_csv(tmp / "codes.csv", dtype={"code": str})["code"].tolist() == ["01234", "00042"]
assert pd.read_parquet(tmp / "codes.parquet")["code"].tolist() == ["01234", "00042"]

# B9 embeddings in .npy and Parquet
emb = rng.normal(size=(10_000, 384)).astype(np.float32)
emb /= np.linalg.norm(emb, axis=1, keepdims=True)
np.save(tmp / "emb.npy", emb)
arr = pa.FixedSizeListArray.from_arrays(pa.array(emb.ravel()), 384)
pq.write_table(pa.table({"chunk_id": np.arange(len(emb)), "embedding": arr}), tmp / "emb.parquet")
back_npy = np.load(tmp / "emb.npy", mmap_mode="r")
back_pq = np.stack(pq.read_table(tmp / "emb.parquet")["embedding"].to_numpy(zero_copy_only=False)).astype(np.float32)
assert np.array_equal(back_npy, emb) and np.array_equal(back_pq, emb) and emb.nbytes == 10_000 * 384 * 4

# B10 JSONL chat dataset validation
examples = [
    {"messages": [{"role": "user", "content": "Hi"}, {"role": "assistant", "content": "Hello! How can I help?"}]},
    {"messages": [{"role": "user", "content": "2+2?"}, {"role": "assistant", "content": "4"}]},
]
with open(tmp / "chat.jsonl", "w", encoding="utf-8") as f:
    for ex in examples:
        f.write(json.dumps(ex, ensure_ascii=False) + "\n")
    f.write('{"messages": [{"role": "user"}]}\n')                       # invalid: missing content
    f.write("not json\n")
valid, errors, approx_tokens = 0, [], 0
with open(tmp / "chat.jsonl", encoding="utf-8") as f:
    for lineno, line in enumerate(f, 1):
        try:
            obj = json.loads(line)
            msgs = obj["messages"]
            assert all({"role", "content"} <= m.keys() for m in msgs)
            valid += 1
            approx_tokens += sum(len(m["content"]) for m in msgs) // 4
        except (json.JSONDecodeError, KeyError, AssertionError) as e:
            errors.append((lineno, type(e).__name__))
assert valid == 2 and [e[0] for e in errors] == [3, 4] and approx_tokens > 0

print("sizes (MB):", {k: round(v, 1) for k, v in sizes.items()})
print(f"read csv {t_csv:.2f}s vs parquet {t_pq:.2f}s; 2 columns {t_two:.3f}s vs all {t_all:.3f}s")
print("worksheet 02-data/03 reference solutions: all asserts passed")
