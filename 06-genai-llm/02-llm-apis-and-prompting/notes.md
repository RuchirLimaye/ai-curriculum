# 01 - LLM Fundamentals, APIs & Prompting

> **Prerequisites:** [01-foundations](../../01-foundations/README.md) (Python, typing, pytest/unittest), [06-apis-backend](../../09-apis-backend/README.md) (HTTP, JSON, async, retries, timeouts).  
> **Companion assets:** [Cheatsheet](cheatsheet.md) · [Worksheet](worksheet.md) · [Solutions](solutions.md) · [Mini-project](mini-project/README.md)

## Learning outcomes
After this chapter and its mini-project, you should be able to:
1. Build a typed LLM client with explicit timeouts, bounded retries (429/5xx), provider fallbacks, and per-call cost accounting.
2. Budget tokens across system instructions, conversation history, retrieved/user context, and `max_tokens` output.
3. Extract validated structured JSON from messy text using schemas and a bounded repair loop.
4. Construct prompts with clear trust boundaries (separating trusted instructions from untrusted user/document text) and avoid leaking secrets or PII into logs.
5. Design a deterministic evaluation set + CI gate before changing prompts or models, and explain how this layer prepares you for [04-rag](../../07-rag/02-rag-pipeline/notes.md).

---

## 1. LLM APIs [Must]

An LLM API is a stateless HTTP service (usually `POST /v1/chat/completions` or `/v1/responses`) that takes a list of role-tagged **messages** plus generation parameters and returns generated tokens, a stop reason, and token usage counts.

### Messages and roles
| Role | Trust level | Purpose |
|---|---|---|
| `system` / `developer` | **Trusted** | Task rules, persona, output schema, refusal/safety constraints |
| `user` | **Untrusted** | User query, uploaded/retrieved text (must be delimited) |
| `assistant` | Model output | Prior turns or few-shot assistant examples |
| `tool` | **Untrusted / External** | Output returned from a tool call; treat external data as untrusted |

Because the API is stateless, **multi-turn state** lives in your application (or DB): each turn resends the relevant history, which means cost and latency grow with conversation length unless you window or summarize history.

