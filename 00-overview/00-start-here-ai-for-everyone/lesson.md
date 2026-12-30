# Quest 00: Start Here — AI for Everyone & The A → B Game

> **Chapter:** Overview · **XP:** 100 · **Time:** ~2 hours · **Prerequisites:** None  
> **Sources:** `_sources/_converted/learnings/00_Foundation_And_AI_Overview.md` §1–7, PACE Workflow, AI for Everyone.

---

## 1. 🎯 The Hook: What Actually *Is* AI?

Every week a new headline claims AI will "replace everything" or "achieve AGI tomorrow." Beneath the hype, 95% of real-world AI value comes from one deceptively simple machine: **mapping an input $A$ to an output $B$**.

- Audio clip ($A$) $\to$ Transcript ($B$)
- Email ($A$) $\to$ Spam / Not Spam ($B$)
- Factory camera frame ($A$) $\to$ Busbar count ($B$)

Today you will learn the **AI Landscape**, play **The $A \to B$ Game** to spot high-value AI projects, and adopt the **PACE workflow** so you never build a brilliant model for the wrong problem.

---

## 2. 🗺️ The AI Landscape (Nested Russian Dolls)

```mermaid
flowchart LR
    AI["Artificial Intelligence (AI)<br/>Rules, search, logic, learning"] --> ML["Machine Learning (ML)<br/>Learn rules f(X)=y from data"]
    ML --> DL["Deep Learning (DL)<br/>Multi-layer neural networks"]
    DL --> GenAI["Generative AI<br/>Model P(X) or P(X|cond) to generate"]
```

- **AI $\supset$ ML $\supset$ DL $\supset$ Generative AI**
- **Symbolic AI vs. Statistical AI:** Symbolic AI uses explicit rules (`IF fever AND cough THEN flu`)—interpretable, but brittle when data is noisy. Statistical AI learns patterns from data and handles uncertainty naturally. Modern systems blend both (e.g., LLMs + deterministic tools).
- **Narrow AI vs. AGI:** Every deployed system today—including frontier LLMs—is **Narrow AI** (excels at specific objectives, lacks persistent grounded world models).

---

## 3. 🎮 The $A \to B$ Game (Supervised Learning Intuition)

Most commercial ML is **Supervised Learning**: given labeled pairs $(A_i, B_i)$, learn a function $f$ that predicts $B$ from $A$ on unseen data.

**The 3 Rules of a Good $A \to B$ Task:**
1. **1-Second Rule:** Could a human expert (roughly) map $A \to B$ in ~1 second of thought? (e.g., spotting a defective weld, reading a receipt). If yes, ML can likely automate it.
2. **Data Availability:** Can you collect $1{,}000$–$100{,}000$ clean $(A, B)$ pairs without violating privacy or costing more than the project saves?
3. **Actionable $B$:** Does knowing $B$ actually change a decision or save time/money?

### Other Learning Paradigms
- **Unsupervised Learning:** Only $X$, no $y$ — clustering, anomaly detection, dimensionality reduction.
- **Semi-Supervised Learning:** Small labeled set + large unlabeled set (common in medical/industrial vision).
- **Self-Supervised Learning:** Create labels from the data itself (e.g., `"The sky is ___"` $\to$ `"blue"`). Powers modern LLMs and vision backbones.
- **Reinforcement Learning (RL):** Agent takes actions $A$ in state $S$ to maximize cumulative reward $R$ (trial and error with delayed rewards).

---

## 4. 🧭 The PACE Workflow (How Professionals Ship AI)

Never jump straight into `model.fit()`. Follow **PACE**:

1. **P — Plan:** Define the business goal, the $A \to B$ mapping, success metrics, and constraints (latency, cost, privacy).
2. **A — Analyze:** Explore data distributions, check class balance, spot missing values, and guard against **data leakage**.
3. **C — Construct:** Split Train / Validation / Test cleanly, build a simple baseline first, then iterate on features and models.
4. **E — Execute:** Evaluate on the untouched test set, deploy behind an API/pipeline, monitor **drift**, and close the feedback loop.

---

## 5. 🛡️ Data Concepts That Break Projects

- **Train / Validation / Test:**
  - *Train* learns parameters.
  - *Validation* tunes hyperparameters.
  - *Test* gives the final unbiased estimate—**never** tune on the test set.
- **Data Leakage:** Using information at training time that won't exist at inference time (e.g., future timestamps = *temporal leakage*, or target-derived columns = *target leakage*).
- **Distribution Shift:**
  - *Covariate shift:* $P(X)$ changes (lighting changes on a factory camera).
  - *Label shift:* $P(y)$ changes (sudden spike in fraud).
  - *Concept drift:* $P(y \mid X)$ changes (user preferences evolve).

---

## 6. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `score_ab_task(...)`: Evaluates whether a proposed AI use case passes the $A \to B$ Game criteria.
- `check_split_leakage(train_ids, val_ids, test_ids)`: Catches overlapping IDs across splits before training.
- `validate_pace_plan(plan)`: Verifies all 4 PACE stages are specified before modeling.

---

## 7. 💥 Break It! (3 Thought Experiments)

1. **The Leakage Trap:** You include `invoice_paid_date` when predicting `will_customer_churn_next_month` at signup. Validation accuracy hits 99%. What happens in production?
2. **The Non-IID Trap:** You randomly shuffle time-series stock prices into Train/Test instead of splitting chronologically. Why is your test score artificially high?
3. **The Missing Action:** Your model predicts customer mood with 92% accuracy, but nobody in the company changes anything based on it. Which PACE step failed?
