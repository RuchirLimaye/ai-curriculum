# Boss Fight: Arcade A4 — Handwritten Digit Recognizer

**Goal:** Build and train a PyTorch CNN (`nn.Module`) on `sklearn.datasets.load_digits()` (`8×8` images, 10 classes) that achieves **≥ 95% test accuracy**.

## PACE Plan
1. **Plan:** Reshape `(N, 64)` or `(N, 8, 8)` inputs into `(N, 1, 8, 8)` tensors and normalize to `[0, 1]`.
2. **Analyze:** Use `padding=1` with `3×3` kernels so `8×8` spatial resolution isn't lost before pooling.
3. **Construct:** Implement `train_digit_cnn` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Test accuracy ≥ 95% on held-out digits (20 XP)
- Uses `nn.Conv2d` (not just an MLP) (10 XP)
- Journal reflection on receptive field & parameter sharing (10 XP)
