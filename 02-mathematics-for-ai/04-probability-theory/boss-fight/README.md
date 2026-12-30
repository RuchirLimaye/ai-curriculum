# Boss Fight (Arcade A1): Guess My Number Bayesian Bot

**Goal:** Build a Bayesian agent that guesses a secret integer $x \in \{1, 2, \dots, 100\}$ when the oracle's `"higher"` / `"lower"` hints are **noisy** (the oracle lies with probability $\epsilon = 0.15$!).

Why binary search fails: a single lie from a noisy oracle permanently cuts the true number out of a naive binary-search interval! A **Bayesian Bot** maintains a probability distribution over all 100 numbers and updates it smoothly via Bayes' theorem.

## PACE Plan
1. **Plan:** Start with a uniform prior `belief = np.ones(100) / 100.0` over `1..100`.
2. **Analyze:** If the true number is $x$ and you guessed $g$:
   - When $x > g$, the oracle says `"higher"` with prob $1 - \epsilon$ and `"lower"` with prob $\epsilon$.
   - When $x < g$, the oracle says `"lower"` with prob $1 - \epsilon$ and `"higher"` with prob $\epsilon$.
   - When $x == g$, the oracle always says `"correct"`.
3. **Construct:** Complete `BayesianNumberBot.update` and `BayesianNumberBot.next_guess` (pick the posterior median!) in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py` until it passes!

## Rubric (40 XP)
- Correct Bayesian likelihood update with noise $\epsilon$ (20 XP)
- Finds the secret number within $\le 18$ guesses on average across noisy trials (15 XP)
- Short note explaining why Bayes survives lies while binary search breaks (5 XP)
