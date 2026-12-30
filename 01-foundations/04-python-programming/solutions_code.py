"""Reference solutions for worksheet Part C (run: python3 solutions_code.py).

Try the exercises yourself first. Each function has a small assert-based check at the bottom.
"""
from __future__ import annotations

import csv
import functools
import logging
import re
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any, Iterable, Iterator

log = logging.getLogger(__name__)


# 1
def fizzbuzz(n: int) -> list[str]:
    out = []
    for i in range(1, n + 1):
        out.append("FizzBuzz" if i % 15 == 0 else "Fizz" if i % 3 == 0 else "Buzz" if i % 5 == 0 else str(i))
    return out


# 2
def is_palindrome(s: str) -> bool:
    cleaned = [c.lower() for c in s if c.isalnum()]
    return cleaned == cleaned[::-1]


# 3
def word_freq(text: str, top: int = 5) -> list[tuple[str, int]]:
    words = re.findall(r"[a-z']+", text.lower())
    return Counter(words).most_common(top)


# 4
def flatten(nested: Iterable[Any]) -> list[Any]:
    out: list[Any] = []
    for item in nested:
        if isinstance(item, (list, tuple)):
            out.extend(flatten(item))
        else:
            out.append(item)
    return out


# 5
def two_sum(nums: list[int], target: int) -> tuple[int, int] | None:
    seen: dict[int, int] = {}
    for i, n in enumerate(nums):
        if target - n in seen:
            return seen[target - n], i
        seen[n] = i
    return None


# 6
def chunk(items: list[Any], size: int) -> Iterator[list[Any]]:
    if size <= 0:
        raise ValueError("size must be positive")
    for i in range(0, len(items), size):
        yield items[i:i + size]


# 7
def read_csv_sum(path: str, column: str) -> tuple[float, int]:
    total, bad = 0.0, 0
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                total += float(row[column])
            except (ValueError, KeyError, TypeError):
                bad += 1
    return total, bad


# 8
def merge_dicts(a: dict, b: dict) -> dict:
    out = dict(a)
    for k, v in b.items():
        if k in out and isinstance(out[k], dict) and isinstance(v, dict):
            out[k] = merge_dicts(out[k], v)
        else:
            out[k] = v
    return out


# 9
class EmptyStackError(Exception):
    pass


class Stack:
    def __init__(self) -> None:
        self._items: list[Any] = []

    def push(self, item: Any) -> None:
        self._items.append(item)

    def pop(self) -> Any:
        if not self._items:
            raise EmptyStackError("pop from empty stack")
        return self._items.pop()

    def peek(self) -> Any:
        if not self._items:
            raise EmptyStackError("peek at empty stack")
        return self._items[-1]

    def __len__(self) -> int:
        return len(self._items)

    def __bool__(self) -> bool:
        return bool(self._items)


# 10
def timed(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            log.info("%s took %.4fs", fn.__name__, time.perf_counter() - start)
    return wrapper


def retry(times: int = 3, delay: float = 0.0, exceptions: tuple[type[BaseException], ...] = (Exception,)):
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return fn(*args, **kwargs)
                except exceptions:
                    if attempt == times:
                        raise
                    time.sleep(delay * attempt)
        return wrapper
    return decorator


# 11
from dataclasses import dataclass as _dc


@_dc(order=True)
class Temperature:
    celsius: float

    @property
    def fahrenheit(self) -> float:
        return self.celsius * 9 / 5 + 32


# 12
LOG_RE = re.compile(r'^(?P<ip>\S+) \S+ \S+ \[(?P<ts>[^\]]+)\] "(?P<method>\S+) (?P<path>\S+) [^"]*" (?P<status>\d{3}) ')


@dataclass
class LogLine:
    ip: str
    ts: str
    method: str
    path: str
    status: int


def parse_log_line(line: str) -> LogLine | None:
    m = LOG_RE.match(line)
    if not m:
        return None
    d = m.groupdict()
    return LogLine(d["ip"], d["ts"], d["method"], d["path"], int(d["status"]))


# 13
def group_anagrams(words: list[str]) -> list[list[str]]:
    groups: dict[str, list[str]] = defaultdict(list)
    for w in words:
        groups["".join(sorted(w.lower()))].append(w)
    return list(groups.values())


# 14
def binary_search(xs: list[int], target: int) -> tuple[int, int]:
    """Return (index or -1, steps)."""
    lo, hi, steps = 0, len(xs) - 1, 0
    while lo <= hi:
        steps += 1
        mid = (lo + hi) // 2
        if xs[mid] == target:
            return mid, steps
        if xs[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1, steps


# 15
class FetchError(Exception):
    pass


def fetch_json(url: str, timeout: float = 10.0) -> Any:
    import httpx  # imported lazily so the rest of this file runs without it

    try:
        r = httpx.get(url, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except httpx.HTTPStatusError as e:
        raise FetchError(f"{url} returned {e.response.status_code}") from e
    except (httpx.TransportError, ValueError) as e:
        raise FetchError(f"could not fetch {url}: {e}") from e


if __name__ == "__main__":
    import os
    import tempfile

    assert fizzbuzz(15)[-1] == "FizzBuzz" and fizzbuzz(5) == ["1", "2", "Fizz", "4", "Buzz"]
    assert is_palindrome("A man, a plan, a canal: Panama") and not is_palindrome("hello")
    assert word_freq("the cat the dog The end", 1) == [("the", 3)]
    assert flatten([1, [2, [3, (4, 5)]], 6]) == [1, 2, 3, 4, 5, 6]
    assert two_sum([2, 7, 11, 15], 9) == (0, 1) and two_sum([1, 2], 99) is None
    assert list(chunk([1, 2, 3, 4, 5], 2)) == [[1, 2], [3, 4], [5]]
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, newline="") as tmp:
        tmp.write("a,b\n1,2\n3,x\n5,6\n")
    assert read_csv_sum(tmp.name, "b") == (8.0, 1)
    os.unlink(tmp.name)
    assert merge_dicts({"a": {"x": 1, "y": 2}, "b": 1}, {"a": {"y": 3}, "c": 4}) == {"a": {"x": 1, "y": 3}, "b": 1, "c": 4}
    s = Stack()
    assert not s
    s.push(1); s.push(2)
    assert len(s) == 2 and s.peek() == 2 and s.pop() == 2 and bool(s)
    s.pop()
    try:
        s.pop()
        raise AssertionError("expected EmptyStackError")
    except EmptyStackError:
        pass

    calls = {"n": 0}

    @retry(times=3)
    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise RuntimeError("boom")
        return "ok"

    assert flaky() == "ok" and calls["n"] == 3

    @timed
    def quick(): return 1
    assert quick() == 1 and quick.__name__ == "quick"

    assert Temperature(100).fahrenheit == 212 and Temperature(5) < Temperature(10)
    line = '10.0.0.1 - - [15/Jan/2025:10:00:01 +0000] "GET /api/items HTTP/1.1" 200 512 "-" "curl/8.0" 0.120'
    assert parse_log_line(line) == LogLine("10.0.0.1", "15/Jan/2025:10:00:01 +0000", "GET", "/api/items", 200)
    assert parse_log_line("garbage") is None
    assert sorted(sorted(g) for g in group_anagrams(["listen", "silent", "enlist", "google", "gogole", "cat"])) == [["cat"], ["enlist", "listen", "silent"], ["gogole", "google"]]
    xs = list(range(0, 1_000_000, 2))
    idx, steps = binary_search(xs, 777_776)
    assert xs[idx] == 777_776 and steps <= 20
    assert binary_search(xs, 3)[0] == -1
    print("all reference solutions pass")
