# Boss Fight: The 2D Ring GAN

**Goal:** Implement `train_generator_step` and `sample_gan` (or `train_2d_gan(real_pts)`) in [starter.py](starter.py) so generated 2D samples have mean radius near `2.0` (`1.4 <= mean_r <= 2.6`) and spread across all 4 quadrants (no mode collapse!).

## PACE Plan
1. **Plan:** Alternate 1 Discriminator step and 1 Generator step with non-saturating BCE loss.
2. **Analyze:** Balance learning rates so neither player overpowers the other.
3. **Construct:** Complete `train_2d_gan` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py`.

## Rubric (40 XP)
- Mean sample radius in `[1.4, 2.6]` (20 XP)
- Samples cover all 4 quadrants (no mode collapse) (20 XP)
