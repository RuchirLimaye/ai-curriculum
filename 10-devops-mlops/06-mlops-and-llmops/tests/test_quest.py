"""Quest 06 tests: ModelRegistry rollback, shadow eval, canary decision, and PSI drift."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import (
    ModelRegistry,
    canary_rollout_decision,
    population_stability_index,
    shadow_route_eval,
)


class TestMLOpsQuest(unittest.TestCase):
    def test_registry_promote_and_rollback(self):
        reg = ModelRegistry()
        reg.register("v1", code_sha="abc111", data_version="dvc:v1", metrics={"f1": 0.88})
        reg.register("v2", code_sha="def222", data_version="dvc:v2", metrics={"f1": 0.91})

        reg.promote("v1")
        self.assertEqual(reg.active_production().version, "v1")

        reg.promote("v2")
        self.assertEqual(reg.active_production().version, "v2")

        rolled = reg.rollback()
        self.assertEqual(rolled.version, "v1")
        self.assertEqual(reg.active_production().version, "v1")

    def test_shadow_route_preserves_prod_and_tracks_divergence(self):
        prod_fn = lambda x: 2.0 * x
        def shadow_fn(x):
            if x == 3:
                raise RuntimeError("shadow timeout")
            return 2.0 * x + (0.5 if x == 2 else 0.0)

        res = shadow_route_eval(prod_fn, shadow_fn, inputs=[1, 2, 3, 4], tolerance=0.05)
        self.assertEqual(res["prod_outputs"], [2.0, 4.0, 6.0, 8.0])
        self.assertAlmostEqual(res["divergence_rate"], 0.25)
        self.assertAlmostEqual(res["shadow_error_rate"], 0.25)

    def test_canary_rollout_decision_promote_and_rollback(self):
        baseline = {"error_rate": 0.005, "p99_ms": 110.0, "accuracy": 0.90}
        good_canary = {"error_rate": 0.008, "p99_ms": 130.0, "accuracy": 0.91}
        bad_canary = {"error_rate": 0.04, "p99_ms": 250.0, "accuracy": 0.84}

        self.assertEqual(canary_rollout_decision(baseline, good_canary)["decision"], "promote")
        bad_res = canary_rollout_decision(baseline, bad_canary)
        self.assertEqual(bad_res["decision"], "rollback")
        self.assertIn("error_rate_exceeded", bad_res["reasons"])
        self.assertIn("p99_latency_exceeded", bad_res["reasons"])
        self.assertIn("accuracy_regression", bad_res["reasons"])

    def test_psi_detects_prediction_drift(self):
        rng = np.random.default_rng(7)
        train_preds = rng.uniform(0.0, 1.0, size=500)
        drifted_preds = np.clip(train_preds + 0.35, 0.0, 1.0)
        self.assertGreater(population_stability_index(train_preds, drifted_preds), 0.25)


if __name__ == "__main__":
    unittest.main()
