from __future__ import annotations

from dataclasses import dataclass, field


class OverloadedError(RuntimeError):
    """Raised when active + queued requests exceed gateway admission limit (HTTP 429)."""


class RequestCancelledError(RuntimeError):
    """Raised when client disconnects before/during generation."""


def estimate_vram_gb(
    params_b: float,
    bytes_per_param: float,
    *,
    active_seqs: int = 1,
    kv_gb_per_seq: float = 0.25,
    overhead_ratio: float = 0.15,
) -> float:
    weights_gb = params_b * bytes_per_param
    kv_gb = max(0, active_seqs) * kv_gb_per_seq
    return (weights_gb + kv_gb) * (1.0 + overhead_ratio)


@dataclass(frozen=True)
class ServingResult:
    backend: str
    output_tokens: int
    ttft_ms: float
    tpot_ms: float
    e2e_ms: float
    escalated: bool


@dataclass
class ServingGateway:
    max_pending: int = 4
    small_healthy: bool = True
    large_healthy: bool = True
    active_requests: int = 0
    metrics_log: list[ServingResult] = field(default_factory=list)

    def handle_request(
        self,
        prompt: str,
        *,
        max_tokens: int = 64,
        complexity: float = 0.2,
        cancelled: bool = False,
        small_confidence: float = 0.9,
    ) -> ServingResult:
        if not prompt.strip():
            raise ValueError("Prompt must be non-empty")
        if self.active_requests >= self.max_pending:
            raise OverloadedError("Gateway queue full; retry after 1s")

        self.active_requests += 1
        try:
            if cancelled:
                raise RequestCancelledError("Client disconnected; aborted generation")

            escalated = False
            if complexity >= 0.7 or small_confidence < 0.6:
                escalated = True
                backend = "vllm-large" if self.large_healthy else "hosted-fallback"
            elif self.small_healthy:
                backend = "vllm-small"
            elif self.large_healthy:
                escalated = True
                backend = "vllm-large"
            else:
                backend = "hosted-fallback"

            ttft_ms = 120.0 if backend == "vllm-small" else (280.0 if backend == "vllm-large" else 420.0)
            tpot_ms = 12.0 if backend == "vllm-small" else (25.0 if backend == "vllm-large" else 30.0)
            out_tokens = min(max_tokens, max(8, len(prompt.split()) * 2))
            e2e_ms = ttft_ms + max(0, out_tokens - 1) * tpot_ms

            res = ServingResult(
                backend=backend,
                output_tokens=out_tokens,
                ttft_ms=ttft_ms,
                tpot_ms=tpot_ms,
                e2e_ms=e2e_ms,
                escalated=escalated,
            )
            self.metrics_log.append(res)
            return res
        finally:
            self.active_requests -= 1
