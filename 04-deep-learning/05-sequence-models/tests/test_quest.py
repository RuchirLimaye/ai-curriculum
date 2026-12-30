"""Quest 05 tests: Vanilla RNN and LSTM agreement with PyTorch."""
import sys
from pathlib import Path
import unittest
import numpy as np
import torch
import torch.nn as nn

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import rnn_forward_scratch, lstm_forward_scratch
from src.real_tool import torch_lstm_forward


class TestSequenceModelsQuest(unittest.TestCase):
    def test_rnn_matches_pytorch(self):
        rng = np.random.default_rng(3)
        B, T, D_in, H = 2, 6, 4, 5
        x = rng.normal(size=(B, T, D_in))
        W_ih = rng.normal(size=(H, D_in))
        W_hh = rng.normal(size=(H, H))
        b_ih = rng.normal(size=(H,))
        b_hh = rng.normal(size=(H,))

        out_s, h_s = rnn_forward_scratch(x, W_ih, W_hh, b_ih, b_hh)
        rnn = nn.RNN(D_in, H, batch_first=True, dtype=torch.float64)
        with torch.no_grad():
            rnn.weight_ih_l0.copy_(torch.tensor(W_ih, dtype=torch.float64))
            rnn.weight_hh_l0.copy_(torch.tensor(W_hh, dtype=torch.float64))
            rnn.bias_ih_l0.copy_(torch.tensor(b_ih, dtype=torch.float64))
            rnn.bias_hh_l0.copy_(torch.tensor(b_hh, dtype=torch.float64))
        out_t, h_t = rnn(torch.tensor(x, dtype=torch.float64))

        self.assertTrue(np.allclose(out_s, out_t.detach().numpy(), atol=1e-7))
        self.assertTrue(np.allclose(h_s, h_t.squeeze(0).detach().numpy(), atol=1e-7))

    def test_lstm_matches_pytorch(self):
        rng = np.random.default_rng(9)
        B, T, D_in, H = 3, 7, 4, 6
        x = rng.normal(size=(B, T, D_in))
        W_ih = rng.normal(size=(4 * H, D_in))
        W_hh = rng.normal(size=(4 * H, H))
        b_ih = rng.normal(size=(4 * H,))
        b_hh = rng.normal(size=(4 * H,))

        out_s, (h_s, c_s) = lstm_forward_scratch(x, W_ih, W_hh, b_ih, b_hh)
        out_t, (h_t, c_t) = torch_lstm_forward(x, W_ih, W_hh, b_ih, b_hh)

        self.assertTrue(np.allclose(out_s, out_t, atol=1e-7))
        self.assertTrue(np.allclose(h_s, h_t, atol=1e-7))
        self.assertTrue(np.allclose(c_s, c_t, atol=1e-7))


if __name__ == "__main__":
    unittest.main()
