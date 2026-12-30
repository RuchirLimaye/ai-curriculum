"""Reference solutions for selected worksheet Part B exercises. Run: python solutions_code.py
Needs: pydantic (pip install pydantic). Every claim is asserted at the bottom.
"""
from __future__ import annotations

import asyncio
import cProfile
import functools
import io
import pstats
import random
import re
import time
import unicodedata
from collections.abc import Awaitable, Callable, Coroutine, Iterable, Mapping, Sequence
from typing import Any, Literal, Protocol, TypeVar

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

T = TypeVar("T")
R = TypeVar("R")


# B1 --------------------------------------------------------------------------------------
def top_k(scores: Mapping[str, float], k: int) -> list[tuple[str, float]]:
    """Highest scores first; ties broken alphabetically by key for determinism."""
    if k < 0:
        raise ValueError("k must be >= 0")
    return sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))[:k]


# B2 --------------------------------------------------------------------------------------
class Message(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1)


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    messages: list[Message] = Field(min_length=1)
    temperature: float = Field(1.0, ge=0, le=2)
    max_tokens: int = Field(256, ge=1, le=4096)

    @model_validator(mode="after")
    def last_must_be_user(self) -> ChatRequest:
        if self.messages[-1].role != "user":
            raise ValueError("last message must be from the user")
        return self


# B4 --------------------------------------------------------------------------------------
def slugify(text: str) -> str:
    if not isinstance(text, str):
        raise ValueError("must be str")
    folded = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", folded.lower()).strip("-")


# B5, B6 ----------------------------------------------------------------------------------
def retry(times: int = 3, base: float = 0.1, exceptions: tuple[type[BaseException], ...] = (Exception,),
          sleep: Callable[[float], None] = time.sleep, jitter: Callable[[], float] = random.random):
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*a, **kw):
            for attempt in range(times):
                try:
                    return fn(*a, **kw)
                except exceptions:
                    if attempt == times - 1:
                        raise
                    sleep(base * 2 ** attempt + jitter() * base)
        return wrapper
    return deco


def aretry(times: int = 3, base: float = 0.1, exceptions: tuple[type[BaseException], ...] = (Exception,),
           sleep: Callable[[float], Awaitable[None]] = asyncio.sleep, jitter: Callable[[], float] = random.random):
    def deco(fn):
        @functools.wraps(fn)
        async def wrapper(*a, **kw):
            for attempt in range(times):
                try:
                    return await fn(*a, **kw)
                except exceptions:
                    if attempt == times - 1:
                        raise
                    await sleep(base * 2 ** attempt + jitter() * base)
        return wrapper
    return deco


# B7 --------------------------------------------------------------------------------------
async def map_limited(fn: Callable[[T], Awaitable[R]], items: Iterable[T], limit: int) -> list[R]:
    sem = asyncio.Semaphore(limit)

    async def run(x: T) -> R:
        async with sem:
            return await fn(x)

    return list(await asyncio.gather(*(run(x) for x in items)))


# B8 --------------------------------------------------------------------------------------
async def first_success(coros: Sequence[Coroutine[Any, Any, T]], timeout: float) -> T:
    tasks = [asyncio.ensure_future(c) for c in coros]
    try:
        async with asyncio.timeout(timeout):
            pending = set(tasks)
            while pending:
                done, pending = await asyncio.wait(pending, return_when=asyncio.FIRST_COMPLETED)
                for t in done:
                    if t.exception() is None:
                        return t.result()
            raise RuntimeError("all attempts failed")
    finally:
        for t in tasks:
            t.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)


# B9 --------------------------------------------------------------------------------------
async def pipeline(n_items: int = 50, consumers: int = 3) -> list[int]:
    q: asyncio.Queue[int | None] = asyncio.Queue(maxsize=5)
    out: list[int] = []

    async def producer() -> None:
        for i in range(n_items):
            await q.put(i)                # blocks when the queue is full: back-pressure
        for _ in range(consumers):
            await q.put(None)             # one sentinel per consumer

    async def consumer() -> None:
        while (item := await q.get()) is not None:
            await asyncio.sleep(0)
            out.append(item * item)

    await asyncio.gather(producer(), *(consumer() for _ in range(consumers)))
    return sorted(out)


# B10 -------------------------------------------------------------------------------------
class LLM(Protocol):
    def complete(self, prompt: str) -> str: ...


class Retriever(Protocol):
    def search(self, query: str, k: int) -> list[tuple[str, str]]: ...   # (source_id, text)


def answer(question: str, retriever: Retriever, llm: LLM, k: int = 2) -> str:
    hits = retriever.search(question, k)
    context = "\n".join(f"[{i}] ({src}) {text}" for i, (src, text) in enumerate(hits, 1))
    prompt = f"Answer using only the context. Cite sources like [1].\n\nContext:\n{context}\n\nQuestion: {question}"
    return llm.complete(prompt)


class FakeRetriever:
    def search(self, query: str, k: int) -> list[tuple[str, str]]:
        return [("doc-a", "Paris is the capital of France."), ("doc-b", "Berlin is in Germany.")][:k]


class EchoLLM:
    def __init__(self) -> None:
        self.last_prompt = ""

    def complete(self, prompt: str) -> str:
        self.last_prompt = prompt
        return "Paris [1]"


