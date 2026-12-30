import unittest
from solution.active import select_for_labeling
class TestActive(unittest.TestCase):
    def test_active_selection(self):
        picked = select_for_labeling([[0.99, 0.01], [0.5, 0.5], [0.5, 0.5]], {"g1"}, ["g2", "g1", "g3"], 2)
        self.assertEqual(picked, [2, 0])
