# 07 - Information Theory — Notes

## 1. Problem Statement
Measure uncertainty, coding length, distribution mismatch, and feature informativeness.

## 2. Prerequisites
[04-probability-theory](../04-probability-theory/README.md)

## 3. Intuitive Explanation
Entropy is the minimum average number of bits/nats needed to encode samples from $p$. Cross-entropy is the cost when encoding $p$ using a code optimized for $q$; KL divergence is the extra penalty $H(p,q) - H(p) \ge 0$.

## 4. Formal Definition
- **Entropy:** $H(p) = -\sum_i p_i \log p_i$.
- **Cross-Entropy:** $H(p, q) = -\sum_i p_i \log q_i$.
- **KL Divergence:** $D_{\text{KL}}(p \| q) = \sum_i p_i \log \frac{p_i}{q_i} = H(p, q) - H(p)$.
- **Mutual Information:** $I(X; Y) = D_{\text{KL}}(P_{X,Y} \| P_X P_Y) = H(X) - H(X\mid Y)$.

## 5. Mathematical Derivation
### Gibbs' Inequality ($D_{\text{KL}}(p \| q) \ge 0$)
Using $\log(x) \le x - 1$ (with equality iff $x = 1$):
$$-D_{\text{KL}}(p \| q) = \sum_i p_i \log\frac{q_i}{p_i} \le \sum_i p_i \left(\frac{q_i}{p_i} - 1\right) = \sum_i q_i - \sum_i p_i = 1 - 1 = 0 \implies D_{\text{KL}}(p \| q) \ge 0.$$

### Detailed Mechanics
1. **Entropy as Expected Surprise:** Surprise of event $x$ is $-\log p(x)$. Uniform distributions maximize entropy ($\log K$); deterministic distributions have $H = 0$.
2. **Forward vs. Reverse KL:**
   - $D_{\text{KL}}(p \| q)$ (forward KL, mode-covering): forces $q > 0$ wherever $p > 0$.
   - $D_{\text{KL}}(q \| p)$ (reverse KL, mode-seeking): forces $q = 0$ wherever $p = 0$ (used in RLHF to keep policy $q$ inside reference support $p$).
3. **Mutual Information:** $I(X;Y) = 0$ iff $X$ and $Y$ are independent.

## 6. Worked Examples
See [worked-examples.md](worked-examples.md). Quick preview:
For $p=[0.5, 0.5]$ and $q=[0.9, 0.1]$ (base $e$): $H(p) = \ln 2 \approx 0.693$, $H(p,q) = -0.5\ln 0.9 - 0.5\ln 0.1 \approx 1.204$, $D_{\text{KL}}(p\|q) \approx 0.511 > 0$.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), [code/experiments.py](code/experiments.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Cross-entropy loss in classification & LLMs, perplexity ($\exp(H)$), RLHF KL penalty, decision-tree information gain.

## 9. Limitations & Failure Modes
KL divergence is asymmetric ($D_{\text{KL}}(p\|q) \neq D_{\text{KL}}(q\|p)$) and blows up if $q_i = 0$ where $p_i > 0$.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Cover & Thomas, *Elements of Information Theory*; MacKay, *Information Theory, Inference, and Learning Algorithms*.
