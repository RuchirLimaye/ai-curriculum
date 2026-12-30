from __future__ import annotations

import asyncio
import json
from collections import Counter
from pathlib import Path

import httpx
import pytest
from pydantic import ValidationError

from healthwatch.checker import check_target, run_checks
from healthwatch.cli import main
from healthwatch.models import Settings, Target
from healthwatch.report import load_settings, render_json, render_table, summarize

pytestmark = pytest.mark.anyio


async def no_sleep(_: float) -> None:
    return None


def zero_jitter() -> float:
    return 0.0


def make_client(handler) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


def target(**kw) -> Target:
    return Target(name=kw.pop("name", "t"), url=kw.pop("url", "https://svc.test/health"), **kw)


# ---------- models ----------
def test_target_validation():
    with pytest.raises(ValidationError):
        Target(name="", url="https://x.test")
    with pytest.raises(ValidationError):
        Target(name="a", url="not-a-url")
    with pytest.raises(ValidationError):
        Target(name="a", url="https://x.test", timeout_s=0)
    with pytest.raises(ValidationError):
        Target(name="a", url="https://x.test", surprise=1)  # extra fields forbidden


def test_settings_reject_duplicate_names():
    t = {"name": "a", "url": "https://x.test"}
    with pytest.raises(ValidationError, match="duplicate target names"):
        Settings(targets=[t, t])


# ---------- checker ----------
async def test_ok_response():
    async with make_client(lambda r: httpx.Response(200, text="hello")) as c:
        res = await check_target(c, target())
    assert res.ok and res.status_code == 200 and res.attempts == 1 and res.error is None


async def test_unexpected_4xx_is_not_retried():
    calls = Counter()

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(404)

    async with make_client(handler) as c:
        res = await check_target(c, target(), retries=3, sleep=no_sleep)
    assert not res.ok and calls["n"] == 1 and res.error == "expected 200, got 404"


async def test_expected_non_200_status_is_ok():
    async with make_client(lambda r: httpx.Response(404)) as c:
        res = await check_target(c, target(expected_status=404))
    assert res.ok


async def test_5xx_is_retried_then_recovers():
    calls = Counter()

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        return httpx.Response(503 if calls["n"] < 3 else 200)

    sleeps: list[float] = []

    async def record_sleep(d: float) -> None:
        sleeps.append(d)

    async with make_client(handler) as c:
        res = await check_target(c, target(), retries=3, backoff_s=0.1, sleep=record_sleep, jitter=zero_jitter)
    assert res.ok and res.attempts == 3
    assert sleeps == pytest.approx([0.1, 0.2])  # exponential backoff: 0.1 * 2^0, 0.1 * 2^1


async def test_gives_up_after_retries_and_reports_error():
    async with make_client(lambda r: httpx.Response(500)) as c:
        res = await check_target(c, target(), retries=2, sleep=no_sleep)
    assert not res.ok and res.attempts == 3 and res.error == "HTTP 500"


async def test_timeout_and_connection_errors():
    def timeout(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("slow", request=request)

    def refused(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    async with make_client(timeout) as c:
        res = await check_target(c, target(), retries=1, sleep=no_sleep)
    assert not res.ok and res.error == "timeout" and res.status_code is None and res.attempts == 2

    async with make_client(refused) as c:
        res = await check_target(c, target(), retries=0)
    assert not res.ok and res.error.startswith("ConnectError")


async def test_body_must_contain_text():
    async with make_client(lambda r: httpx.Response(200, text="all systems nominal")) as c:
        good = await check_target(c, target(contains="nominal"))
        bad = await check_target(c, target(contains="degraded"))
    assert good.ok
    assert not bad.ok and "degraded" in (bad.error or "")


async def test_concurrency_is_bounded_and_order_preserved():
    active = 0
    peak = 0

    async def handler_async() -> None:
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0.02)
        active -= 1

    class SlowTransport(httpx.AsyncBaseTransport):
        async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
            await handler_async()
            return httpx.Response(200, text=request.url.path)

    settings = Settings(
        concurrency=3,
        targets=[{"name": f"t{i}", "url": f"https://svc.test/{i}"} for i in range(12)],
    )
    async with httpx.AsyncClient(transport=SlowTransport()) as c:
        results = await run_checks(settings, c, sleep=no_sleep)
    assert peak == 3
    assert [r.name for r in results] == [f"t{i}" for i in range(12)]
    assert all(r.ok for r in results)


# ---------- report ----------
def test_summary_and_rendering():
    from healthwatch.models import CheckResult

    results = [
        CheckResult(name="a", url="https://a.test/", ok=True, status_code=200, latency_ms=10.0, attempts=1),
        CheckResult(
            name="b", url="https://b.test/", ok=False, status_code=500, latency_ms=30.0, attempts=3, error="HTTP 500"
        ),
    ]
    s = summarize(results)
    assert (s["total"], s["ok"], s["failed"]) == (2, 1, 1)
    assert "FAIL" in render_table(results) and "1/2 healthy" in render_table(results)
    assert json.loads(render_json(results))["summary"]["failed"] == 1
    assert summarize([])["total"] == 0


# ---------- cli ----------
def write_config(tmp_path: Path, body: str) -> Path:
    p = tmp_path / "targets.toml"
    p.write_text(body)
    return p


CONFIG_OK = """
retries = 0
[[targets]]
name = "api"
url = "https://api.test/health"
[[targets]]
name = "web"
url = "https://web.test/"
"""


def test_cli_exit_codes(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    cfg = write_config(tmp_path, CONFIG_OK)
    healthy = httpx.MockTransport(lambda r: httpx.Response(200))
    assert main([str(cfg)], transport=healthy) == 0
    assert "2/2 healthy" in capsys.readouterr().out

    one_bad = httpx.MockTransport(lambda r: httpx.Response(200 if r.url.host == "api.test" else 502))
    assert main([str(cfg), "--json"], transport=one_bad) == 1
    payload = json.loads(capsys.readouterr().out)
    summary = payload["summary"]
    assert (summary["total"], summary["ok"], summary["failed"]) == (2, 1, 1)


def test_cli_config_errors_return_2(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    assert main([str(tmp_path / "missing.toml")]) == 2
    assert "cannot read config" in capsys.readouterr().err
    assert main([str(write_config(tmp_path, "not [valid"))]) == 2
    assert "invalid TOML" in capsys.readouterr().err
    assert main([str(write_config(tmp_path, "[[targets]]\nname='a'\nurl='nope'"))]) == 2
    assert "invalid configuration" in capsys.readouterr().err


def test_load_settings_example_file():
    example = Path(__file__).parent.parent / "targets.example.toml"
    s = load_settings(example)
    assert len(s.targets) == 4 and s.targets[2].expected_status == 404
