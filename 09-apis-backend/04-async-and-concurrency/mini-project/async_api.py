"""Async orchestration helpers for bounded fan-out and upstream races."""
from __future__ import annotations

import asyncio
import random
from collections.abc import Awaitable, Callable, Coroutine, Iterable
from typing import Any, TypeVar

import httpx

T = TypeVar("T")
R = TypeVar("R")


async def retry_async(
    fn: Callable[[], Awaitable[T]], *, attempts: int = 3, base_s: float = 0.1,
    cap_s: float = 2.0, sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    jitter: Callable[[], float] = random.random,
    retry_on: tuple[type[BaseException], ...] = (httpx.TimeoutException, httpx.TransportError),
) -> T:
    if attempts < 1:
        raise ValueError("attempts must be >= 1")
    for n in range(attempts):
        try:
            return await fn()
        except retry_on:
            if n == attempts - 1:
                raise
            await sleep(min(cap_s, base_s * 2**n) + jitter() * base_s)
    raise AssertionError("unreachable")


async def map_limited(fn: Callable[[T], Awaitable[R]], items: Iterable[T], limit: int) -> list[R]:
    if limit < 1:
        raise ValueError("limit must be >= 1")
    sem = asyncio.Semaphore(limit)

    async def one(item: T) -> R:
        async with sem:
            return await fn(item)

    return list(await asyncio.gather(*(one(item) for item in items)))


async def map_partial(fn: Callable[[T], Awaitable[R]], items: Iterable[T], limit: int) -> list[dict[str, Any]]:
    async def wrapped(item: T) -> dict[str, Any]:
        try:
            return {"input": item, "ok": True, "result": await fn(item), "error": None}
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            return {"input": item, "ok": False, "result": None,
                    "error": f"{type(exc).__name__}: {exc}"}

    return await map_limited(wrapped, items, limit)


async def first_success(coros: Iterable[Coroutine[Any, Any, T]], timeout_s: float) -> T:
    tasks = [asyncio.create_task(coro) for coro in coros]
    try:
        async with asyncio.timeout(timeout_s):
            pending = set(tasks)
            errors: list[Exception] = []
            while pending:
                done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)
                for task in done:
                    try:
                        return task.result()
                    except asyncio.CancelledError:
                        raise
                    except Exception as exc:
                        errors.append(exc)
            raise ExceptionGroup("all upstreams failed", errors)
    finally:
        for task in tasks:
            if not task.done():
                task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)


async def fetch_many(
    client: httpx.AsyncClient, item_ids: list[str], limit: int = 10,
    per_item_timeout_s: float = 2.0,
) -> list[dict[str, Any]]:
    """Fetch constrained IDs from a preconfigured, allowlisted client base URL."""
    async def fetch(item_id: str) -> dict[str, Any]:
        if not item_id.replace("-", "").isalnum():
            raise ValueError("invalid item id")
        response = await client.get(f"/items/{item_id}", timeout=per_item_timeout_s)
        response.raise_for_status()
        return response.json()

    return await map_partial(fetch, item_ids, limit)
