import asyncio
import httpx
import pytest
from async_api import first_success, map_limited, map_partial, retry_async, fetch_many


@pytest.mark.asyncio
async def test_map_limited_respects_limit_and_order():
    active = peak = 0
    async def work(x):
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0.005)
        active -= 1
        return x * 2
    assert await map_limited(work, range(20), 3) == [x * 2 for x in range(20)]
    assert peak <= 3


@pytest.mark.asyncio
async def test_partial_failures_are_explicit():
    async def work(x):
        if x == 2:
            raise ValueError("bad item")
        return x + 1
    result = await map_partial(work, range(4), 2)
    assert [row["ok"] for row in result] == [True, True, False, True]
    assert result[2]["error"].startswith("ValueError:")


@pytest.mark.asyncio
async def test_retry_uses_injected_backoff():
    calls, delays = 0, []
    async def operation():
        nonlocal calls
        calls += 1
        if calls < 3:
            raise httpx.ConnectError("temporary")
        return "ok"
    async def fake_sleep(delay):
        delays.append(delay)
    assert await retry_async(operation, base_s=0.1, jitter=lambda: 0.5,
                             sleep=fake_sleep) == "ok"
    assert calls == 3
    assert delays == pytest.approx([0.15, 0.25])


@pytest.mark.asyncio
async def test_first_success_cancels_loser():
    cancelled = asyncio.Event()
    async def slow():
        try:
            await asyncio.sleep(10)
        finally:
            cancelled.set()
    async def fast():
        await asyncio.sleep(0.001)
        return "winner"
    assert await first_success([slow(), fast()], 1) == "winner"
    assert cancelled.is_set()


@pytest.mark.asyncio
async def test_first_success_all_fail_and_timeout():
    async def fail(msg):
        raise ValueError(msg)
    with pytest.raises(ExceptionGroup):
        await first_success([fail("a"), fail("b")], 1)
    async def slow():
        await asyncio.sleep(10)
    with pytest.raises(TimeoutError):
        await first_success([slow()], 0.001)


def test_fetch_many_uses_mock_transport_and_validates_ids():
    def handler(request):
        assert request.url.host == "catalog.test"
        return httpx.Response(200, json={"path": request.url.path})
    client = httpx.AsyncClient(base_url="https://catalog.test", transport=httpx.MockTransport(handler))
    async def run():
        async with client:
            result = await fetch_many(client, ["a1", "b-2", "bad/id"], limit=2)
        assert [row["ok"] for row in result] == [True, True, False]
        assert result[1]["result"]["path"] == "/items/b-2"
    asyncio.run(run())