# B12 -------------------------------------------------------------------------------------
def ttl_cache(ttl: float, clock: Callable[[], float] = time.monotonic):
    def deco(fn):
        store: dict[tuple, tuple[float, Any]] = {}

        @functools.wraps(fn)
        def wrapper(*args):
            now = clock()
            hit = store.get(args)
            if hit and now - hit[0] < ttl:
                return hit[1]
            value = fn(*args)
            store[args] = (now, value)
            return value
        return wrapper
    return deco


# B14 -------------------------------------------------------------------------------------
def has_duplicates_slow(xs: list[int]) -> bool:
    return any(xs[i] == xs[j] for i in range(len(xs)) for j in range(i + 1, len(xs)))


def has_duplicates_fast(xs: list[int]) -> bool:
    return len(set(xs)) != len(xs)


# ------------------------------------------------------------------------------------------
if __name__ == "__main__":
    # B1
    assert top_k({"a": 1, "b": 3, "c": 3}, 2) == [("b", 3), ("c", 3)]
    assert top_k({"a": 1}, 5) == [("a", 1)]

    # B2
    ok = ChatRequest.model_validate({"messages": [{"role": "user", "content": "hi"}], "temperature": "0.5"})
    assert ok.temperature == 0.5
    for bad in (
        {"messages": [{"role": "assistant", "content": "x"}]},
        {"messages": [{"role": "user", "content": ""}]},
        {"messages": [{"role": "user", "content": "x"}], "temperature": 3},
        {"messages": [{"role": "user", "content": "x"}], "extra": 1},
    ):
        try:
            ChatRequest.model_validate(bad)
            raise AssertionError(f"should have failed: {bad}")
        except ValidationError:
            pass

    # B4
    for raw, expected in [("Hello World", "hello-world"), ("A  B", "a-b"), ("Ünï côdé", "uni-code"),
                          ("--x--", "x"), ("", ""), ("a/b\\c", "a-b-c"), ("Rock & Roll!", "rock-roll"), ("2025 Plan", "2025-plan")]:
        assert slugify(raw) == expected, (raw, slugify(raw))
    try:
        slugify(123)  # type: ignore[arg-type]
        raise AssertionError
    except ValueError:
        pass

    # B5
    sleeps: list[float] = []
    calls = {"n": 0}

    @retry(times=4, base=0.1, exceptions=(ConnectionError,), sleep=sleeps.append, jitter=lambda: 0.0)
    def flaky() -> str:
        calls["n"] += 1
        if calls["n"] < 3:
            raise ConnectionError("down")
        return "ok"

    assert flaky() == "ok" and sleeps == [0.1, 0.2]

    @retry(times=3, exceptions=(ConnectionError,), sleep=sleeps.append)
    def bad_input() -> None:
        raise ValueError("not retried")

    try:
        bad_input()
        raise AssertionError
    except ValueError:
        pass

    async def main() -> None:
        # B6
        n = {"c": 0}
        slept: list[float] = []

        async def fake_sleep(d: float) -> None:
            slept.append(d)

        @aretry(times=3, base=0.5, sleep=fake_sleep, jitter=lambda: 0.0)
        async def aflaky() -> int:
            n["c"] += 1
            if n["c"] < 3:
                raise RuntimeError
            return 42

        assert await aflaky() == 42 and slept == [0.5, 1.0]

        # B7
        active = peak = 0

        async def work(x: int) -> int:
            nonlocal active, peak
            active += 1
            peak = max(peak, active)
            await asyncio.sleep(0.005)
            active -= 1
            return x * 2

        res = await map_limited(work, range(20), limit=4)
        assert res == [x * 2 for x in range(20)] and peak == 4

        # B8
        async def slow(v: str, d: float) -> str:
            await asyncio.sleep(d)
            return v

        async def boom() -> str:
            raise RuntimeError("x")

        assert await first_success([slow("slow", 0.3), slow("fast", 0.01), boom()], timeout=1) == "fast"
        try:
            await first_success([slow("a", 1), slow("b", 1)], timeout=0.05)
            raise AssertionError
        except TimeoutError:
            pass

        # B9
        assert await pipeline() == [i * i for i in range(50)]

    asyncio.run(main())

    # B10
    llm = EchoLLM()
    assert answer("Capital of France?", FakeRetriever(), llm) == "Paris [1]"
    assert "[1] (doc-a) Paris is the capital of France." in llm.last_prompt

    # B12
    now = {"t": 0.0}
    hits = {"n": 0}

    @ttl_cache(ttl=10, clock=lambda: now["t"])
    def expensive(x: int) -> int:
        hits["n"] += 1
        return x * x

    assert expensive(3) == 9 and expensive(3) == 9 and hits["n"] == 1
    now["t"] = 11.0
    assert expensive(3) == 9 and hits["n"] == 2          # expired: recomputed without sleeping

    # B14
    data = list(range(3000))
    t0 = time.perf_counter(); slow_r = has_duplicates_slow(data); t_slow = time.perf_counter() - t0
    t0 = time.perf_counter(); fast_r = has_duplicates_fast(data); t_fast = time.perf_counter() - t0
    assert slow_r == fast_r is False and t_fast < t_slow / 100
    prof = cProfile.Profile()
    prof.enable(); has_duplicates_slow(data[:1500]); prof.disable()
    stream = io.StringIO()
    pstats.Stats(prof, stream=stream).sort_stats("cumtime").print_stats(3)
    assert "has_duplicates_slow" in stream.getvalue()

    print("worksheet 08 reference solutions: all asserts passed")
