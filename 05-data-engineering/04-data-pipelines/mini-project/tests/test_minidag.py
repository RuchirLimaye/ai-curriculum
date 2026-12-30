from __future__ import annotations

import json
import threading
import time
from pathlib import Path

import pytest

import pipeline
from minidag import DAG, PermanentError, StateStore


def no_sleep(_: float) -> None:
    return None


def make_dag(**kw) -> DAG:
    return DAG("t", store=StateStore(":memory:"), sleep=no_sleep, jitter=lambda: 0.0, **kw)


def test_levels_and_dependency_injection():
    dag = make_dag()

    @dag.task()
    def a(x: int) -> int:
        return x + 1

    @dag.task()
    def b() -> int:
        return 10

    @dag.task(deps=["a", "b"])
    def c(a: int, b: int, x: int) -> int:
        return a * b + x

    assert dag.levels() == [["a", "b"], ["c"]]
    run = dag.run({"x": 2})
    assert run.ok and run.results["c"].output == 32


def test_cycles_and_unknown_deps_are_rejected():
    dag = make_dag()

    def x(): return 1
    def y(): return 2
    dag.task(deps=["y"])(x)
    dag.task(deps=["x"])(y)
    with pytest.raises(ValueError, match="cycle"):
        dag.levels()

    dag2 = make_dag()

    def z(): return 1
    dag2.task(deps=["missing"])(z)
    with pytest.raises(ValueError, match="unknown"):
        dag2.levels()


def test_independent_tasks_run_in_parallel():
    dag = make_dag(max_workers=4)
    active, peak, lock = [0], [0], threading.Lock()

    def make(name):
        def fn():
            with lock:
                active[0] += 1
                peak[0] = max(peak[0], active[0])
            time.sleep(0.1)
            with lock:
                active[0] -= 1
            return name
        fn.__name__ = name
        return fn

    for n in ("p1", "p2", "p3", "p4"):
        dag.task(cache=False)(make(n))
    t0 = time.perf_counter()
    assert dag.run().ok
    assert peak[0] == 4 and time.perf_counter() - t0 < 0.35


def test_retries_transient_then_succeeds_with_backoff():
    sleeps: list[float] = []
    dag = DAG("t", store=StateStore(":memory:"), sleep=sleeps.append, jitter=lambda: 0.0)
    calls = {"n": 0}

    @dag.task(retries=3, retry_base_s=0.5)
    def flaky() -> str:
        calls["n"] += 1
        if calls["n"] < 3:
            raise ConnectionError("503")
        return "ok"

    run = dag.run()
    assert run.ok and run.results["flaky"].attempts == 3 and sleeps == [0.5, 1.0]


def test_permanent_error_is_not_retried_and_downstream_is_skipped():
    dag = make_dag()
    calls = {"n": 0}

    @dag.task(retries=5)
    def load() -> list:
        calls["n"] += 1
        raise PermanentError("schema mismatch")

    @dag.task(deps=["load"])
    def transform(load: list) -> int:
        return len(load)

    @dag.task()
    def independent() -> int:
        return 1

    run = dag.run()
    assert not run.ok and calls["n"] == 1
    assert run.results["load"].status == "failed" and "permanent" in run.results["load"].error
    assert run.results["transform"].status == "skipped"
    assert run.results["independent"].status == "success"          # unrelated branches still run


def test_exhausted_retries_fail_with_error_message():
    dag = make_dag()

    @dag.task(retries=2)
    def always() -> None:
        raise TimeoutError("upstream timeout")

    r = dag.run().results["always"]
    assert r.status == "failed" and r.attempts == 3 and "TimeoutError" in r.error


def test_caching_by_fingerprint_params_and_upstream():
    store = StateStore(":memory:")
    calls = {"a": 0, "b": 0}

    def build():
        dag = DAG("t", store=store, sleep=no_sleep)

        @dag.task()
        def a(day: str) -> str:
            calls["a"] += 1
            return f"data-{day}"

        @dag.task(deps=["a"])
        def b(a: str) -> int:
            calls["b"] += 1
            return len(a)
        return dag

    assert build().run({"day": "2025-03-14"}).ok
    run2 = build().run({"day": "2025-03-14"})
    assert {r.status for r in run2.results.values()} == {"cached"} and calls == {"a": 1, "b": 1}
    build().run({"day": "2025-03-15"})                              # new params -> recompute
    assert calls == {"a": 2, "b": 2}
    build().run({"day": "2025-03-14"}, force=True)                  # force ignores cache
    assert calls == {"a": 3, "b": 3}


def test_code_change_invalidates_cache():
    store = StateStore(":memory:")
    d1 = DAG("t", store=store)

    def step() -> int:
        return 1
    d1.task(version="v1")(step)
    d1.run()
    d2 = DAG("t", store=store)
    d2.task(version="v2")(step)
    assert d2.run().results["step"].status == "success"            # version bump -> new fingerprint


def test_history_is_recorded():
    store = StateStore(":memory:")
    dag = DAG("t", store=store)

    def only() -> int:
        return 1
    dag.task()(only)
    dag.run()
    dag.run()
    assert [row[2] for row in store.history("only")] == ["success", "cached"]


def test_example_pipeline_end_to_end(tmp_path: Path):
    store = StateStore(tmp_path / "state.db")
    dag = pipeline.build_dag(store, flaky=True, out_dir=tmp_path / "out")
    dag.sleep = no_sleep
    run = dag.run({"day": "2025-03-14"})
    assert run.ok and run.results["sentiment"].attempts == 3
    assert run.results["validate"].output["duplicates"] == 1
    report = json.loads(Path(run.results["report"].output).read_text())
    assert set(report) <= {"pos", "neg", "neu"} and sum(v["n"] for v in report.values()) == len(run.results["clean"].output)

    dag2 = pipeline.build_dag(store, out_dir=tmp_path / "out")
    run2 = dag2.run({"day": "2025-03-14"})
    statuses = {n: r.status for n, r in run2.results.items()}
    assert statuses == {"extract": "cached", "validate": "cached", "clean": "cached",
                        "features": "cached", "sentiment": "cached", "report": "success"}


def test_cli(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert pipeline.main(["--day", "2025-03-14", "--state", str(tmp_path / "s.db")]) == 0
    out = capsys.readouterr().out
    assert "levels:" in out and "OK" in out
