# 03 - GenAI & LLMs: Glossary

- **Automatic Prefix Caching (APC):** Reusing KV-cache blocks across requests that share an identical prompt prefix (system prompt, few-shots) to cut TTFT.
- **Catastrophic forgetting:** Degradation of general reasoning or safety behavior after fine-tuning too aggressively on a narrow task.
- **Chunked prefill:** Splitting a long prompt's prefill across multiple scheduler steps so concurrent decode requests keep smooth TPOT.
- **Continuous batching:** Iteration-level scheduling in vLLM/SGLang where completed sequences leave the batch and new requests enter at every decode step.
- **DPO (Direct Preference Optimization):** Aligning a model on `(prompt, chosen, rejected)` pairs without training a separate reward model.
- **GRPO (Group Relative Policy Optimization):** RL fine-tuning using verifiable rewards (e.g. unit tests, math exact match) across sampled groups.
- **KV cache:** Stored attention key/value tensors for past tokens so autoregressive decode doesn't recompute the entire prompt per token.
- **LoRA / QLoRA:** Parameter-efficient fine-tuning that trains small low-rank matrices (`A, B`) on top of frozen base weights (`4-bit NF4` in QLoRA).
- **MCP (Model Context Protocol):** Open protocol for servers to expose typed **Tools**, read-only **Resources**, and **Prompts** to AI clients/agents.
- **PagedAttention:** vLLM's virtual-memory-style paging of KV-cache blocks to eliminate fragmentation and raise concurrency.
- **Prompt injection:** Untrusted user, document, or tool text that attempts to override `system` instructions or hijack tool calls.
- **Speculative decoding:** Using a fast draft model to propose $k$ tokens verified in parallel by the target model without changing the output distribution.
- **Structured output:** Constraining/validating model responses to a strict JSON Schema (with a bounded repair loop if needed).
- **TTFT / TPOT:** Time To First Token (prefill + queue wait) vs. Time Per Output Token (decode step latency).
