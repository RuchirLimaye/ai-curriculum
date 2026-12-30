"""Reference solutions for worksheet 02-data/04 Part B (stdlib only). Run: python solutions_code.py"""
from __future__ import annotations

import hashlib
import json
import os
import random
import tempfile
from collections.abc import Callable, Iterable, Iterator
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any


# B1 topological sort with cycle detection (Kahn's algorithm)
def topo_sort(graph: dict[str, set[str]]) -> list[str]:
    nodes = set(graph) | {d for deps in graph.values() for d in deps}
    indeg = {n: 0 for n in nodes}
    children: dict[str, set[str]] = {n: set() for n in nodes}
    for n, deps in graph.items():
        for d in deps:
            indeg[n] += 1
            children[d].add(n)
    ready = sorted(n for n in nodes if indeg[n] == 0)
    order: list[str] = []
    while ready:
        n = ready.pop(0)
        order.append(n)
        for c in sorted(children[n]):
            indeg[c] -= 1
            if indeg[c] == 0:
                ready.append(c)
        ready.sort()
    if len(order) != len(nodes):
        raise ValueError(f"cycle among: {sorted(n for n in nodes if indeg[n] > 0)}")
    return order


# B2 parallel levels
def levels(graph: dict[str, set[str]]) -> list[list[str]]:
    depth: dict[str, int] = {}
    for n in topo_sort(graph):
        depth[n] = 1 + max((depth[d] for d in graph.get(n, set())), default=-1)
    out: list[list[str]] = [[] for _ in range(max(depth.values()) + 1)]
    for n, d in depth.items():
        out[d].append(n)
    return [sorted(level) for level in out]


# B3 retry with backoff + jitter
def retry(fn: Callable[[], Any], attempts: int = 3, base: float = 0.5,
          retry_on: tuple[type[BaseException], ...] = (ConnectionError, TimeoutError),
          sleep: Callable[[float], None] = lambda s: None, jitter: Callable[[], float] = random.random) -> Any:
    for i in range(attempts):
        try:
            return fn()
        except retry_on:
            if i == attempts - 1:
                raise
            sleep(base * 2**i + jitter() * base)


# B4 incremental with overlap window + dedupe
def incremental_ids(rows: list[tuple[str, datetime]], watermark: datetime, overlap: timedelta):
    latest: dict[str, datetime] = {}
    for rid, ts in rows:
        if ts > watermark - overlap and (rid not in latest or ts > latest[rid]):
            latest[rid] = ts
    new_wm = max([watermark, *latest.values()])
    return sorted(latest.items()), new_wm


# B5 atomic write
def atomic_write(path: Path, data: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)                     # atomic rename on the same filesystem
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


# B6 fingerprint
def fingerprint(code_version: str, params: dict[str, Any], upstream_fps: Iterable[str]) -> str:
    payload = json.dumps({"code": code_version, "params": params, "up": sorted(upstream_fps)}, sort_keys=True)
    return hashlib.sha256(payload.encode()).hexdigest()[:16]


# B7 batching + checkpointed processing
def batch(items: Iterable[Any], size: int) -> Iterator[list[Any]]:
    buf: list[Any] = []
    for x in items:
        buf.append(x)
        if len(buf) == size:
            yield buf
            buf = []
    if buf:
        yield buf


def process_with_checkpoint(items: list[Any], batch_size: int, process_fn: Callable[[list[Any]], None],
                            checkpoint: Path) -> int:
    done = int(checkpoint.read_text()) if checkpoint.exists() else 0
    processed = 0
    for i, b in enumerate(batch(items, batch_size)):
        if i < done:
            continue                              # finished before the crash
        process_fn(b)
        processed += 1
        atomic_write(checkpoint, str(i + 1))      # checkpoint only after the batch succeeded
    return processed


# B8 reconciliation
def reconcile(rows_in: int, rows_out: int, rejects: dict[str, int]) -> dict[str, int]:
    total_rejects = sum(rejects.values())
    if rows_in != rows_out + total_rejects:
        raise AssertionError(f"lost rows: in={rows_in} out={rows_out} rejected={total_rejects}")
    return {"rows_in": rows_in, "rows_out": rows_out, "rows_rejected": total_rejects}


if __name__ == "__main__":
    g = {"parse": {"fetch"}, "chunk": {"parse"}, "embed": {"chunk"}, "bm25": {"chunk"}, "publish": {"embed", "bm25"}}
    assert topo_sort(g) == ["fetch", "parse", "chunk", "bm25", "embed", "publish"]
    assert levels(g) == [["fetch"], ["parse"], ["chunk"], ["bm25", "embed"], ["publish"]]
    try:
        topo_sort({"a": {"c"}, "b": {"a"}, "c": {"b"}, "d": set()})
        raise AssertionError
    except ValueError as e:
        assert "['a', 'b', 'c']" in str(e)

    calls, delays = {"n": 0}, []

    def flaky() -> str:
        calls["n"] += 1
        if calls["n"] < 3:
            raise ConnectionError("429")
        return "ok"

    assert retry(flaky, attempts=4, base=1.0, sleep=delays.append, jitter=lambda: 0.0) == "ok" and delays == [1.0, 2.0]
    try:
        retry(lambda: (_ for _ in ()).throw(ValueError("bad data")), attempts=5)
        raise AssertionError
    except ValueError:
        pass

    t0 = datetime(2025, 3, 14, 12, 0)
    rows = [("a", t0 - timedelta(minutes=90)), ("b", t0 - timedelta(minutes=30)), ("b", t0 + timedelta(minutes=5)),
            ("c", t0 + timedelta(minutes=10)), ("d", t0 - timedelta(minutes=50))]
    picked, wm = incremental_ids(rows, watermark=t0, overlap=timedelta(hours=1))
    assert [r for r, _ in picked] == ["b", "c", "d"] and dict(picked)["b"] == t0 + timedelta(minutes=5)
    assert wm == t0 + timedelta(minutes=10)

    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "out" / "data.json"
        atomic_write(p, '{"a": 1}')
        assert p.read_text() == '{"a": 1}' and [x.name for x in p.parent.iterdir()] == ["data.json"]

        a = fingerprint("v1", {"size": 800, "overlap": 100}, ["x", "y"])
        assert a == fingerprint("v1", {"overlap": 100, "size": 800}, ["y", "x"])
        assert a != fingerprint("v2", {"size": 800, "overlap": 100}, ["x", "y"])

        seen: list[list[int]] = []
        crash = {"at": 3}

        def process(b: list[int]) -> None:
            if crash["at"] is not None and b[0] == crash["at"] * 10:
                raise RuntimeError("simulated crash")
            seen.append(b)

        items, ckpt = list(range(50)), Path(d) / "ckpt"
        try:
            process_with_checkpoint(items, 10, process, ckpt)
        except RuntimeError:
            pass
        assert ckpt.read_text() == "3" and len(seen) == 3
        crash["at"] = None
        assert process_with_checkpoint(items, 10, process, ckpt) == 2        # resumes: only batches 3 and 4
        assert [x for b in seen for x in b] == items

    assert reconcile(100, 95, {"bad_type": 3, "duplicate": 2}) == {"rows_in": 100, "rows_out": 95, "rows_rejected": 5}
    try:
        reconcile(100, 90, {"bad_type": 3})
        raise AssertionError
    except AssertionError as e:
        assert "lost rows" in str(e)

    print("worksheet 02-data/04 reference solutions: all asserts passed")
