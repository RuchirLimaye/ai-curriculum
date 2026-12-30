# Boss Fight: The Two-Moons Classifier

**Goal:** Train a PyTorch MLP (`nn.Module`) on `sklearn.datasets.make_moons(n_samples=300, noise=0.2, random_state=42)` that achieves **≥ 93% test accuracy**.

## PACE Plan
1. **Plan:** Split 80/20 train/test before training.
2. **Analyze:** Notice two interleaved crescents cannot be separated by a single line.
3. **Construct:** Complete `train_moons_classifier` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Test accuracy ≥ 93% (20 XP)
- Proper train/test split & no leakage (10 XP)
- Journal reflection on depth/width vs. accuracy (10 XP)
