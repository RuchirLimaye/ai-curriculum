"""7-Belt Python Dojo katas with an AI/ML engineering theme."""

from __future__ import annotations

import functools
import re
import time
from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Callable, Sequence, TypeVar

F = TypeVar("F", bound=Callable[..., Any])


# ---------------------------------------------------------------------------
# White Belt: Strings & Formatting
# ---------------------------------------------------------------------------
def format_metrics_report(
    model_name: str, accuracy: float, loss: float, epoch: int
) -> str:
    """Return a single-line formatted training metrics report."""
    return (
        f"[{model_name}] Epoch {epoch:03d} | "
        f"loss={loss:.4f} | accuracy={accuracy * 100:.2f}%"
    )


# ---------------------------------------------------------------------------
# Yellow Belt: Collections & Bag-of-Words
# ---------------------------------------------------------------------------
_TOKEN_RE = re.compile(r"[a-z0-9]+")


def bag_of_words(text: str) -> dict[str, int]:
    """Tokenize text into lowercased alphanumeric words and return counts."""
    tokens = _TOKEN_RE.findall(text.lower())
    return dict(Counter(tokens))


def top_k_tokens(bow: dict[str, int], k: int) -> list[tuple[str, int]]:
    """Return top-k (token, count) pairs sorted by count desc, then token asc."""
    if k <= 0:
        return []
    return sorted(bow.items(), key=lambda item: (-item[1], item[0]))[:k]


# ---------------------------------------------------------------------------
# Orange Belt: Functions & **kwargs
# ---------------------------------------------------------------------------
def train(
    model_name: str,
    epochs: int = 10,
    lr: float = 0.01,
    **hparams: Any,
) -> dict[str, Any]:
    """Build a normalized training run configuration from defaults + **kwargs."""
    return {
        "model_name": model_name,
        "epochs": epochs,
        "lr": lr,
        "hparams": dict(hparams),
    }


# ---------------------------------------------------------------------------
# Green Belt: OOP & PyTorch-style Dataset (__len__ / __getitem__)
# ---------------------------------------------------------------------------
class Dataset:
    """Indexable and sliceable in-memory dataset of (sample, label) pairs."""

    def __init__(self, samples: Sequence[Any], labels: Sequence[Any]) -> None:
        if len(samples) != len(labels):
            raise ValueError(
                f"samples ({len(samples)}) and labels ({len(labels)}) must have the same length"
            )
        self._samples = list(samples)
        self._labels = list(labels)

    def __len__(self) -> int:
        return len(self._samples)

    def __getitem__(self, index: int | slice) -> tuple[Any, Any] | Dataset:
        if isinstance(index, slice):
            return Dataset(self._samples[index], self._labels[index])
        return self._samples[index], self._labels[index]

    def __repr__(self) -> str:
        return f"Dataset(n={len(self)})"


# ---------------------------------------------------------------------------
# Blue Belt: Custom Exceptions
# ---------------------------------------------------------------------------
class ShapeMismatchError(ValueError):
    """Raised when tensor/vector dimensions do not match an operation."""

    def __init__(self, expected: tuple[int, ...], actual: tuple[int, ...]) -> None:
        self.expected = expected
        self.actual = actual
        super().__init__(f"Shape mismatch: expected {expected}, got {actual}")


def dot_product(a: Sequence[float], b: Sequence[float]) -> float:
    """Compute dot product of two 1-D sequences, raising ShapeMismatchError on mismatch."""
    if len(a) != len(b):
        raise ShapeMismatchError((len(a),), (len(b),))
    return float(sum(x * y for x, y in zip(a, b)))


# ---------------------------------------------------------------------------
# Brown Belt: Decorators (@timeit & @retry)
# ---------------------------------------------------------------------------
def timeit(fn: F) -> F:
    """Decorator that records elapsed execution seconds on `wrapper.last_elapsed_s`."""

    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        try:
            return fn(*args, **kwargs)
        finally:
            wrapper.last_elapsed_s = time.perf_counter() - start  # type: ignore[attr-defined]

    wrapper.last_elapsed_s = 0.0  # type: ignore[attr-defined]
    return wrapper  # type: ignore[return-value]


def retry(
    n: int = 3,
    exceptions: tuple[type[BaseException], ...] = (Exception,),
) -> Callable[[F], F]:
    """Decorator factory that retries a call up to `n` total attempts."""
    if n < 1:
        raise ValueError("n must be >= 1")

    def decorator(fn: F) -> F:
        @functools.wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exc: BaseException | None = None
            for _ in range(n):
                try:
                    return fn(*args, **kwargs)
                except exceptions as exc:
                    last_exc = exc
            assert last_exc is not None
            raise last_exc

        return wrapper  # type: ignore[return-value]

    return decorator


# ---------------------------------------------------------------------------
# Black Belt: @dataclass & Mutable Default Trap
# ---------------------------------------------------------------------------
@dataclass
class TrainConfig:
    """Training configuration using field(default_factory=list) for safe defaults."""

    model_name: str
    lr: float = 1e-3
    epochs: int = 10
    tags: list[str] = field(default_factory=list)

    def add_tag(self, tag: str) -> None:
        if tag not in self.tags:
            self.tags.append(tag)


def append_metric(value: float, history: list[float] | None = None) -> list[float]:
    """Append a metric value without sharing a mutable default list across calls."""
    if history is None:
        history = []
    history.append(value)
    return history
