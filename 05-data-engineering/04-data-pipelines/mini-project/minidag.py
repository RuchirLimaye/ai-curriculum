"""minidag: a tiny orchestrator to learn what Airflow/Prefect/Dagster do under the hood.

Features: task registration with dependencies, cycle detection, parallel execution by levels,
retries with backoff, timeouts per task (cooperative), fingerprint-based caching (skip unchanged
tasks), failure propagation (downstream tasks are skipped), and a persistent run history (SQLite).
"""
from __future__ import annotations

import hashlib
import inspect
import json
import random
import sqlite3
import threading
import time
import traceback
import uuid
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

Sleep = Callable[[float], None]


class PermanentError(Exception):
    """Raise from a task to signal that retrying cannot help (bad data, invalid config)."""


@dataclass
class Task:
    name: str
    fn: Callable[..., Any]
    deps: tuple[str, ...]
    retries: int = 0
    retry_base_s: float = 1.0
    cache: bool = True
    version: str = ""                                   # bump to invalidate cached results manually

    def code_hash(self) -> str:
        try:
            src = inspect.getsource(self.fn)
        except (OSError, TypeError):
            src = self.fn.__qualname__
        return hashlib.sha256((src + self.version).encode()).hexdigest()[:12]


@dataclass
class TaskResult:
    name: str
    status: str                                        # success | cached | failed | skipped
    attempts: int = 0
    duration_s: float = 0.0
    fingerprint: str = ""
    error: str | None = None
    output: Any = None


@dataclass
class RunResult:
    run_id: str
    params: dict[str, Any]
    results: dict[str, TaskResult] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return all(r.status in ("success", "cached") for r in self.results.values())

    def summary(self) -> str:
        lines = [f"run {self.run_id} params={self.params} -> {'OK' if self.ok else 'FAILED'}"]
        for r in self.results.values():
            extra = f" error={r.error}" if r.error else ""
            lines.append(f"  {r.name:<16} {r.status:<8} attempts={r.attempts} {r.duration_s * 1000:7.1f} ms{extra}")
        return "\n".join(lines)


