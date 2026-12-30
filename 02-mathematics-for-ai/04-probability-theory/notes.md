# 04 - Probability Theory — Notes

## 1. Problem Statement
Model uncertainty, noise, generative distributions, and probabilistic predictions rigorously.

## 2. Prerequisites
[01-foundations/04-python-programming](../../01-foundations/04-python-programming/notes.md)

## 3. Intuitive Explanation
Probability provides a calculus for uncertainty. Bayes theorem updates prior beliefs with likelihoods; expectation and covariance summarize distributions; Jensen's inequality bounds expectations of convex functions.

## 4. Formal Definition
- **Bayes' Theorem:** $P(A \mid B) = \frac{P(B \mid A) P(A)}{P(B)}$.
- **Expectation & Variance:** $\mathbb{E}[X] = \sum x p(x)$, $\operatorname{Var}(X) = \mathbb{E}[X^2] - (\mathbb{E}[X])^2$.
- **Distributions:** Bernoulli($p$), Binomial($n,p$), Poisson($\lambda$), Gaussian $\mathcal{N}(\mu, \sigma^2)$.
- **Jensen's Inequality:** For convex $f$, $f(\mathbb{E}[X]) \le \mathbb{E}[f(X)]$.

## 5. Mathematical Derivation
### Variance Identity
$$\operatorname{Var}(X) = \mathbb{E}[(X - \mu)^2] = \mathbb{E}[X^2 - 2\mu X + \mu^2] = \mathbb{E}[X^2] - \mu^2.$$

### Autoregressive Factorization
$$P(x_1, \dots, x_T) = \prod_{t=1}^T P(x_t \mid x_1, \dots, x_{t-1}).$$

### Detailed Mechanics
1. **Random Variables & Moments:** Mean $\mu = \mathbb{E}[X]$ locates center; variance $\sigma^2 = \mathbb{E}[(X-\mu)^2]$ measures spread; covariance $\operatorname{Cov}(X,Y) = \mathbb{E}[(X-\mu_X)(Y-\mu_Y)]$ measures linear co-movement. Note: $\operatorname{Cov}(X,Y)=0$ does *not* imply independence ($X \sim \mathcal{N}(0,1), Y=X^2$).
2. **Key Distributions:**
   - **Bernoulli($p$):** $\mathbb{E}[X]=p, \operatorname{Var}(X)=p(1-p)$.
   - **Gaussian $\mathcal{N}(\mu, \sigma^2)$:** Maximum-entropy distribution for fixed mean and variance.
   - **Poisson($\lambda$):** Count of rare events in fixed interval; $\mathbb{E}[X]=\operatorname{Var}(X)=\lambda$.
3. **Jensen's Inequality:** For convex $f$, $\mathbb{E}[f(X)] \ge f(\mathbb{E}[X])$. Used to prove $D_{\text{KL}}(p\|q) \ge 0$ and derive the Evidence Lower Bound (ELBO) in VAEs.

## 6. Worked Examples
See [worked-examples.md](worked-examples.md). Quick preview:
Base-rate fallacy: Disease prevalence $P(D)=0.01$, sensitivity $P(+\mid D)=0.99$, false-positive rate $P(+\mid \neg D)=0.01$. Then $P(+) = 0.0198$, so $P(D\mid +) = 0.0099 / 0.0198 = 0.50$.

## 7. Implementation
Runnable pure-Python implementations are in [code/fundamentals.py](code/fundamentals.py) and [code/implementation.py](code/implementation.py), with experiments in [code/experiments.py](code/experiments.py) and unit tests in [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Naive Bayes classifiers, LLM token sampling, uncertainty calibration, VAE ELBO derivation via Jensen's inequality.

## 9. Limitations & Failure Modes
Assuming independence or Gaussianity when data is heavy-tailed or correlated leads to miscalibrated confidence estimates.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Blitzstein & Hwang, *Introduction to Probability*; Bishop, *PRML* (Ch. 1–2).