### Token counting & context-window budgeting
LLMs operate on **tokens** (subword pieces, roughly ~4 characters or ~0.75 English words per token on average), not characters.
- **Context window** = `input_tokens + output_tokens` (the model's hard ceiling).
- **Budgeting rule:** Always reserve `max_tokens` for the answer *before* filling the rest of the window with history or context:
  $$\text{available\_context} = \text{model\_limit} - \text{system\_tokens} - \text{max\_tokens} - \text{safety\_margin}$$
- Use a model-matched tokenizer (e.g., `tiktoken` for OpenAI-family models) or a conservative character-to-token heuristic (`ceil(len(text) / 3.5)`) when offline/model-agnostic.

### Sampling & decoding parameters
| Parameter | Effect | Typical default |
|---|---|---|
| `temperature` | Scales logit randomness (`0` = near-deterministic, `>1` = creative/noisy) | `0.0–0.2` for extraction/RAG; `0.7` for creative |
| `top_p` | Nucleus sampling: keep smallest token set with cumulative probability $\ge p$ | `1.0` (avoid tuning both `temperature` and `top_p` aggressively at once) |
| `max_tokens` | Hard cap on generated output tokens; protects latency and cost | Set explicitly per endpoint |
| `stop` | Stop sequences that halt generation early | `[]` or custom delimiters |
| `seed` | Best-effort reproducibility for testing/evals | Fixed integer in evals |
| `logprobs` | Token log-probabilities (useful for confidence/classification calibration) | `false` |

### Streaming (SSE)
- Streaming (`stream=True`) sends Server-Sent Events (`data: {...}\n\n`) token-by-token, cutting **Time to First Token (TTFT)** dramatically for UIs.
- Trade-off: you cannot easily validate a full JSON schema *before* streaming partial tokens to a user, so use non-streaming (or buffered) calls for structured extraction/tool calls.

### Structured output & tool boundaries
- **Structured output:** Enforce JSON Schema / Pydantic validation on model outputs rather than trusting regexes on prose. When a provider supports native JSON-schema constrained decoding, use it; always still validate server-side and keep a **bounded repair loop** (e.g., max 1–2 retries feeding the validation error back to the model).
- **Tool calling:** The model *proposes* a tool name and JSON arguments; **your application** validates the schema, checks authorization/allowlists, executes the tool, and returns a `tool` message. Never execute unvalidated model arguments (e.g., raw SQL or shell).

### Reliability, cost & gateways
- **Errors & retries:** Retry only transient errors (`429 Rate Limit`, `500/502/503/504`, network timeouts) with **exponential backoff + jitter** and honor `Retry-After` headers. Never retry `400 Bad Request` or `401 Unauthorized`.
- **Timeouts & fallbacks:** Set explicit connect + read timeouts. If the primary provider/model fails or times out after bounded retries, fail over to a secondary model/provider or return a graceful degraded response.
- **Idempotency:** Attach a client request ID (`Idempotency-Key` / trace ID) to logs and retries so duplicate attempts are observable and don't double-bill downstream side effects.
- **Cost controls:** Output tokens typically cost 3–5× more than input tokens. Control spend via:
  - Prompt caching (keep static system instructions & schemas at the top of the prompt).
  - Model routing (cheap/small model first; escalate only on low confidence or hard tasks).
  - Batch APIs for offline/async workloads (often ~50% cheaper).
  - Semantic/exact response caching (see [02-data/02-nosql-and-caching](../../05-data-engineering/02-nosql-and-caching/notes.md)).
- **Gateways:** Tools like LiteLLM or Portkey provide a unified OpenAI-compatible interface, fallback routing, and per-key budgets across providers.

```mermaid
flowchart LR
    APP[App / Service] --> PB[Prompt Builder<br/>delimiters + token budget]
    PB --> CL[LLM Client<br/>timeout + retry + fallback]
    CL -->|primary| P1[Provider A]
    CL -->|on 429/5xx/timeout| P2[Fallback Provider B]
    CL --> VAL[Schema Validator<br/>+ bounded repair]
    VAL --> LOG[Structured Log<br/>redacted + cost + trace_id]
```

---

## 2. Model landscape [Should]

| Kind | Examples | Notes |
|---|---|---|
| Frontier hosted | GPT, Claude, Gemini | Best general quality; check data-retention / zero-data-retention terms |
| Open weights | Llama, Qwen, Mistral, Gemma, DeepSeek, Phi | Self-host with vLLM/Ollama; full data control |
| Small / edge | Phi, Gemma-small, Qwen-small | Low latency/cost, great for routing/classification |
| Embedding | OpenAI, Cohere, BGE, E5, GTE | Dense vector representations (covered in [04-rag](../../07-rag/03-vector-databases/notes.md)) |
| Reasoning | o-series, Claude thinking, DeepSeek-R1 | Higher latency & cost; best for multi-step logic/coding |
| Multimodal | GPT-4o, Gemini, Qwen-VL, LLaVA | Image + text inputs (covered in [05-vision](../../08-computer-vision/08-ocr-and-document-vision/notes.md)) |

Know licences (Apache-2.0, MIT, Llama community licence, etc.) and the three-way trade-off between **quality, latency, and cost per 1M tokens**.

---

## 3. Prompt & context engineering [Must]

- **Anatomy of a reliable prompt:**
  1. **Role & objective** (what the model is doing)
  2. **Constraints & refusal rule** (e.g., *"If the answer is not in the provided context, say 'I don't know'"*)
  3. **Output format / schema** (exact JSON fields or Markdown structure)
  4. **Few-shot examples** (2–5 diverse examples covering edge cases)
  5. **Untrusted input inside explicit delimiters** (e.g., `<document>...</document>` or JSON-escaped payloads)
- **Reasoning patterns:**
  - *Few-shot:* Best ROI for formatting and classification consistency.
  - *Chain-of-Thought (CoT):* Helpful for multi-step reasoning, but adds latency/output tokens; skip for simple extraction or when using a reasoning model that already thinks internally.
  - *Self-consistency / ReAct / Plan-and-Execute:* Useful for complex tasks and agents (see [04-agents-and-mcp](../05-agents-and-mcp/notes.md)).
- **Context engineering:** Place key instructions at the **beginning and end** (models exhibit primacy/recency bias and can lose details in the middle of long contexts). Compress or summarize stale turns before truncating.
- **Prompt versioning:** Store prompt templates in version control (or a registry like Langfuse) with a `prompt_version` tag logged on every request so regressions can be traced.
- **Prompt injection defence:** Never concatenate untrusted user text or document chunks directly into the `system` prompt. Isolate untrusted text in `user` messages with clear delimiters and validate outputs/tool calls independently (see [08-security-governance](../../11-security-governance/04-llm-security/notes.md)).
- **Automatic optimisation (Nice):** Tools like DSPy or TextGrad can tune prompts/few-shots against an eval metric once you have a golden dataset.

---

## 4. Privacy & safety boundaries [Must]
- **Never log raw secrets or unredacted PII** (API keys, emails, phone numbers, tokens) in prompt/response telemetry. Redact before logging.
- **No secrets in prompts or source code:** Load API keys from environment variables or a secret manager.
- **Untrusted inputs:** Strip/escape delimiter collisions (e.g., if you wrap user input in `<user_input>...</user_input>`, neutralize literal `</user_input>` tags inside the input).

---

## 5. Evaluation of LLM apps [Must]

```mermaid
flowchart LR
    G[Golden dataset<br/>inputs + expected] --> R[Run app]
    R --> M1[Deterministic checks<br/>schema, regex, exact]
    R --> M2[LLM-as-judge<br/>rubric scoring]
    R --> M3[Human review sample]
    M1 --> D[Dashboard / CI gate]
    M2 --> D
    M3 --> D
    D --> I[Iterate prompt / model / retrieval]
    I --> R
```

1. **Deterministic checks first:** JSON validity, Pydantic schema pass rate, exact/enum match, forbidden-phrase checks, latency/cost budgets. Fast, cheap, and ideal for CI gates.
2. **LLM-as-judge second:** Rubric-based grading for open-ended quality. Watch out for **verbosity bias**, **position bias** (A vs B), and **self-preference bias**; calibrate judge prompts against a human-labeled sample.
3. **Tools:** `promptfoo`, DeepEval, RAGAS, LangSmith, Langfuse, Phoenix, `lm-eval-harness`.

---

## 6. Common failure modes

| Failure mode | Symptom | Primary mitigation |
|---|---|---|
| Hallucination | Confident fabricated facts | Ground in context + explicit "I don't know" instruction + citations |
| Format drift | Extra prose around JSON or wrong keys | Schema validation + bounded repair loop + `temperature=0` |
| Lost-in-the-middle | Model ignores facts in mid-context | Keep context concise; put critical rules at start/end |
| Prompt injection | Untrusted text overrides instructions | System/user separation, delimiters, output/tool validation |
| Cost blow-up | Unbounded retries or huge context | `max_tokens`, token budgeting, bounded retries, model routing |
| Latency spike / hang | Slow upstream stalls API worker | Strict connect/read timeouts, fallback provider, streaming |

---

## 7. How this prepares you for RAG ([04-rag](../../07-rag/02-rag-pipeline/notes.md))
In RAG, the LLM call is only the final stage—and it fails if the client and prompt layer are fragile:
- Your **token budgeter** decides how many retrieved chunks from [DMP5](../../05-data-engineering/05-document-processing/mini-project/README.md) actually fit alongside the system prompt and `max_tokens`.
- Your **delimiter & trust-boundary rules** prevent malicious text inside retrieved PDFs/HTML from hijacking the assistant.
- Your **structured output + repair loop** guarantees answers return clean citations (`chunk_id`, `source`) instead of broken JSON.
- Your **eval harness & cost logger** let you compare retrieval changes objectively before building [P02-basic-rag](../../12-projects/P02-basic-rag/README.md).

---

## Checklist
- [ ] Wrapper client with retry, timeout, fallback provider, and redacted cost logging
- [ ] Extract structured data from messy text with schema validation + bounded repair loop
- [ ] Build a 50-item eval set and a CI check that fails on regression
- [ ] Compare a small vs large model on cost/quality for one task
