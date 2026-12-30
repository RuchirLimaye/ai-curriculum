import unittest
from code.fundamentals import train_val_test_split
from code.implementation import majority_baseline
class TestMLFund(unittest.TestCase):
    def test_split_and_baseline(self):
        tr, va, te = train_val_test_split(list(range(20)))
        self.assertEqual(len(tr) + len(va) + len(te), 20)
        self.assertEqual(majority_baseline([1, 0, 1, 1]), 1)
