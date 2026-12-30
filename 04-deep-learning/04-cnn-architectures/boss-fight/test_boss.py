"""Boss Fight verification for Arcade A4 Digit Recognizer."""
import sys
import unittest
from pathlib import Path
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(Path(__file__).resolve().parent))
from starter import train_digit_cnn


class TestBossFightCNN(unittest.TestCase):
    def test_digit_cnn_accuracy(self):
        digits = load_digits()
        X = digits.images / 16.0
        y = digits.target
        X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)
        try:
            acc = train_digit_cnn(X_tr, y_tr, X_te, y_te)
        except NotImplementedError:
            self.skipTest("Boss fight CNN starter not implemented yet")
        self.assertGreaterEqual(acc, 0.95)


if __name__ == "__main__":
    unittest.main()
