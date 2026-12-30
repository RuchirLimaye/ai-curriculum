# LLM Client & Structured Extraction Mini-Project

**Module:** 03-genai-llm / 01 LLM APIs & Prompting | **Needs:** Python 3.12+ (zero external packages required; optional `pytest`, `pydantic`, `httpx`, `tiktoken` in `requirements.txt`)

## Goal
Build a production-shaped LLM client boundary without needing an API key: enforce token budgets, isolate untrusted user text with escaped delimiters, handle `429`/timeout retries and provider fallback, validate structured JSON with a bounded repair loop, redact secrets/PII from logs, and gate prompt changes with a deterministic eval runner.

## Files
| File | Purpose |
|---|---|
| `llm_client/models.py` | Typed `Message`, `LLMRequest`, `LLMResponse`, `Usage`, `Pricing`, and `LLMError` hierarchy |
| `llm_client/budget.py` | `estimate_tokens` and `trim_history_to_budget` (keeps `system` + newest turn) |
| `llm_client/safety.py` | `build_delimited_user_message` (anti-breakout) and `redact_secrets_and_pii` |
| `llm_client/client.py` | `LLMClient`, `MockTransport`, `RetryPolicy` (`Retry-After` + jittered backoff), fallback routing, redacted cost logs |
| `llm_client/structured.py` | `extract_structured`: fence stripping, `SchemaField` validation, bounded repair loop |
| `llm_client/evals.py` | `EvalCase`, `EvalReport`, `run_eval` for CI regression gates |
| `llm_client/__main__.py` | Runnable CLI demo (`python3 -m llm_client demo`) |
| `tests/test_llm_client.py` | 13 unit tests (normal, malformed, timeout/429, safety/privacy) |

## Run
```bash
cd 03-genai-llm/01-llm-apis-and-prompting/mini-project
python3 -m llm_client demo
python3 -m unittest discover -s tests -v
```

## How it works

```mermaid
flowchart LR
    U[Untrusted input] --> DEL[build_delimited_user_message]
    DEL --> BUD[trim_history_to_budget]
    BUD --> CL[LLMClient.complete]
    CL -->|429/5xx/timeout| RET[RetryPolicy + Fallback]
    CL --> VAL[extract_structured + repair]
    VAL --> LOG[Redacted log_sink]
```

1. **Trust & budget:** `build_delimited_user_message` escapes `</user_input>` inside user text before wrapping it. `trim_history_to_budget` preserves `system` and the newest `user` message while dropping oldest middle turns.
2. **Retries & fallback:** `LLMClient` retries only `retryable=True` errors (`RateLimitError`, `TimeoutError`, `TransientProviderError`), honoring `Retry-After` on `429`, and fails fast on `BadRequestError`.
3. **Structured repair:** `extract_structured` strips markdown fences, validates types/choices/ranges, and feeds exact validation errors back for at most `max_repairs` turns.
4. **Redacted telemetry:** Every success/error log entry passes through `redact_secrets_and_pii` before hitting `log_sink`.

## Extensions
1. Swap `MockTransport` for a real `urllib`/`httpx` OpenAI-compatible transport gated by `OPENAI_API_KEY`.
2. Replace `estimate_tokens` with `tiktoken` when installed, keeping the heuristic as offline fallback.
3. Add a 20-item golden ticket eval JSONL and fail CLI exit code if `pass_rate < 0.95`.
