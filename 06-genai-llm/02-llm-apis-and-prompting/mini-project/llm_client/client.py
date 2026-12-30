from __future__ import annotations

import random
import time
import uuid
from dataclasses import dataclass, field
from typing import Callable, Protocol

from .budget import estimate_tokens
from .models import (
    LLMError,
    LLMRequest,
    LLMResponse,
    Pricing,
    RateLimitError,
    TimeoutError,
    Usage,
)
from .safety import redact_secrets_and_pii


class Transport(Protocol):
    def send(self, request: LLMRequest) -> tuple[str, Usage]:
        """Execute one model call and return (raw_text, usage)."""


@dataclass(frozen=True)
class RetryPolicy:
    max_retries: int = 2
    base_delay_s: float = 0.05
    max_delay_s: float = 1.0
    jitter_s: float = 0.02

    def delay_for(self, attempt: int, error: LLMError) -> float:
        if isinstance(error, RateLimitError) and error.retry_after_s is not None:
            return min(self.max_delay_s, max(0.0, error.retry_after_s))
        exp = min(self.max_delay_s, self.base_delay_s * (2**attempt))
        return exp + random.uniform(0.0, self.jitter_s)


class MockTransport:
    """Deterministic mock transport for offline tests and demos."""

    def __init__(
        self,
        handler: Callable[[LLMRequest], str | Exception] | None = None,
        *,
        latency_s: float = 0.0,
    ) -> None:
        self._handler = handler
        self._latency_s = latency_s
        self.calls: list[LLMRequest] = []

    def send(self, request: LLMRequest) -> tuple[str, Usage]:
        self.calls.append(request)
        if self._latency_s > request.timeout_s:
            raise TimeoutError(
                f"Mock transport latency {self._latency_s}s exceeded timeout {request.timeout_s}s"
            )
        if self._handler is not None:
            result = self._handler(request)
            if isinstance(result, Exception):
                raise result
            text = result
        else:
            last_user = next((m.content for m in reversed(request.messages) if m.role == "user"), "")
            text = f"mock-response: {last_user[:80]}"

        in_tok = sum(estimate_tokens(m.content) for m in request.messages)
        out_tok = estimate_tokens(text)
        return text, Usage(input_tokens=in_tok, output_tokens=out_tok)


@dataclass
class LLMClient:
    primary: Transport
    primary_model: str = "mock-small"
    fallback: Transport | None = None
    fallback_model: str = "mock-fallback"
    retry_policy: RetryPolicy = field(default_factory=RetryPolicy)
    pricing_by_model: dict[str, Pricing] = field(
        default_factory=lambda: {
            "mock-small": Pricing(input_per_1m_usd=0.15, output_per_1m_usd=0.60),
            "mock-fallback": Pricing(input_per_1m_usd=0.50, output_per_1m_usd=1.50),
        }
    )
    sleep_fn: Callable[[float], None] = time.sleep
    log_sink: list[dict[str, object]] = field(default_factory=list)

    def complete(self, request: LLMRequest) -> LLMResponse:
        trace_id = request.trace_id or uuid.uuid4().hex[:12]
        req = LLMRequest(
            messages=request.messages,
            model=request.model or self.primary_model,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            timeout_s=request.timeout_s,
            prompt_version=request.prompt_version,
            trace_id=trace_id,
        )

        try:
            return self._call_with_retries(self.primary, req, used_fallback=False)
        except LLMError as exc:
            if exc.retryable and self.fallback is not None:
                fb_req = LLMRequest(
                    messages=req.messages,
                    model=self.fallback_model,
                    temperature=req.temperature,
                    max_tokens=req.max_tokens,
                    timeout_s=req.timeout_s,
                    prompt_version=req.prompt_version,
                    trace_id=trace_id,
                )
                return self._call_with_retries(self.fallback, fb_req, used_fallback=True)
            raise

    def _call_with_retries(
        self,
        transport: Transport,
        request: LLMRequest,
        *,
        used_fallback: bool,
    ) -> LLMResponse:
        attempts = 0
        last_error: LLMError | None = None
        for attempt in range(self.retry_policy.max_retries + 1):
            attempts = attempt + 1
            start = time.perf_counter()
            try:
                content, usage = transport.send(request)
                latency_ms = (time.perf_counter() - start) * 1000.0
                pricing = self.pricing_by_model.get(
                    request.model, Pricing(input_per_1m_usd=0.0, output_per_1m_usd=0.0)
                )
                cost = pricing.cost_usd(usage)
                self._record_log(request, content, usage, cost, latency_ms, used_fallback, attempts)
                return LLMResponse(
                    content=content,
                    model=request.model,
                    usage=usage,
                    cost_usd=cost,
                    latency_ms=latency_ms,
                    trace_id=request.trace_id,
                    used_fallback=used_fallback,
                    attempts=attempts,
                )
            except LLMError as exc:
                last_error = exc
                if not exc.retryable or attempt >= self.retry_policy.max_retries:
                    self._record_error_log(request, exc, used_fallback, attempts)
                    raise
                self.sleep_fn(self.retry_policy.delay_for(attempt, exc))

        assert last_error is not None
        raise last_error

    def _record_log(
        self,
        request: LLMRequest,
        content: str,
        usage: Usage,
        cost_usd: float,
        latency_ms: float,
        used_fallback: bool,
        attempts: int,
    ) -> None:
        self.log_sink.append(
            {
                "event": "llm_success",
                "trace_id": request.trace_id,
                "model": request.model,
                "prompt_version": request.prompt_version,
                "input_tokens": usage.input_tokens,
                "output_tokens": usage.output_tokens,
                "cost_usd": round(cost_usd, 8),
                "latency_ms": round(latency_ms, 3),
                "used_fallback": used_fallback,
                "attempts": attempts,
                "preview": redact_secrets_and_pii(content[:120]),
            }
        )

    def _record_error_log(
        self,
        request: LLMRequest,
        error: LLMError,
        used_fallback: bool,
        attempts: int,
    ) -> None:
        self.log_sink.append(
            {
                "event": "llm_error",
                "trace_id": request.trace_id,
                "model": request.model,
                "prompt_version": request.prompt_version,
                "error_type": type(error).__name__,
                "error_message": redact_secrets_and_pii(str(error)),
                "used_fallback": used_fallback,
                "attempts": attempts,
            }
        )
