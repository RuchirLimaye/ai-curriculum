# Boss Fight: Long-Range Sequence Echo

**Goal:** Train a PyTorch `nn.LSTM` classifier that reads a length-25 sequence where only the **first** token (`0` or `1` in feature 0) determines the label after 24 random distractor steps, achieving **≥ 95% test accuracy**.

## PACE Plan
1. **Plan:** Feed `(B, T, D)` into `nn.LSTM`, then classify from the final hidden state `out[:, -1, :]`.
2. **Analyze:** A vanilla RNN struggles as `T` grows; LSTM's cell state preserves the signal from `t=0`.
3. **Construct:** Implement `train_sequence_echo` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Test accuracy ≥ 95% on length-25 echo task (20 XP)
- Uses `nn.LSTM` (10 XP)
- Journal reflection on why LSTM succeeds where vanilla RNN fails (10 XP)
