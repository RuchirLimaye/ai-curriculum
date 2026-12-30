# Formula Reference

| Concept | Equation | Symbols & Assumptions | Application | Module |
|---|---|---|---|---|
| **Normal Equations** | $\hat{x} = (A^\top A)^{-1} A^\top b$ | Full column rank $A \in \mathbb{R}^{m\times n}$ | Least squares, projections | [02-math/01](../02-mathematics-for-ai/01-linear-algebra/notes.md) |
| **Log-Sum-Exp** | $\log\sum e^{z_i} = m + \log\sum e^{z_i - m}$ | $m = \max_i z_i$ | Stable softmax & CE | [02-math/08](../02-mathematics-for-ai/08-numerical-computing/notes.md) |
| **KL Divergence** | $D_{\text{KL}}(p\|q) = \sum_i p_i \log\frac{p_i}{q_i}$ | $q_i > 0$ when $p_i > 0$ | Distillation, RLHF | [02-math/07](../02-mathematics-for-ai/07-information-theory/notes.md) |
| **Scaled Attention** | $\operatorname{softmax}\left(\frac{QK^\top}{\sqrt{d_k}} + M\right)V$ | $d_k$: head dim; $M$: mask | Transformers, LLMs | [04-dl/06](../04-deep-learning/06-attention-mechanisms/notes.md) |
| **BM25** | $\sum_{t\in Q} \text{IDF}(t)\frac{f(k_1+1)}{f + k_1(1-b+b|D|/\text{avgdl})}$ | $k_1 \approx 1.5, b \approx 0.75$ | Sparse retrieval | [07-rag/01](../07-rag/01-information-retrieval/notes.md) |
| **Focal Loss** | $-\alpha_t (1-p_t)^\gamma \log(p_t)$ | $\gamma \ge 0$ focusing param | Imbalanced detection | [08-cv/04](../08-computer-vision/04-object-detection/notes.md) |
| **Roofline** | $\min(\text{Peak FLOPS},\ I \times \text{BW})$ | $I = \text{FLOPs}/\text{Bytes}$ | GPU bottlenecking | [10-devops/08](../10-devops-mlops/08-gpu-computing-infrastructure/notes.md) |
