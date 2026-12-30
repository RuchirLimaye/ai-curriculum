from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

Role = Literal["system", "user", "assistant", "tool"]


@dataclass(frozen=True)
class Message:
    role: Role
    content: str


@dataclass(frozen=True)
class Pricing:
    input_per_1m_usd: float
    output_per_1m_usd: float

    def cost_usd(self, usage: Usage) -> float:
        return (
            (usage.input_tokens / 1_000_000.0) * self.input_per_1m_usd
            + (usage.output_tokens / 1_000_000.0) * self.output_per_1m_usd
        )


@dataclass(frozen=True)
class Usage:
    input_tokens: int
    output_tokens: int

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


@dataclass(frozen=True)
class LLMRequest:
    messages: tuple[Message, ...]
    model: str
    temperature: float = 0.0
    max_tokens: int = 512
    timeout_s: float = 10.0
    prompt_version: str = "v1"
    trace_id: str = ""


@dataclass(frozen=True)
class LLMResponse:
    content: str
    model: str
    usage: Usage
    cost_usd: float
    latency_ms: float
    trace_id: str = ""
    used_fallback: bool = False
    attempts: int = 1
    metadata: dict[str, str] = field(default_factory=dict)


class LLMError(Exception):
    """Base error for LLM client failures."""

    retryable: bool = False


class BadRequestError(LLMError):
    """Non-retryable 4xx error (e.g. invalid schema, auth failure)."""

    retryable = False


class RateLimitError(LLMError):
    """429 error; carries optional Retry-After in seconds."""

    retryable = True

    def __init__(self, message: str = "rate limited", retry_after_s: float | None = None):
        super().__init__(message)
        self.retry_after_s = retry_after_s


class TransientProviderError(LLMError):
    """5xx or transient network failure."""

    retryable = True


class TimeoutError(LLMError):  # noqa: A001 - intentional domain error
    """Request exceeded timeout budget."""

    retryable = True


class ValidationError(LLMError):
    """Structured output failed schema validation after repairs."""

    retryable = False
