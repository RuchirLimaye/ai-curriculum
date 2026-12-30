# Boss Fight: Fix an Overconfident Classifier

**Goal:** Use `CalibratedClassifierCV` around `GaussianNB` in [starter.py](starter.py) on `load_overconfident_dataset()` to return `(brier_score, ece)` with `ece < 0.05` on the test set.

## Steps
1. Complete `calibrate_and_evaluate` in [starter.py](starter.py).
2. Run `python3 -m unittest boss-fight/test_boss.py`.
