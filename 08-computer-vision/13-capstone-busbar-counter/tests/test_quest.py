"""Unit tests for 08-computer-vision/13-capstone-busbar-counter."""
import sys
from pathlib import Path
import unittest

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import count_busbars_baseline, evaluate_counter, generate_synthetic_busbars


class TestBusbarCounterCapstone(unittest.TestCase):
    def test_empty_image_returns_zero(self):
        img = generate_synthetic_busbars(num_bars=0, noise_std=5.0, seed=1)
        self.assertEqual(count_busbars_baseline(img), 0)

    def test_exact_counts_across_range(self):
        for n in [1, 3, 5, 8, 12]:
            img = generate_synthetic_busbars(num_bars=n, noise_std=8.0, seed=n)
            self.assertEqual(count_busbars_baseline(img), n)

    def test_benchmark_batch_achieves_100_percent_accuracy(self):
        metrics = evaluate_counter([0, 2, 4, 6, 9, 11], noise_std=8.0)
        self.assertEqual(metrics["exact_accuracy"], 1.0)
        self.assertEqual(metrics["mae"], 0.0)


if __name__ == "__main__":
    unittest.main()
