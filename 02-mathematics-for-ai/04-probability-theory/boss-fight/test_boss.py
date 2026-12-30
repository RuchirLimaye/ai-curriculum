"""Boss Fight (Arcade A1) verification (passes once starter.py is implemented)."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import BayesianNumberBot


def play_noisy_game(secret: int, noise: float = 0.15, seed: int = 0, max_turns: int = 30) -> int:
    rng = np.random.default_rng(seed)
    bot = BayesianNumberBot(n_max=100, noise=noise)
    for turn in range(1, max_turns + 1):
        guess = bot.next_guess()
        if guess == secret:
            return turn
        true_hint = "higher" if secret > guess else "lower"
        if rng.random() < noise:
            hint = "lower" if true_hint == "higher" else "higher"
        else:
            hint = true_hint
        bot.update(guess, hint)
    return max_turns + 1


class TestBossFight(unittest.TestCase):
    def test_bayesian_bot_beats_noisy_oracle(self):
        try:
            turns = [play_noisy_game(secret=s, noise=0.15, seed=s) for s in [7, 23, 42, 68, 91]]
        except NotImplementedError:
            self.skipTest("Boss fight starter not implemented yet")
        self.assertLessEqual(np.mean(turns), 18.0)


if __name__ == "__main__":
    unittest.main()
