# 01 - LLM APIs & Prompting: Cheatsheet

## Message roles & trust boundaries
- `system`: trusted instructions, schema, refusal rules (never interpolate raw user input here).
- `user`: untrusted input; wrap external text in delimiters (`<document>...</document>`) and escape closing tags.
- `assistant`: model turns / few-shot examples.
- `tool`: external tool output (treat as untrusted data).

## Token budgeting
```python
available_for_context = model_limit - system_tokens - max_tokens - safety_margin
```
Rule of thumb when offline: `tokens ≈ ceil(len(text) / 3.5)` (or `tiktoken` for exact OpenAI counts).

## Sampling defaults
| Use case | `temperature` | `max_tokens` | Notes |
|---|---:|---|---|
| Structured extraction / RAG | `0.0` | Task cap (e.g. 512) | Deterministic, easy to test |
| Classification / routing | `0.0` | Small (e.g. 32–64) | Pair with enum/JSON schema |
| Brainstorming / drafting | `0.7` | Higher cap | Keep `top_p=1.0` |

## Retry & fallback policy
- **Retryable:** `429` (honor `Retry-After`), `500`, `502`, `503`, `504`, `TimeoutError`, transient connection errors.
- **Non-retryable:** `400`, `401`, `403`, `404`, `422` (fail fast).
- **Backoff:** `delay = min(max_delay, base * 2**attempt) + jitter`.
- **Fallback:** After primary exhausts retries, route to secondary model/provider.

## Structured output + repair loop
1. Request JSON matching an explicit schema.
2. Parse JSON (strip markdown code fences if needed) and validate types/constraints.
3. On failure, send *only* the parse/validation error + previous invalid output back for 1–2 repair attempts.
4. Raise a typed `ValidationError` if still invalid after `max_repairs`.

## Cost & privacy checklist
- Log `model`, `prompt_version`, `input_tokens`, `output_tokens`, `cost_usd`, `latency_ms`, `trace_id`.
- Redact API keys (`sk-...`), emails, phones, and bearer tokens **before** writing logs.
- Always set `timeout` and `max_tokens` on every call.
