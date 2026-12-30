"""Quest 01 tests: finite-difference gradient check, XOR accuracy, and scratch == PyTorch."""
import sys
from pathlib import Path
import unittest
import numpy as np
import torch
import torch.nn as nn

MODULE_DIR = Path(__file__).resolve().parent.parent
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from src.scratch import mlp_forward_and_loss, mlp_backward, train_xor_scratch
from src.real_tool import make_torch_mlp


class TestNeuralNetQuest(unittest.TestCase):
    def test_gradients_match_finite_difference(self):
        rng = np.random.default_rng(11)
        X = rng.normal(size=(5, 2))
        y = np.array([[0], [1], [0], [1], [1]], dtype=float)
        W1 = rng.normal(size=(2, 3))
        b1 = rng.normal(size=3)
        W2 = rng.normal(size=(3, 1))
        b2 = rng.normal(size=1)

        _, cache = mlp_forward_and_loss(X, y, W1, b1, W2, b2)
        dW1, db1, dW2, db2 = mlp_backward(cache, y, W2)

        eps = 1e-6
        for i in range(W1.shape[0]):
            for j in range(W1.shape[1]):
                Wp, Wm = W1.copy(), W1.copy()
                Wp[i, j] += eps
                Wm[i, j] -= eps
                lp, _ = mlp_forward_and_loss(X, y, Wp, b1, W2, b2)
                lm, _ = mlp_forward_and_loss(X, y, Wm, b1, W2, b2)
                self.assertAlmostEqual(dW1[i, j], (lp - lm) / (2 * eps), places=5)

    def test_scratch_solves_xor(self):
        preds, _ = train_xor_scratch()
        self.assertEqual(preds.tolist(), [0, 1, 1, 0])

    def test_scratch_matches_pytorch_loss_and_grads(self):
        rng = np.random.default_rng(3)
        X = rng.normal(size=(6, 2))
        y = np.array([[0], [1], [1], [0], [1], [0]], dtype=float)
        W1 = rng.normal(size=(2, 4))
        b1 = rng.normal(size=4)
        W2 = rng.normal(size=(4, 1))
        b2 = rng.normal(size=1)

        loss_s, cache = mlp_forward_and_loss(X, y, W1, b1, W2, b2)
        dW1_s, _, dW2_s, _ = mlp_backward(cache, y, W2)

        net = make_torch_mlp(W1, b1, W2, b2)
        loss_t = nn.BCEWithLogitsLoss()(net(torch.tensor(X, dtype=torch.float64)), torch.tensor(y, dtype=torch.float64))
        loss_t.backward()

        self.assertAlmostEqual(loss_s, float(loss_t.item()), places=6)
        self.assertTrue(np.allclose(dW1_s.T, net[0].weight.grad.numpy(), atol=1e-6))
        self.assertTrue(np.allclose(dW2_s.T, net[2].weight.grad.numpy(), atol=1e-6))


if __name__ == "__main__":
    unittest.main()
