# 09 - Model Selection — Solutions

1. Scans of the same patient appear in both train and validation, letting the model memorize patient anatomy rather than disease.
2. When only 1–2 hyperparameters matter most, random search explores $N$ distinct values per axis instead of repeating $\sqrt{N}$ values in a grid.
