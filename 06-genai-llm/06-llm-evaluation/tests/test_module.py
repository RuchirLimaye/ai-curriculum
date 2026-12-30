import unittest
from code.fundamentals import cohen_kappa
from code.implementation import position_debiased_verdict
class TestLLMEval(unittest.TestCase):
    def test_kappa_and_debias(self):
        self.assertAlmostEqual(cohen_kappa([1, 0, 1, 0], [1, 0, 1, 0]), 1.0)
        self.assertEqual(position_debiased_verdict("A", "B"), "A")
        self.assertEqual(position_debiased_verdict("A", "A"), "tie")

from code.implementation import faithfulness_rate, hallucination_rate
class TestGroundingEval(unittest.TestCase):
    def test_faithfulness_and_hallucination(self):
        self.assertAlmostEqual(faithfulness_rate(4, 5), 0.8)
        self.assertAlmostEqual(hallucination_rate(4, 5), 0.2)
        self.assertAlmostEqual(faithfulness_rate(0, 0), 1.0)
