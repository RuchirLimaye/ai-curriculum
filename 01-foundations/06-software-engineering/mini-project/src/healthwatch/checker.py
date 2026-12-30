"""Core async logic: retries with exponential backoff, bounded concurrency."""

from __future__ import annotations

import asyncio
import logging
import random
import time
from collections.abc import Awaitable, Callable

import httpx

from .models import CheckResult, Settings, Target

log = logging.getLogger(__name__)

Sleep = Callable[[float], Awaitable[None]]
Jitter = Callable[[], float]


async def check_target(
    client: httpx.AsyncClient,
    target: Target,
    *,
    retries: int = 2,
    backoff_s: float = 0.2,
    sleep: Sleep = asyncio.sleep,
    jitter: Jitter = random.random,
) -> CheckResult:
    """Check one target. Retries on network errors, timeouts and unexpected 5xx responses.

    `sleep` and `jitter` are injectable so tests run instantly and deterministically.
    """
    start = time.perf_counter()
    status: int | None = None
    error: str | None = None
    attempts = 0

    for attempt in range(1, retries + 2):
        attempts = attempt
        try:
            resp = await client.get(str(target.url), timeout=target.timeout_s)
        except httpx.TimeoutException:
            status, error = None, "timeout"
        except httpx.TransportError as exc:
            status, error = None, f"{type(exc).__name__}: {exc}"
        else:
            status, error = resp.status_code, None
            if resp.status_code < 500 or resp.status_code == target.expected_status:
                if (
                    status == target.expected_status
                    and target.contains is not None
                    and target.contains not in resp.text
                ):
                    error = f"body does not contain {target.contains!r}"
                break  # a definitive answer: do not retry (4xx are not transient)
            error = f"HTTP {status}"

        if attempt <= retries:
            delay = backoff_s * 2 ** (attempt - 1) + jitter() * backoff_s
            log.debug("%s: attempt %d failed (%s); retrying in %.2fs", target.name, attempt, error, delay)
            await sleep(delay)

    if error is None and status != target.expected_status:
        error = f"expected {target.expected_status}, got {status}"

    return CheckResult(
        name=target.name,
        url=str(target.url),
        ok=error is None,
        status_code=status,
        latency_ms=round((time.perf_counter() - start) * 1000, 1),
        attempts=attempts,
        error=error,
    )


async def run_checks(
    settings: Settings,
    client: httpx.AsyncClient,
    *,
    sleep: Sleep = asyncio.sleep,
    jitter: Jitter = random.random,
) -> list[CheckResult]:
    """Check all targets concurrently (at most `settings.concurrency` at a time), preserving order."""
    semaphore = asyncio.Semaphore(settings.concurrency)

    async def one(target: Target) -> CheckResult:
        async with semaphore:
            return await check_target(
                client,
                target,
                retries=settings.retries,
                backoff_s=settings.backoff_s,
                sleep=sleep,
                jitter=jitter,
            )

    return list(await asyncio.gather(*(one(t) for t in settings.targets)))
