# Boss Fight: The Denoising Autoencoder

**Goal:** Implement `train_and_denoise(X_clean, X_noisy_test)` in [starter.py](starter.py) so the reconstructed test MSE is strictly less than half the raw noisy MSE (`recon_mse < 0.5 * noisy_mse`).

## PACE Plan
1. **Plan:** Build a bottleneck autoencoder (`latent_dim < input_dim`).
2. **Analyze:** Train on corrupted copies of `X_clean` targeting clean `X_clean`.
3. **Construct:** Complete `train_and_denoise` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- `recon_mse < 0.5 * noisy_mse` on held-out noisy inputs (25 XP)
- Uses genuine bottleneck (`latent_dim < X_clean.shape[1]`) (15 XP)
