# Quest 05: Memory Chains (RNNs, BPTT & LSTMs)

> **Chapter:** Deep Learning · **XP:** 120 · **Time:** ~6 hours  
> **Prerequisites:** `04-deep-learning/02-backpropagation`, `04-deep-learning/04-cnn-architectures`  
> **Sources:** Own notes (`Learnings/02_Deep_Learning` §2 RNNs/LSTMs/GRUs; `06_LLM_And_Transformers` §1.1).

---

## 1. 🎯 The Hook: Why Can't a Feedforward MLP Read a Sentence Word by Word?

Read these two sentences:
1. *"The dog chased the cat."*
2. *"The cat chased the dog."*

Same words, opposite meaning! A fixed-window MLP ignores order or breaks on variable-length text. **Recurrent Neural Networks (RNNs)** carry a **hidden state $h_t$**—a rolling memory vector—from one timestep to the next.  
But vanilla RNNs suffer from **amnesia** over long sequences due to vanishing gradients in Backpropagation Through Time (BPTT). **LSTMs** fix this with an additive **cell-state highway**.

Today you'll build both an **RNN** and an **LSTM** from scratch, match `torch.nn.LSTM` to `1e-6`, and watch why LSTMs preserve gradients across 40+ steps.

---

## 2. 🧸 Toy World: Passing a Sticky Note Down a Line

```mermaid
flowchart LR
    X1["x_1"] --> RNN1["RNN/LSTM Cell"]
    H0["h_0, c_0"] --> RNN1
    RNN1 -->|"h_1, c_1"| RNN2["RNN/LSTM Cell"]
    X2["x_2"] --> RNN2
    RNN2 -->|"h_2, c_2"| RNN3["RNN/LSTM Cell"]
    X3["x_3"] --> RNN3
```

- **Vanilla RNN:** Rewrites the whole sticky note at every step: $h_t = \tanh(W_{xh} x_t + W_{hh} h_{t-1} + b)$.
- **LSTM (Long Short-Term Memory):** Adds a protected **conveyor belt ($c_t$)** controlled by three gates:
  - **Forget gate ($f_t$):** What old memory to erase.
  - **Input gate ($i_t$):** What new candidate ($\tilde{c}_t$) to write.
  - **Output gate ($o_t$):** What part of $c_t$ to expose as $h_t$.

---

## 3. ✋ Unplugged: 2 Timesteps of a 1D Vanilla RNN by Hand

Let $w_{xh} = 1, w_{hh} = 0.5, b = 0, h_0 = 0$, and input sequence $x = [1.0, 2.0]$:
1. **Step $t=1$:** $h_1 = \tanh(1(1.0) + 0.5(0)) = \tanh(1.0) \approx \mathbf{0.7616}$.
2. **Step $t=2$:** $h_2 = \tanh(1(2.0) + 0.5(0.7616)) = \tanh(2.3808) \approx \mathbf{0.9830}$.

Notice how $h_2$ depends on $x_1$ through $w_{hh}$. Over $T$ steps, $\frac{\partial h_T}{\partial h_1}$ multiplies $w_{hh}$ $(T-1)$ times: $0.5^{30} \approx 10^{-9}$!

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `rnn_forward_scratch()`: unrolled vanilla RNN over `(B, T, D_in)` using shared weights.
- `lstm_forward_scratch()`: full 4-gate LSTM (`i, f, g, o`) matching PyTorch's exact weight layout `(4*H, D_in)` and `(4*H, H)`.

---

## 5. 🏭 Real Tool on Real Data (Track B)

See [src/real_tool.py](src/real_tool.py):
- `torch_lstm_forward()` runs `torch.nn.LSTM` on the exact same weights to verify Track A == Track B.
- Measures gradient norm $\|\frac{\partial h_T}{\partial x_1}\|$ across sequence lengths $T \in [5, 50]$ for Vanilla RNN vs LSTM and saves [assets/bptt_gradients.png](assets/bptt_gradients.png).

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Exploding BPTT (`W_hh` spectral radius > 1.5):** Multiply `W_hh` by `2.0` without gradient clipping. *Predict:* What happens to $\|\nabla h_T\|$ after 30 timesteps?
2. **Zero Forget Bias (`f_t = 0`):** Force the LSTM forget gate to `0`. *Predict:* Does the LSTM degrade into a short-term memory like a vanilla RNN?
3. **Sequential Bottleneck:** Try parallelizing `h_1 .. h_1000` across GPU cores. *Predict:* Why can't `h_t` be computed before `h_{t-1}` (motivating Transformers in Quest 06)?

---

## 7. 📐 The Math (MIT-Level Rigor)

- **BPTT Gradient Product:**
  $$\frac{\partial h_T}{\partial h_t} = \prod_{k=t+1}^{T} \text{diag}(1 - h_k^2) W_{hh}^\top$$
  If $\sigma_{\max}(W_{hh}) < 1$, gradients vanish exponentially; if $> 1$, they explode.
- **LSTM Equations:**
  $$f_t = \sigma(W_f x_t + U_f h_{t-1} + b_f), \quad i_t = \sigma(W_i x_t + U_i h_{t-1} + b_i)$$
  $$\tilde{c}_t = \tanh(W_g x_t + U_g h_{t-1} + b_g), \quad o_t = \sigma(W_o x_t + U_o h_{t-1} + b_o)$$
  $$c_t = f_t \odot c_{t-1} + i_t \odot \tilde{c}_t, \quad h_t = o_t \odot \tanh(c_t)$$
  When $f_t \approx 1$, $\frac{\partial c_t}{\partial c_{t-1}} \approx f_t \approx 1$—an uninterrupted gradient highway!

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain why a vanilla RNN forgets the start of a long story and how an LSTM's "conveyor belt" fixes it.
2. **Interview version:** *"Why does BPTT cause vanishing/exploding gradients in vanilla RNNs, how does the LSTM cell state mitigate vanishing gradients, and what fundamental bottleneck still remains compared to Transformers?"*

---

## 9. 🏆 Boss Fight: Long-Range Sequence Memory

See [boss-fight/README.md](boss-fight/README.md) (train an LSTM to recall an early token after 25 distractor steps).

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
