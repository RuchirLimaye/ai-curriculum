# 05 - Sequence Models — Notes

## 1. Problem Statement
Model ordered sequences with recurrent state while mitigating BPTT vanishing gradients via LSTM/GRU gating.

## 2. Prerequisites
[02-mathematics-for-ai](../../02-mathematics-for-ai/README.md)

## 3. Intuitive Explanation
Vanilla RNNs multiply the same $W_{hh}$ matrix $T$ times during BPTT, causing gradients to decay or explode exponentially. LSTMs add an additive cell-state highway $c_t = f_t \odot c_{t-1} + i_t \odot \tilde{c}_t$.

## 4. Formal Definition
RNN: $h_t = \tanh(W_{xh} x_t + W_{hh} h_{t-1} + b)$.

## 5. Mathematical Derivation
In LSTM, $\frac{\partial c_t}{\partial c_{t-1}} = f_t$ (the forget gate), allowing gradients to flow unchanged when $f_t \approx 1$.

### Detailed Mechanics
1. **BPTT Instability:** Over $T$ steps, $\frac{\partial h_T}{\partial h_1} \propto W_{hh}^{T-1}$. If $\sigma_{\max}(W_{hh}) < 1$ gradients vanish; if $> 1$ gradients explode (mitigated by gradient clipping).
2. **LSTM vs. GRU:** LSTM has separate cell state $c_t$ and 3 gates (forget, input, output). GRU merges $c_t, h_t$ and uses 2 gates (reset, update) with fewer parameters.

## 6. Worked Examples
1D RNN step with $x=1, h_0=0, W_{xh}=0.5, W_{hh}=0.5$: $h_1 = \tanh(0.5) \approx 0.4621$.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Used across modern vision backbones, LLMs, and multimodal transformers (implementable directly in PyTorch `nn.Module`).

## 9. Limitations & Failure Modes
Watch for gradient instability, missing `model.eval()`/`torch.no_grad()`, and dtype overflow in FP16.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
Goodfellow et al., *Deep Learning*; Vaswani et al. (2017), *Attention Is All You Need*.
