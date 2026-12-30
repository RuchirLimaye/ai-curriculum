# Boss Fight: Beat the Degree-12 Overfit

**Goal:** Build a leak-free `scikit-learn` `Pipeline` (`PolynomialFeatures`, `StandardScaler`, `Ridge`) on NYC Yellow Taxi `trip_distance -> fare_amount` with test RMSE `< 4.0`.

## Steps
1. Complete `build_and_evaluate` in [starter.py](starter.py).
2. Avoid fitting any scaler on `X_test`.
3. Run `python3 -m unittest boss-fight/test_boss.py`.
