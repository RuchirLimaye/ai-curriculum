# 01 - LLM APIs & Prompting: Solutions

Runnable reference solutions for Part B are in [solutions_code.py](solutions_code.py) (`python3 solutions_code.py`).

## Part A: Concepts
1. **Stateless API:** The server retains no session state between HTTP calls; your app must resend conversation history on every turn, so input tokens (cost and time-to-first-token) grow with conversation length unless windowed or summarized.
2. **Trust boundary:** `system` carries authoritative rules. Concatenating untrusted user/document text into `system` allows prompt injection to override instructions. Keep untrusted text in `user` inside explicit delimiters.
3. **`temperature` vs `top_p`:** `temperature` rescales logits before softmax; `top_p` truncates the tail of the probability distribution. Tuning both simultaneously makes behavior hard to reason about—keep `top_p=1.0` when tuning `temperature`.
4. **Non-determinism at `temperature=0`:** Floating-point non-associativity in GPU kernels, dynamic batching, Mixture-of-Experts routing ties, and silent backend updates.
5. **Reducing output tokens:** (a) Set a tight `max_tokens`, (b) use concise JSON schemas instead of prose, (c) skip Chain-of-Thought for simple extraction/classification, (d) use stop sequences.
6. **Retry vs fail-fast:** Retry `429`, `500/502/503/504`, and network/timeout errors. Fail fast on `400`, `401`, `403`, `404`, `422` (client/auth/schema bugs).
7. **`Retry-After`:** Respecting server-provided wait times avoids hammering an overloaded upstream and extending your rate-limit penalty window.
8. **Streaming vs schema validation:** Streaming improves perceived TTFT for chat UIs, but you cannot validate a complete JSON schema before emitting partial tokens. Buffer/non-stream for structured extraction.
9. **Tool calling contract:** The model only emits a proposed tool name + JSON arguments; your code must check allowlists, permissions, and schemas before executing anything.
10. **Lost-in-the-middle:** Models attend more strongly to the beginning and end of long contexts. Put core rules at the top and repeat key output/citation constraints at the end.
11. **Deterministic evals vs LLM-as-judge:** Deterministic checks (JSON validity, schema, exact/enum match, latency/cost) are fast, cheap, and ideal for CI gates. LLM-as-judge grades open-ended quality but suffers from verbosity bias, position bias, and self-preference bias unless calibrated against human labels.
12. **Telemetry & redaction:** `prompt_version` and `trace_id` let you tie cost/quality regressions to a specific prompt change and request; redacting before logging prevents secrets/PII from persisting in log aggregators.

## Part B: Coding & Math
1. `8192 - 450 - 1000 - 250 = 6,492` tokens remaining.
2. Per request: `(2000 / 1_000_000) * 0.15 + (500 / 1_000_000) * 0.60 = $0.0003 + $0.0003 = $0.0006`. For `10,000` requests: `$6.00`.
3–7. See runnable implementations and `assert` checks in [solutions_code.py](solutions_code.py).

## Part C: Debug these
1. **Retry loop bugs:** (a) catches bare `Exception` (retries `400`/`401`/`ValueError`), (b) no jitter (thundering herd), (c) ignores `Retry-After`, (d) no max backoff/deadline and swallows exception context if loop ends.
2. **Two JSON failures:** (a) prose + markdown code fences break raw `json.loads()`, (b) `confidence: 1.4` violates `0..1`. Strip fences, validate schema, and feed the validation error back in a bounded repair loop (max 1–2 attempts).
3. **System prompt injection:** Putting `{user_input}` directly into `system` puts attacker text at the highest trust level. Move it to `user` inside escaped delimiters.
4. **Cost spike telemetry:** `input_tokens`, `output_tokens`, `attempts` (retry storms or unbounded repair loops), plus `model` (accidental routing to expensive model).
5. **Turn 6 overflow:** Missing token-budget trimming (`trim_history_to_budget`) before sending history.

## Part D: Design
- **Routing:** Small/cheap model (`temperature=0`) first; escalate to larger model only on low confidence or failed schema repair.
- **Reliability:** Explicit timeout (e.g. `5–10s`), max 2–3 retries on `429/5xx` with jittered backoff + `Retry-After`, fallback provider on exhaustion.
- **Privacy:** Redact API keys, bearer tokens, emails, and phones *before* writing logs.
- **CI gate:** Version prompts (`prompt_version`) and run a 50+ item golden ticket eval set on every PR (fail if schema pass rate < 99% or accuracy/cost regresses).

## Part E: Quick quiz
1. ~3.5–4 characters per token.
2. `429 Too Many Requests`.
3. Verbosity bias, position bias (or self-preference bias).
4. `user` (inside explicit delimiters).
5. `Retry-After`.
