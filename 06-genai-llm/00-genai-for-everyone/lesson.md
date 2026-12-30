# Quest 00: GenAI for Everyone — Prompt Olympics & Adaptation Decision Tree

> **Chapter:** GenAI & LLMs · **XP:** 100 · **Time:** ~2 hours · **Prerequisites:** None

---

## 1. 🎯 The Hook: Why Do Most Teams Jump Straight to Fine-Tuning?

A team wants an internal HR Q&A bot. Someone immediately says: *"Let's fine-tune Llama-3 on our PDFs!"*
Two weeks later, the fine-tuned model hallucinates outdated PTO numbers because **fine-tuning teaches style and behavior, not reliable, updatable facts**.

Before writing a single training loop, you need two superpowers:
1. **Prompt Olympics:** Knowing how to push zero-cost prompting to its limit first.
2. **The Adaptation Decision Tree:** Knowing *exactly* when to use **Prompting** vs. **RAG** vs. **Fine-Tuning**.

---

## 2. 🏅 Prompt Olympics (4-Rung Ladder)

When a prompt underperforms, climb these 4 rungs in order:

| Rung | Technique | What You Add | Cost / Effort |
|---|---|---|---|
| **1. Role + Task** | Clear instruction & persona | `"You are a concise QA engineer. Classify..."` | Seconds |
| **2. Constraints + Format** | Explicit schema & negative rules | `"Return JSON {label, reason}. Never guess."` | Minutes |
| **3. Few-Shot Examples** | 2–5 input/output demonstrations | In-context learning without weight updates | Minutes |
| **4. Decomposition (CoT)** | Step-by-step reasoning / sub-tasks | `"First extract facts, then verify, then answer."` | Low |

---

## 3. 🌳 Decision Tree: Prompting vs. RAG vs. Fine-Tuning

```mermaid
flowchart TD
    Q1{"Does the task work with<br/>clear instructions + few-shot?"}
    Q1 -->|Yes| P["Use Prompting<br/>(Fastest, cheapest)"]
    Q1 -->|No| Q2{"Does the model lack<br/>fresh, private, or citable facts?"}
    Q2 -->|Yes| R["Use RAG<br/>(Retrieval-Augmented Generation)"]
    Q2 -->|No| Q3{"Does it need a specific style,<br/>format, domain jargon, or low-latency small model?"}
    Q3 -->|Yes| F["Use Fine-Tuning (SFT / LoRA)<br/>(Or RAG + Fine-Tuning)"]
    Q3 -->|No| P2["Revisit problem framing /<br/>try stronger base model"]
```

- **Prompting:** Best for general reasoning, prototyping, and tasks where instructions + 3–5 examples suffice.
- **RAG:** Best for **knowledge-intensive** tasks (company docs, live prices, legal/medical citations) where facts change and hallucinations must be grounded.
- **Fine-Tuning:** Best for **behavioral/stylistic** adaptation (strict domain tone, specialized code/SQL dialect, distilling a 70B prompt into an 8B model for latency/cost).
- **Hybrid (RAG + Fine-Tuning):** Retrieve the right facts via RAG, and fine-tune the model to reason over those retrieved chunks in your exact output format.

---

## 4. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `choose_adaptation_strategy(...)`: Deterministic decision tree returning `"prompting"`, `"rag"`, `"fine_tuning"`, or `"rag+fine_tuning"` with rationale.
- `score_prompt_olympics(prompt_spec)`: Scores a prompt against the 4 Prompt Olympics criteria (role, format constraint, few-shot examples, verification/guardrail).

---

## 5. 💥 Break It!

1. **Fine-Tuning for Live Inventory:** You fine-tune an LLM on yesterday's warehouse stock counts. What happens at 9:05 AM today?
2. **RAG for Tone Transfer:** You put 50 examples of your brand's witty voice into a vector DB and retrieve 3 per query instead of few-shot prompting or fine-tuning. Why is retrieval the wrong abstraction for *style*?
3. **Zero-Constraint Prompting:** You ask `"Summarize this contract"` with no length, audience, or JSON schema. Why does downstream code break?
