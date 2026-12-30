# 01 - LLM Fundamentals — Notes

## 1. Problem Statement
Understand how text is tokenized (BPE/WordPiece/Unigram), embedded, processed through causal self-attention, and sampled autoregressively.

## 2. Prerequisites
[04-deep-learning/07-transformers](../../04-deep-learning/07-transformers/README.md)

## 3. Intuitive Explanation
Autoregressive LLMs factorize text into next-token predictions. BPE greedily merges the most frequent byte/character pairs; temperature and top-p (nucleus) sampling control the exploration-precision trade-off.

## 4. Formal Definition
- **Autoregressive LM:** $P(x_1,\dots,x_T) = \prod_{t=1}^T P(x_t \mid x_{<t})$.
- **Perplexity:** $\text{PPL} = \exp\left(-\frac{1}{T}\sum_{t=1}^T \log P(x_t \mid x_{<t})\right)$.
- **Temperature:** $p_i(T) = \frac{\exp(z_i / T)}{\sum_j \exp(z_j / T)}$.

## 5. Mathematical Derivation
Perplexity is $\exp(H_{\text{cross}})$: if a model assigns uniform probability $1/V$ to $V$ tokens, $\text{PPL} = \exp(-\log(1/V)) = V$.

### Detailed Mechanics
1. **BPE vs. WordPiece vs. Unigram:** BPE merges most frequent pairs; WordPiece maximizes likelihood of merges; Unigram starts with a large vocabulary and prunes tokens.
2. **Sampling Pipeline:** Logits / $T$ -> Top-k -> Top-p (nucleus) -> Softmax -> Categorical sample.

## 6. Worked Examples
If a model assigns $P(x_t \mid x_{<t}) = [0.5, 0.25]$, mean NLL $= -\frac{1}{2}(\ln 0.5 + \ln 0.25) = 1.0397$, so $\text{PPL} = e^{1.0397} \approx 2.828$.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Token-budget estimation, BPE fertility analysis across languages, temperature/top-p tuning for JSON extraction vs creative writing.

## 9. Limitations & Failure Modes
Subword tokenization struggles with character-level arithmetic, trailing whitespace, and rare non-English scripts.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Sennrich et al. (2016), *Neural Machine Translation of Rare Words with Subword Units* (BPE); Radford et al. (2019), *GPT-2*.
