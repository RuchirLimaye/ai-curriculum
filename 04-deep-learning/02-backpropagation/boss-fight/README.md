# Boss Fight: Autograd Neuron Arena

**Goal:** Using ONLY `src/scratch.py`'s `Value` autograd engine (no PyTorch!), fit a single `Value`-powered neuron to learn the target function $y = \tanh(2x_1 - x_2 + 0.5)$ on a 4-point dataset to **MSE < 0.01**.

## PACE Plan
1. **Plan:** Initialize `w1, w2, b` as `Value` objects.
2. **Analyze:** Reset `.grad = 0.0` before every `loss.backward()`.
3. **Construct:** Implement `train_value_neuron` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Final MSE < 0.01 using `Value` autograd (20 XP)
- Proper `zero_grad` reset each step (10 XP)
- Journal reflection on why `+=` is required for fan-out nodes (10 XP)
