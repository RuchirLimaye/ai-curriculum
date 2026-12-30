# 06 - LLM Evaluation — Notes

## 1. Problem Statement
Measure LLM output quality, calibration, and regressions systematically before shipping prompt or model changes.

## 2. Prerequisites
[02-llm-apis-and-prompting](../02-llm-apis-and-prompting/notes.md)

## 3. Intuitive Explanation
Vibe-checking 5 prompts hides regressions. Production evals combine deterministic assertions (JSON schema, regex, exact match), calibrated LLM-as-a-judge rubrics (mitigating position/verbosity bias), and CI release gates.

## 4. Formal Definition
- **Cohen kappa ($\kappa$):** $\kappa = \frac{p_o - p_e}{1 - p_e}$ measures judge-human agreement beyond chance.
- **Regression gate:** Ship iff $\text{pass\_rate}_{\text{new}} \ge \text{pass\_rate}_{\text{base}} - \delta$ and zero critical safety failures.

## 5. Mathematical Derivation
If judge and human agree $p_o=0.85$ while expected chance agreement is $p_e=0.50$, then $\kappa = (0.85-0.50)/(1-0.50) = 0.70$.

### Detailed Mechanics
1. **Judge Calibration:** Measure Cohen $\kappa$ against 50–100 human-labeled examples before trusting an LLM judge in CI.
2. **Bias Mitigation:** Run `(A, B)` and `(B, A)` swapped comparisons; penalize or normalize length for verbosity bias.

## 6. Worked Examples
Pairwise swap test: run judge on `(A, B)` and `(B, A)`; if verdict flips, mark as tie/inconsistent to eliminate position bias.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
CI/CD prompt regression gates, RAG faithfulness evaluation, fine-tune vs baseline A/B comparison, contamination detection.

## 9. Limitations & Failure Modes
LLM judges exhibit verbosity bias (preferring longer answers) and self-enhancement bias.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Zheng et al. (2023), *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*.
