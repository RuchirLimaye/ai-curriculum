# Quest 07: Research Frontiers — Multimodality, Agents & Test-Time Compute

> **Chapter:** AI Strategy & System Design · **XP:** 100 · **Time:** ~2 hours  
> **Sources:** `_sources/_converted/genai-with-llms-notes.md`, `_sources/_converted/courses/ai-for-everyone/` (W1, W4).

---

## 1. 🎯 The Hook: Beyond Static Text-In / Text-Out Chatbots

Single-turn text chatbots were Chapter 1 of modern AI. The next wave combines **native multimodal perception**, **long-horizon autonomous agents** with sandboxed tool execution, **test-time compute scaling**, and **scalable safety oversight**. Understanding where these frontiers are—and where current LLMs still hit hard walls—keeps your architecture future-proof.

---

## 2. 🔭 Five Research Frontier Pillars

```mermaid
flowchart LR
    F1["1. Native Multimodality<br/>Text + Vision + Audio + Video"] --> F2["2. Autonomous Agents<br/>Plan -> Act -> Observe -> Verify"]
    F2 --> F3["3. Test-Time Compute<br/>Search, CoT & Verification"]
    F3 --> F4["4. Scalable Oversight<br/>RLAIF & Interpretability"]
    F4 --> F5["5. Path to AGI<br/>Memory & World Models"]
```

1. **Native Multimodal AI:**
   Instead of bolting separate OCR + ASR + TTS pipelines together, unified models encode text, images, audio, and video into shared latent spaces—enabling direct speech-to-speech prosody, GUI navigation, and spatial reasoning.
2. **Autonomous Agents & Tool Use:**
   Moving from single-turn prompts to multi-step **Plan $\to$ Act $\to$ Observe $\to$ Verify** loops using standardized tool protocols (like MCP), sandboxed code interpreters, and strict `max_steps` / permission guardrails.
3. **Scaling Laws: Train-Time vs. Test-Time Compute:**
   - *Train-Time (Chinchilla):* Pretraining loss drops as a power law in parameters $N$, tokens $D$, and compute $C$.
   - *Test-Time (Inference Scaling):* Spending extra reasoning tokens at inference—via tree search, majority voting, or step-level verifiers—trades latency for dramatic accuracy gains on math, code, and planning.
4. **AI Safety & Scalable Oversight:**
   As models surpass human expertise on narrow tasks, human-only labeling becomes a bottleneck. Frontiers include **RLAIF / Constitutional AI**, **mechanistic interpretability** (mapping internal circuits/features), and automated red-teaming against reward hacking.
5. **Path to AGI (Reality Check):**
   Despite fluent prose, current LLMs remain statistical next-token predictors that lack **persistent episodic memory** across months, **continual online learning** without catastrophic forgetting, and **grounded physical world models**.

---

## 3. ⚖️ Worked Tradeoff: Train-Time vs. Test-Time Compute

| Lever | Where Compute Is Spent | Best For | Production Constraint |
|---|---|---|---|
| **Larger Pretrained Model** | Once during pretraining | Broad world knowledge & zero-shot fluency | High serving VRAM & per-token cost |
| **Test-Time Reasoning (CoT / Search)** | Per hard query at inference | Complex math, debugging, SQL generation, verification | Higher latency (`5s–30s`) & output token bill |

**Practical Rule:** Use a fast, right-sized model by default, and allocate **test-time compute** dynamically only when a router flags a high-stakes or multi-step query.

---

## 4. 💥 Break It!

1. **Unbounded Test-Time Loops:** You let an agent spend unlimited reasoning tokens on a simple `"What is our return window?"` FAQ. What happens to `p95` latency and unit economics?
2. **AGI Hype vs. Reality:** A team assumes an LLM with a 1M-token context window has true long-term memory and skips building a structured database. What happens to cost, latency, and state consistency after 10,000 user sessions?
3. **Unverified Agent Actions:** An autonomous agent has write access to production Jira and GitHub without a human-in-the-loop approval gate on destructive actions. What is the blast radius of one hallucinated tool call?
