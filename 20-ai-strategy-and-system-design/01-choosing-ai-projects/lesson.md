# Quest 01: Choosing AI Projects — Dual Diligence & Shark Tank Scoring

> **Chapter:** AI Strategy & System Design · **XP:** 100 · **Time:** ~2.5 hours  
> **Sources:** `_sources/_converted/courses/ai-for-everyone/` (W1–W2), `_sources/_converted/courses/genai-for-everyone/` (W2).

---

## 1. 🎯 The Hook: The 99%-Accurate Model Nobody Uses

Most failed AI initiatives don't crash because PyTorch threw an OOM error—they fail because a team spent six months optimizing a model for a problem that moved zero business KPIs, relied on corrupted labels, or could have been bought as a SaaS API in ten minutes.

---

## 2. 🧭 The Dual Diligence Framework

Every AI proposal must clear **both** gates before engineering writes a single line of training code:

```mermaid
flowchart LR
    Idea["AI Project Pitch"] --> Tech{"Technical Diligence<br/>Feasible? Data? Error bar?"}
    Tech -->|Fail| Kill["Reject / Rescope"]
    Tech -->|Pass| Biz{"Business Diligence<br/>KPI? Workflow? Build vs Buy?"}
    Biz -->|Fail| Kill
    Biz -->|Pass| Pilot["Greenlight Pilot"]
```

### Gate 1 — Technical Diligence
- **The 1-Second $A \to B$ Rule (Supervised ML):** If a domain human can map input $A$ to output $B$ in ~1 second (e.g., audio $\to$ transcript, photo $\to$ defect `0/1`), supervised ML is likely feasible. For GenAI/LLMs, ask whether a capable human could complete the text/reasoning task given the same context window.
- **Data Readiness:** Do we have enough volume, clean labels, and legal rights? (*Garbage in, garbage out*—a 10-million-row table with 40% missing timestamps will sink any model.)
- **Acceptable Error Rate:** 95% accuracy is phenomenal for ad click prediction, but fatal for autonomous braking or unverified medical prescriptions.

### Gate 2 — Business Diligence
- **North-Star KPI:** Which concrete metric moves—revenue, cost saved, cycle time, or defect rate?
- **Workflow Integration:** Where does the prediction surface inside the user's existing tool? A dashboard nobody opens creates zero value.
- **Build vs. Buy:** Commodity capabilities (OCR, speech-to-text, generic translation) $\to$ **Buy / API**. Differentiated core IP built on proprietary data $\to$ **Build**.

### ML Project vs. Data Science Project
- **ML Project (Production Software):** *Collect data $\to$ Train model (iterate) $\to$ Deploy API $\to$ Monitor & maintain* (e.g., smart speaker wakeword).
- **Data Science Project (Human Decision):** *Collect data $\to$ Analyze & slice (iterate) $\to$ Recommend business action* (e.g., diagnosing why a sales funnel drops at checkout, or why kiln humidity spikes mug defects).

---

## 3. 🦈 Worked Case Study: Shark Tank AI Pitch Scoring

Imagine three internal pitches competing for one Q3 engineering squad. Score each `1–5` across the 5 Dual Diligence axes:

| Pitch | Technical Feasibility | Data Readiness | Error Tolerance Fit | Business KPI Impact | Build vs. Buy | Verdict |
|---|---|---|---|---|---|---|
| **A: Invoice OCR Extraction** | 5 (proven) | 4 (PDFs exist) | 4 (human review) | 3 (saves 2 hrs/day) | **Buy** (off-the-shelf API) | **Buy SaaS**—don't build! |
| **B: Churn Early-Warning + Playbook** | 4 (tabular + LLM) | 5 (clean CRM + usage logs) | 5 (90% is plenty for CS outreach) | 5 (saves \$400k ARR) | **Build** (proprietary CRM moat) | **Greenlight Pilot!** |
| **C: Fully Autonomous Legal Contract Sign-Off** | 2 (subtle liability) | 2 (sparse edge cases) | 1 (zero tolerance for missed clauses) | 4 (fast turnaround) | N/A | **Reject / Rescope** to *human-assisted redline* |

**Lesson:** Pitch B wins not because its neural net is fancier, but because it pairs proprietary data with high error tolerance and direct ARR impact.

---

## 4. 💥 Break It!

1. **Vanity Metric Trap:** Your team spends 3 months pushing offline AUC from `0.91` to `0.93`, while a broken checkout button drops conversion by 15%. Which problem should have been fixed first?
2. **Wrong Error Tolerance:** You deploy a 92%-accurate medical triage bot with no `"Consult a clinician"` fallback. Why does 8% error kill the product?
3. **Reinventing Commodity AI:** You spend \$150k training a custom speech-to-text model when a \$0.006/min API already hits 97% accuracy on your audio. What did Business Diligence miss?