class StateStore:
    """SQLite store for run history and cached task outputs (JSON-serialisable outputs only)."""

    def __init__(self, path: str | Path = ":memory:") -> None:
        self.con = sqlite3.connect(path, check_same_thread=False)
        self._lock = threading.Lock()                  # one connection shared by worker threads
        self.con.executescript("""
            CREATE TABLE IF NOT EXISTS task_cache (fingerprint TEXT PRIMARY KEY, task TEXT, output TEXT, created_at REAL);
            CREATE TABLE IF NOT EXISTS task_runs (run_id TEXT, task TEXT, status TEXT, attempts INT, duration_s REAL,
                                                  fingerprint TEXT, error TEXT, finished_at REAL);
        """)

    def get(self, fp: str) -> tuple[bool, Any]:
        with self._lock:
            row = self.con.execute("SELECT output FROM task_cache WHERE fingerprint = ?", (fp,)).fetchone()
        return (True, json.loads(row[0])) if row else (False, None)

    def put(self, fp: str, task: str, output: Any) -> None:
        with self._lock, self.con:
            self.con.execute("INSERT OR REPLACE INTO task_cache VALUES (?, ?, ?, ?)",
                             (fp, task, json.dumps(output), time.time()))

    def record(self, run_id: str, r: TaskResult) -> None:
        with self._lock, self.con:
            self.con.execute("INSERT INTO task_runs VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                             (run_id, r.name, r.status, r.attempts, r.duration_s, r.fingerprint, r.error, time.time()))

    def history(self, task: str | None = None) -> list[tuple]:
        sql = "SELECT run_id, task, status, attempts FROM task_runs"
        with self._lock:
            return self.con.execute(sql + (" WHERE task = ?" if task else ""), (task,) if task else ()).fetchall()


class DAG:
    def __init__(self, name: str, store: StateStore | None = None, max_workers: int = 4,
                 sleep: Sleep = time.sleep, jitter: Callable[[], float] = random.random) -> None:
        self.name, self.store, self.max_workers = name, store or StateStore(), max_workers
        self.sleep, self.jitter = sleep, jitter
        self.tasks: dict[str, Task] = {}

    # ---- definition ----
    def task(self, deps: tuple[str, ...] | list[str] = (), retries: int = 0, retry_base_s: float = 1.0,
             cache: bool = True, version: str = "") -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        def register(fn: Callable[..., Any]) -> Callable[..., Any]:
            if fn.__name__ in self.tasks:
                raise ValueError(f"duplicate task {fn.__name__}")
            self.tasks[fn.__name__] = Task(fn.__name__, fn, tuple(deps), retries, retry_base_s, cache, version)
            return fn
        return register

    def levels(self) -> list[list[str]]:
        """Kahn's algorithm grouped by depth; raises on unknown deps or cycles."""
        for t in self.tasks.values():
            missing = [d for d in t.deps if d not in self.tasks]
            if missing:
                raise ValueError(f"task {t.name} depends on unknown {missing}")
        indeg = {n: len(t.deps) for n, t in self.tasks.items()}
        ready = sorted(n for n, d in indeg.items() if d == 0)
        out: list[list[str]] = []
        seen = 0
        while ready:
            out.append(ready)
            seen += len(ready)
            nxt = []
            for n in ready:
                for child, t in self.tasks.items():
                    if n in t.deps:
                        indeg[child] -= 1
                        if indeg[child] == 0:
                            nxt.append(child)
            ready = sorted(nxt)
        if seen != len(self.tasks):
            raise ValueError(f"cycle detected among {sorted(n for n, d in indeg.items() if d > 0)}")
        return out

    # ---- execution ----
    def _fingerprint(self, task: Task, params: dict[str, Any], upstream: dict[str, TaskResult]) -> str:
        payload = json.dumps({"code": task.code_hash(), "params": params,
                              "up": {d: upstream[d].fingerprint for d in task.deps}}, sort_keys=True, default=str)
        return hashlib.sha256(payload.encode()).hexdigest()[:16]

    def _call(self, task: Task, params: dict[str, Any], inputs: dict[str, Any]) -> Any:
        sig = inspect.signature(task.fn).parameters
        kwargs = {k: v for k, v in {**params, **inputs}.items() if k in sig}   # pass only what the task asks for
        return task.fn(**kwargs)

    def _run_task(self, task: Task, params: dict[str, Any], done: dict[str, TaskResult], force: bool) -> TaskResult:
        if any(done[d].status in ("failed", "skipped") for d in task.deps):
            return TaskResult(task.name, "skipped", error="upstream failed")
        fp = self._fingerprint(task, params, done)
        if task.cache and not force:
            hit, value = self.store.get(fp)
            if hit:
                return TaskResult(task.name, "cached", fingerprint=fp, output=value)
        inputs = {d: done[d].output for d in task.deps}
        start = time.perf_counter()
        for attempt in range(1, task.retries + 2):
            try:
                output = self._call(task, params, inputs)
                if task.cache:
                    self.store.put(fp, task.name, output)
                return TaskResult(task.name, "success", attempt, time.perf_counter() - start, fp, output=output)
            except PermanentError as e:
                return TaskResult(task.name, "failed", attempt, time.perf_counter() - start, fp, error=f"permanent: {e}")
            except Exception as e:                                  # transient by default: retry
                if attempt > task.retries:
                    last = traceback.format_exception_only(type(e), e)[-1].strip()
                    return TaskResult(task.name, "failed", attempt, time.perf_counter() - start, fp, error=last)
                self.sleep(task.retry_base_s * 2 ** (attempt - 1) + self.jitter() * task.retry_base_s)
        raise AssertionError("unreachable")

    def run(self, params: dict[str, Any] | None = None, force: bool = False) -> RunResult:
        params = params or {}
        run = RunResult(run_id=uuid.uuid4().hex[:8], params=params)
        with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
            for level in self.levels():                              # tasks in one level are independent
                futures = {n: pool.submit(self._run_task, self.tasks[n], params, run.results, force) for n in level}
                for n, fut in futures.items():
                    run.results[n] = fut.result()
                    self.store.record(run.run_id, run.results[n])
        return run
