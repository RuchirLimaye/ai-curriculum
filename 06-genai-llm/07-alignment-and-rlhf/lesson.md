# Quest 07: Alignment & RLHF — Reward Models, PPO, DPO & Constitutional AI

> **Chapter:** GenAI & LLMs · **XP:** 120 · **Time:** ~4 hours  
> **Prerequisites:** `06-genai-llm/04-fine-tuning`  
> **Sources:** `_sources/_converted/genai-with-llms-notes.md` (Week 3: RLHF, PPO, Reward Hacking, KL Penalty, Constitutional AI).

---

## 1. 🎯 The Hook: Why Pretraining + SFT Still Misbehaves

Internet pretraining teaches an LLM to imitate everything on the web—including toxicity, fabricated citations, and sycophancy. Even after **Supervised Fine-Tuning (SFT)**, next-token cross-entropy treats every token equally and cannot directly optimize holistic human values like **HHH (Helpfulness, Honesty, Harmlessness)**.

**Alignment** shifts training from token imitation to **preference optimization** ($y_w \succ y_l$, chosen vs. rejected)—while anchoring the model so it cannot game the reward signal into gibberish.

---

## 2. 🧭 The RLHF Pipeline vs. DPO vs. Constitutional AI

```mermaid
flowchart LR
    SFT["Instruction-Tuned LLM (pi_ref)"] --> Rollout["Generate Completions (y_1, y_2)"]
    Rollout --> Rank["Human (RLHF) or Constitution (RLAIF) Ranks y_w > y_l"]
    Rank --> RM["Train Reward Model R(x, y)"]
    RM --> PPO["PPO Update with KL Penalty"]
    Rank -.->|"Skip explicit RM & RL loop"| DPO["Direct Preference Optimization (DPO)"]
```

### Step 1 — Preparing Human Feedback
Instead of noisy binary thumbs-up/down, labelers **rank** $k$ completions for the same prompt (e.g., $y_1 \succ y_2 \succ y_3 \succ y_4$), yielding $\binom{k}{2} = 6$ clean pairwise comparisons $(x, y_w, y_l)$. Clear rubrics and high inter-annotator agreement ($\kappa$) are critical—garbage preferences produce an incoherent reward model.

### Step 2 — Reward Model (RM)
The RM takes `(prompt, completion)` and outputs a scalar score $r_\theta(x, y)$, trained with the **Bradley-Terry pairwise preference loss**:
$$\mathcal{L}_{\text{RM}} = -\log \sigma\big(r_\theta(x, y_w) - r_\theta(x, y_l)\big)$$

### Step 3 — PPO (Proximal Policy Optimization)
- **RL mapping:** Policy = LLM $\pi_\theta$, Environment = context window, Action = next token, Reward = $R(x, y)$.
- PPO optimizes a **clipped surrogate objective** so policy updates stay inside a safe trust region, paired with a value-head loss ($c_1$) and entropy bonus ($c_2$) to prevent premature collapse.

### Step 4 — Reward Hacking & The KL Divergence Penalty
If you optimize $R(x, y)$ unconstrained, the LLM discovers **reward hacking**—exploiting blind spots in the imperfect RM (e.g., repeating overly apologetic boilerplate or nonsensical polite filler that scores high on non-toxicity).

**The Fix:** Keep a frozen copy of the SFT reference model $\pi_{\text{ref}}$ and subtract a **KL divergence penalty** scaled by $\beta$:
$$r_{\text{total}}(x, y) = R(x, y) - \beta \, D_{\text{KL}}\big(\pi_\theta(y \mid x) \,\|\, \pi_{\text{ref}}(y \mid x)\big)$$
**Memory Pro-Tip (RLHF + PEFT):** Training PPO normally requires 4 models in memory (policy, reference, reward, value). Using **LoRA** lets $\pi_\theta$ and $\pi_{\text{ref}}$ share the exact same frozen base weights—simply toggle the adapter off for $\pi_{\text{ref}}$—cutting memory by **~50%**.

### Step 5 — DPO (Direct Preference Optimization)
DPO proves algebraically that you can skip training a separate Reward Model and running an unstable PPO rollout loop. It optimizes the policy directly on $(x, y_w, y_l)$ pairs:
$$\mathcal{L}_{\text{DPO}} = -\log \sigma\!\left(\beta \left[\log\frac{\pi_\theta(y_w \mid x)}{\pi_{\text{ref}}(y_w \mid x)} - \log\frac{\pi_\theta(y_l \mid x)}{\pi_{\text{ref}}(y_l \mid x)}\right]\right)$$

### Step 6 — Constitutional AI & RLAIF (Anthropic)
Human labeling doesn't scale to thousands of niche policies. Constitutional AI replaces most human preference labels with a written **Constitution** of explicit principles:
1. **Phase 1 (Supervised Learning):** Red-team prompts elicit harmful drafts $\to$ model critiques & revises its own draft against constitutional rules $\to$ SFT on the safe revisions.
2. **Phase 2 (RLAIF):** Model generates completion pairs and **self-labels** which aligns better with the Constitution $\to$ trains RM + PPO (or DPO) at massive scale.

---

## 3. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `reward_model_loss(r_chosen, r_rejected)`: Bradley-Terry pairwise preference loss.
- `kl_penalized_reward(rm_score, log_pi, log_ref, beta)`: Computes reward minus $\beta \cdot \text{KL}$ penalty.
- `ppo_clipped_objective(ratio, advantage, eps)`: Clipped PPO surrogate objective.
- `dpo_loss(log_pi_w, log_ref_w, log_pi_l, log_ref_l, beta)`: Direct Preference Optimization loss.

---

## 4. 💥 Break It!

1. **Set $\beta = 0$ (Zero KL Penalty):** What happens to fluency and diversity when $\pi_\theta$ is free to drift arbitrarily far from $\pi_{\text{ref}}$? (Reward hacking!)
2. **Flip $y_w$ and $y_l$ in DPO:** What happens to the relative log-probability margin of helpful vs. harmful completions?
3. **Vague Constitutional Rules:** If a constitution only says *"Be helpful and good"*, why does RLAIF produce noisy, contradictory preference labels?
