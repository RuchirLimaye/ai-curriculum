# Quest 00: GenAI for Everyone — Prompt Olympics, RAG & Adaptation Strategy

> **Chapter:** GenAI & LLMs · **XP:** 100 · **Time:** ~2.5 hours · **Prerequisites:** None  
> **Sources:** `_sources/_converted/courses/genai-for-everyone/` (W1–W3), `_sources/_converted/genai-with-llms-notes.md` (Week 1 & Week 3).

---

## 1. 🎯 The Hook: Why Do Most Teams Jump Straight to Fine-Tuning?

A product team wants an internal HR Q&A bot. Before anyone tests a single prompt, someone declares: *"Let's fine-tune Llama-3 on our PDFs!"* Two weeks and \$5,000 of GPU time later, the fine-tuned model confidently hallucinates last year's PTO policy—because **fine-tuning teaches style, format, and reasoning patterns, not reliable, updatable facts**.

Before writing a training loop, master three practical levers:
1. **Prompt Olympics:** Pushing zero-weight-update prompting to its ceiling first.
2. **The Adaptation Decision Tree:** Choosing cleanly between **Prompting**, **RAG**, **Fine-Tuning**, or **RAG + Fine-Tuning**.
3. **Tool-Augmented Reasoning (CoT, PAL, ReAct):** Knowing when to stop asking the LLM to do math or lookup in its head and hand it an interpreter or search tool.

---

## 2. 🏅 Prompt Olympics (4-Rung Ladder)

Never judge an LLM by a lazy one-line prompt. Climb these 4 rungs in order before reaching for heavier infrastructure:

| Rung | Technique | What You Add | Latency / Cost | Failure Mode It Fixes |
|---|---|---|---|---|
| **1. Role + Task** | Explicit persona & objective | `"You are a concise QA engineer. Classify..."` | Zero extra setup | Vague, meandering answers |
| **2. Constraints + Format** | Output schema & negative rules | `"Return JSON {label, reason}. Never guess."` | Negligible | Unparseable prose, scope creep |
| **3. Few-Shot Examples** | 2–5 input/output demonstrations | In-context learning (zero weight updates) | +100–300 input tokens | Edge-case formatting & tone drift |
| **4. Decomposition (CoT)** | Step-by-step intermediate reasoning | `"Extract facts, verify, then answer."` | +output tokens | Multi-step logic errors |

**In-Context Learning (ICL) rule of thumb:** Zero-shot works for broad tasks; 1-shot locks in schema; 3–5-shot teaches subtle classification boundaries. If 5-shot still hits the context ceiling or fails on domain jargon, you have earned the right to move down the decision tree.

---

## 3. 🌳 Decision Tree: Prompting vs. RAG vs. Fine-Tuning

```mermaid
flowchart TD
    Q1{"Does clear prompting +<br/>few-shot solve the task?"}
    Q1 -->|Yes| P["Use Prompting<br/>(Fastest, cheapest, zero infra)"]
    Q1 -->|No| Q2{"Does the model lack<br/>fresh, private, or citable facts?"}
    Q2 -->|Yes| R["Use RAG<br/>(Retrieval-Augmented Generation)"]
    Q2 -->|No| Q3{"Does it need strict style/dialect,<br/>or distilling 70B -> 8B for latency?"}
    Q3 -->|Yes| F["Use Fine-Tuning (SFT / LoRA)<br/>(Or RAG + Fine-Tuning)"]
    Q3 -->|No| P2["Reframe problem /<br/>try stronger base model"]
```

| Dimension | Prompting (ICL) | RAG | Fine-Tuning (SFT / LoRA) |
|---|---|---|---|
| **Best for** | General reasoning, rapid prototyping | Live/private docs, citations, auditability | Domain tone, SQL/code dialects, small-model distillation |
| **Knowledge freshness** | Frozen at pretraining cutoff | Instant (update vector index) | Frozen at training time |
| **Hallucination control** | Moderate (rubric + `"say I don't know"`) | High (grounding + citations) | Low for facts; high for format |
| **Engineering cost** | Minimal | Chunking + embeddings + vector DB | Curated dataset + GPU training + evals |

**Hybrid (RAG + Fine-Tuning):** The production gold standard for regulated domains—RAG retrieves the exact current policy clauses, while a LoRA-tuned 8B model reasons over those chunks in your exact JSON schema at 1/10th the cost of a frontier API.

---

## 4. 🛠️ Beyond Plain Text: CoT, PAL, and ReAct

LLMs are next-token predictors, not calculators or databases. When a task requires exact arithmetic or live external lookup, combine prompting with external execution:

1. **Chain-of-Thought (CoT):** Asking the model to show intermediate steps fixes multi-step logic (e.g., word problems), but the model can *still* miscalculate `347 * 89` because it predicts digits statistically.
2. **PAL (Program-Aided Language Models):** Instead of computing the answer in prose, the LLM emits commented **Python code** (`# remaining_loaves = initial - sold + baked`). An orchestrator executes the code in a sandboxed Python interpreter and feeds the exact result back.
3. **ReAct (Reason + Act):** Interleaves `Thought` $\to$ `Action` (from a strict allow-list like `search[query]`, `lookup[term]`, `finish[answer]`) $\to$ `Observation` (tool output) in a bounded loop, grounding multi-hop Q&A in real retrieved evidence.

---

## 5. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `choose_adaptation_strategy(...)`: Deterministic decision tree returning `"prompting"`, `"rag"`, `"fine_tuning"`, or `"rag+fine_tuning"` with rationale.
- `score_prompt_olympics(prompt_spec)`: Scores a prompt against the 4 Prompt Olympics criteria (role, format constraint, few-shot examples, verification/guardrail).

---

## 6. 💥 Break It!

1. **Fine-Tuning for Live Inventory:** You fine-tune an LLM on yesterday's warehouse stock counts. What happens at 9:05 AM today when 400 units ship? (Stale parametric memory—use RAG or a SQL tool!)
2. **RAG for Tone Transfer:** You index 50 examples of your brand's witty voice in a vector DB and retrieve 3 per query instead of few-shot prompting or fine-tuning. Why is semantic similarity retrieval the wrong abstraction for *style*?
3. **Unconstrained Tool Loops:** You deploy a ReAct agent without a strict `allowed_actions` list or `max_steps` cap. What happens when the model invents `delete_all[]` or loops on a dead search query?
