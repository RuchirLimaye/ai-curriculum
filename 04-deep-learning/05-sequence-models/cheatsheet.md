# 05 - Sequence Models — Cheatsheet

- **RNN:** $O(T)$ sequential steps (cannot parallelize across time)
- **LSTM:** Additive cell state $c_t = f_t\odot c_{t-1} + i_t\odot \tilde{c}_t$ mitigates vanishing gradients
