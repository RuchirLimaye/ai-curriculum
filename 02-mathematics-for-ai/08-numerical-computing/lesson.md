# Quest 08: Living in Finite Precision (Numerical Computing)

> **Chapter:** Mathematics for AI · **XP:** 100 · **Time:** ~4 hours  
> **Prerequisites:** `01-linear-algebra`  
> **Sources:** Own notes (`Learnings/09_Maths_and_Stats` Part 5 §1.5).

---

## 1. 🎯 The Hook: When Textbook Math Turns Into `NaN`

In pure math, $\frac{e^{1000}}{e^{1000} + e^{999}} = \frac{e}{e + 1} \approx 0.7311$.  
Type `np.exp(1000) / (np.exp(1000) + np.exp(999))` into Python and you get **`nan`**!

And in pure math, $(10^{16} + 1) - 10^{16} = 1$. On a computer, it equals **`0.0`**!

Every real-world AI system—especially `float16` / `bfloat16` Transformers—runs on **finite-precision IEEE-754 arithmetic**. If you don't respect overflow, underflow, catastrophic cancellation, and matrix conditioning, your training run will silently rot or explode to `NaN` overnight.

Today you'll break float64 by hand, build Log-Sum-Exp, Stable Softmax, Condition Number, and Kahan Summation in under 40 lines, match `scipy.special`, and rescue an ill-conditioned linear system.

---

## 2. 🧸 Toy World: A 16-Digit Notepad and a Wobbly Bridge

```mermaid
flowchart LR
    Raw[Raw Logits x = 1000, 999] -->|Naive exp| Inf[Overflow: inf / inf = NaN]
    Raw -->|Subtract max m = 1000| Safe[Shifted 0, -1 -> exp <= 1]
    Safe -->|Normalize| Prob[Exact 0.7311, 0.2689]
```

| Concept | Kid analogy | ML superpower |
|---|---|---|
| **Machine Epsilon $\epsilon_{\text{mach}}$** | A notepad that only keeps 16 digits—tiny additions get erased | Explains why $(10^{16}+1)-10^{16} = 0$ and why tiny `eps` breaks finite diffs |
| **Log-Sum-Exp Trick** | Measuring mountain heights from base camp instead of sea level | Keeps Softmax, Cross-Entropy, and Attention from overflowing |
| **Kahan Summation** | Keeping a "spare-change jar" for dropped decimal dust | Accurate gradient/loss accumulation across millions of steps |
| **Condition Number $\kappa(A)$** | A wobbly bridge: a 1 mm bump at one end shakes the other end by 1 meter | Explains ill-conditioned Hessians, Ridge regularization, and feature scaling |

---

## 3. ✋ Unplugged: The Max-Shift Trick on $x = [1000, 999]$

1. **Naive:** `exp(1000)` exceeds float64's limit ($\approx e^{709.78} \approx 1.8 \times 10^{308}$), producing `inf / inf = NaN`.
2. **Subtract $m = \max(x) = 1000$:**
   $$x - m = [0, -1].$$
3. **Exponentiate safely (all values $\le 1$):**
   $$e^0 = 1.0, \qquad e^{-1} \approx 0.3679 \implies \text{softmax} = \left[\frac{1}{1.3679}, \frac{0.3679}{1.3679}\right] = \mathbf{[0.7311, 0.2689]}.$$
   And $\text{LSE}(x) = 1000 + \log(1.3679) \approx \mathbf{1000.3133}$.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `log_sum_exp(x)` — overflow-safe $\log \sum_i e^{x_i}$ using max-shift.
- `stable_softmax(x)` — shift-invariant probability normalization.
- `condition_number(A)` — 2-norm condition number $\sigma_{\max} / \sigma_{\min}$ via SVD.
- `kahan_sum(xs)` — compensated summation preserving low-order bits.
- Verified in [tests/test_quest.py](tests/test_quest.py) for shift invariance and precision.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- Compares `log_sum_exp` and `stable_softmax` with `scipy.special.logsumexp` and `scipy.special.softmax`, and `condition_number` with `np.linalg.cond`.
- Generates [assets/numerical_stability.png](assets/numerical_stability.png) showing the exact float64 overflow cliff at $x \approx 709.78$ and how Hilbert matrix condition numbers $\kappa(H_n)$ amplify solve errors exponentially.

---

## 6. 💥 Break It! (3 Failure Experiments)

Predict what happens **before** running each experiment:

1. **Experiment A — Catastrophic Cancellation:** Run `(1e16 + 1.0) - 1e16` vs. `kahan_sum([1e16, 1.0, -1e16])` (or `sum([1e16] + [1.0]*1000 + [-1e16])`). *Predict:* Why does naive addition lose all the `1.0`s?
2. **Experiment B — The `709.8` Overflow Cliff:** Evaluate `np.exp(710.0)`. *Predict:* Where does `float16` (used in mixed-precision GPU training!) hit its overflow cliff? *(Hint: $2^{16}$ max is `65504`, so `exp(11.1)` overflows `float16`!)*
3. **Experiment C — The Hilbert Matrix Disaster:** Solve $H_{10} x = H_{10} \mathbf{1}$ where $(H_n)_{ij} = \frac{1}{i+j+1}$. *Predict:* With $\kappa(H_{10}) > 10^{13}$, how many digits of accuracy survive in $\hat{x}$?

---

## 7. 📐 The Math (MIT-Level Rigor)

### 7.1 IEEE-754 Machine Epsilon & Rounding Error
Every floating-point operation incurs relative error bounded by $\epsilon_{\text{mach}}$ ($\approx 2.22 \times 10^{-16}$ in `float64`, $\approx 9.77 \times 10^{-4}$ in `float16`):
$$\text{fl}(a \oplus b) = (a \oplus b)(1 + \delta), \qquad |\delta| \le \epsilon_{\text{mach}}.$$

### 7.2 Log-Sum-Exp Identity
For any $m \in \mathbb{R}$ (choose $m = \max_i x_i$):
$$\log \sum_{i=1}^n e^{x_i} = \log\left(e^m \sum_{i=1}^n e^{x_i - m}\right) = m + \log \sum_{i=1}^n e^{x_i - m}.$$
Since $x_i - m \le 0$, every $e^{x_i - m} \in (0, 1]$—overflow is mathematically impossible, and at least one term equals $1$, so $\log(\dots) \ge 0$ (underflow to $-\infty$ is also impossible!).

### 7.3 Condition Number & Error Amplification
For solving $Ax = b$ with perturbed right-hand side $b + \Delta b$:
$$\frac{\|\Delta x\|_2}{\|x\|_2} \le \kappa(A)\,\frac{\|\Delta b\|_2}{\|b\|_2}, \qquad \kappa(A) = \|A\|_2 \|A^{-1}\|_2 = \frac{\sigma_{\max}(A)}{\sigma_{\min}(A)}.$$
If $\kappa(A) = 10^{12}$ in `float64` ($\epsilon \approx 10^{-16}$), you lose $\sim 12$ of your $16$ digits!

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why computers lose `+1` when adding to `1e16` and how the max-shift trick saves Softmax.
2. **Interview version:** *"Why do we use `log_softmax` instead of `log(softmax(x))`, and how does condition number $\kappa(A)$ govern numerical stability in linear solvers and optimization?"*

---

## 9. 🏆 Boss Fight: The Precision Rescue

See [boss-fight/README.md](boss-fight/README.md). Implement `stable_log_softmax` and Tikhonov-regularized `solve_regularized` to survive `1e4`-scale logits and ill-conditioned systems, passing `boss-fight/test_boss.py`.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
