"""Boss Fight verification for Beam Search."""
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import decode_beam


class TestBossFightMT(unittest.TestCase):
    def test_beam_finds_better_path(self):
        def step_fn(seq: list[int]) -> np.ndarray:
            p = np.full(5, 1e-6)
            if seq == [0]:
                p[1], p[2] = 0.7, 0.3
            elif seq == [0, 1]:
                p[3] = 0.1
            elif seq == [0, 2]:
                p[3] = 0.9
            else:
                p[4] = 0.99
            return np.log(p)

        try:
            seq = decode_beam(step_fn, start_id=0, eos_id=4, beam_width=2, max_len=4)
        except NotImplementedError:
            self.skipTest("Boss fight MT starter not implemented yet")
        self.assertEqual(seq[:3], [0, 2, 3])


if __name__ == "__main__":
    unittest.main()
