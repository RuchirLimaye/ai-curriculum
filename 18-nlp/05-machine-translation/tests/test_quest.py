"""Quest 05 tests: attention weights, beam search vs greedy, and PyTorch Seq2Seq."""
import sys
from pathlib import Path
import unittest
import numpy as np

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import attention_step, beam_search
from src.real_tool import train_toy_mt


class TestMachineTranslationQuest(unittest.TestCase):
    def test_attention_weights_sum_to_one(self):
        enc = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
        dec = np.array([1.0, 0.0])
        ctx, w = attention_step(dec, enc)
        self.assertAlmostEqual(float(np.sum(w)), 1.0, places=6)
        self.assertEqual(ctx.shape, (2,))

    def test_beam_search_beats_greedy(self):
        # Vocab: 0=<BOS>, 1=le, 2=la, 3=chat, 4=maison, 5=<EOS>
        def step_fn(seq: list[int]) -> np.ndarray:
            probs = np.full(6, 1e-6)
            if seq == [0]:
                probs[1], probs[2] = 0.6, 0.4
            elif seq == [0, 1]:
                probs[3] = 0.2
            elif seq == [0, 2]:
                probs[4] = 0.8
            else:
                probs[5] = 0.99
            return np.log(probs)

        greedy_seq, _ = beam_search(step_fn, start_id=0, eos_id=5, beam_width=1, max_len=3)
        beam_seq, _ = beam_search(step_fn, start_id=0, eos_id=5, beam_width=2, max_len=3)
        self.assertEqual(greedy_seq[:2], [0, 1])
        self.assertEqual(beam_seq[:3], [0, 2, 4])

    def test_torch_seq2seq_loss_decreases(self):
        _, _, _, losses = train_toy_mt(epochs=25)
        self.assertLess(losses[-1], losses[0])


if __name__ == "__main__":
    unittest.main()
