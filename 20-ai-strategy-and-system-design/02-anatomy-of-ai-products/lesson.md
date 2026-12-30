# Quest 02: Anatomy of AI Products (Data Flywheels & UX for Uncertainty)

> **Chapter:** AI Strategy & System Design · **XP:** 100 · **Time:** ~2 hours

---

## 1. 🎯 The Hook: Software Is Deterministic; AI Is Probabilistic

Traditional software returns `200 OK` or `404`. AI products return **confidence scores, occasional hallucinations, and edge-case misses**. Great AI products design *for* uncertainty rather than pretending the model is 100% infallible.

---

## 2. 🔄 The Virtuous Cycle (Data Flywheel)

```mermaid
flowchart LR
    P["Better AI Product"] --> U["More Users"]
    U --> D["More Feedback & Edge-Case Data"]
    D --> M["Retrained / Better Model"]
    M --> P
```

### 4 Pillars of AI Product Design
1. **UX for Uncertainty:** Show confidence cues, source citations (in RAG), and easy one-click corrections/edits instead of hiding errors.
2. **Human-in-the-Loop (HITL):** Route low-confidence predictions (`p < threshold`) to human reviewers; log their corrections as high-value training labels.
3. **Latency vs. Accuracy Budgets:** Interactive autocomplete needs `<50 ms`; batch invoice extraction can take `5 s`. Match model size and caching to the UX budget.
4. **Graceful Fallbacks:** Always have a deterministic rule, smaller fast model, or clean `"I don't know"` fallback when the primary model times out or is uncertain.
