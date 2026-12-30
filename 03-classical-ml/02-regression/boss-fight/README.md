# Boss Fight (Arcade A2): The Taxi Tip Oracle

**Goal:** Build a leak-free `scikit-learn` `Pipeline` (`StandardScaler` + `Ridge`) on NYC Yellow Taxi credit-card trips (`2017_Yellow_Taxi_Trip_Data.csv`) with test RMSE `< 2.50`.

## PACE Plan
1. **Plan:** Define the prediction moment (trip ends, before tip is entered). Drop `total_amount` (leakage!).
2. **Analyze:** Filter to `payment_type == 1`, `fare_amount > 0`, `trip_distance > 0`.
3. **Construct:** Complete `build_and_evaluate` in [starter.py](starter.py).
4. **Execute:** Run `python3 -m unittest boss-fight/test_boss.py` and write a 1-page Model Card.

## Rubric (40 XP)
- Correctness & passing tests (15 XP)
- Leakage & data-quirk catch (10 XP)
- Break-it experiments write-up (10 XP)
- Clean code & Model Card (5 XP)
