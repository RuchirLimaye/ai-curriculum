# Quest 07: Alignment & RLHF (Reward Models, PPO, DPO, Constitutional AI)

> **Chapter:** GenAI & LLMs · **XP:** 120 · **Time:** ~4 hours  
> **Prerequisites:** `06-genai-llm/04-fine-tuning`  
> **Sources:** `_sources/_converted/genai-with-llms-notes.md` (Week 3).

---

## 1. 🎯 The Hook: Why Pretraining + SFT Still Misbehaves

Internet-scale pretraining teaches an LLM to predict the next token—including toxicity, hallucinations, and sycophancy. Even after **Supervised Fine-Tuning (SFT)**, next-token cross-entropy treats every token equally and cannot optimize holistic human preferences like **HHH (Helpfulness, Honesty, Harmlessness)**.

**Alignment** bridges that gap by training the model directly on *preference comparisons* ($y_w \succ y_l$, chosen vs. rejected) while preventing it from drifting into gibberish.

---

## 2. 🧭 The RLHF Pipeline vs. DPO vs. Constitutional AI

```mermaid
flowchart LR
    SFT["Instruction-Tuned LLM (pi_ref)"] --> Rollout["Generate Completions (y_1, y_2)"]
    Rollout --> Rank["Human (RLHF) or AI Constitution (RLAIF) Ranks y_w > y_l"]
    Rank --> RM["Train Reward Model R(x, y)"]
    RM --> PPO["PPO Update with KL Penalty"]
    Rank -.->|"Skip explicit RM & RL loop"| DPO["Direct Preference Optimization (DPO)"]
```

### Key Components
1. **Preparing Human Feedback:** Labelers **rank** multiple completions per prompt rather than binary thumbs-up/down, yielding $\binom{k}{2}$ pairwise comparisons $(y_w, y_l)$.
2. **Reward Model (RM):** Trained via Bradley-Terry pairwise preference loss:
   $$\mathcal{L}_{\text{RM}} = -\log \sigma\big(r_\theta(x, y_w) - r_\theta(x, y_l)\big)$$
3. **PPO (Proximal Policy Optimization):**
   - Policy = LLM, Environment = context window, Action = next token.
   - Optimizes a **clipped surrogate objective** so policy updates stay inside a **trust region**, combined with value loss and entropy bonus.
4. **Reward Hacking & KL Penalty:**
   - Without a constraint, the LLM games the reward model (e.g., repeating polite filler).
   - We subtract a **KL divergence penalty** against the frozen SFT reference model $\pi_{\text{ref}}$:
     $$r_{\text{total}}(x, y) = R(x, y) - \beta \, D_{\text{KL}}\big(\pi_\theta(y \mid x) \,\|\, \pi_{\text{ref}}(y \mid x)\big)$$
   - Combining RLHF with **LoRA/PEFT** lets $\pi_\theta$ and $\pi_{\text{ref}}$ share the same frozen base weights, cutting memory ~50%.
5. **DPO (Direct Preference Optimization):**
   - Eliminates the separate reward model and PPO sampling loop by optimizing preferences directly on $(x, y_w, y_l)$:
     $$\mathcal{L}_{\text{DPO}} = -\log \sigma\!\left(\beta \left[\log\frac{\pi_\theta(y_w \mid x)}{\pi_{\text{ref}}(y_w \mid x)} - \log\frac{\pi_\theta(y_l \mid x)}{\pi_{\text{ref}}(y_l \mid x)}\right]\right)$$
6. **Constitutional AI & RLAIF (Anthropic):**
   - **Phase 1 (SL):** Red-team prompts $\to$ model critiques & revises its own output using a written **Constitution** $\to$ SFT on revisions.
   - **Phase 2 (RLAIF):** Model self-labels preference pairs using the Constitution $\to$ train RM + PPO without thousands of human labelers.

---

## 3. 🔨 Build It From Scratch

See [src/scratch.py](src/scratch.py) and [tests/test_quest.py](tests/test_quest.py):
- `reward_model_loss(r_chosen, r_rejected)`: Bradley-Terry pairwise preference loss.
- `kl_penalized_reward(rm_score, log_pi, log_ref, beta)`: Computes reward minus $\beta \cdot \text{KL}$ penalty.
- `ppo_clipped_objective(ratio, advantage, eps)`: Clipped PPO surrogate objective.
- `dpo_loss(log_pi_w, log_ref_w, log_pi_l, log_ref_l, beta)`: Direct Preference Optimization loss.

---

## 4. 💥 Break It!

1. **Set $\beta = 0$ (No KL Penalty):** What happens to the LLM's output fluency when it only maximizes $R(x, y)$? (Reward hacking!)
2. **Flip $y_w$ and $y_l$ in DPO:** What happens to the relative log-probability margin of preferred vs. rejected completions?
3. **Vague Constitutional Principles:** If a constitution only says *"Be good"*, why does RLAIF produce inconsistent preference labels?
