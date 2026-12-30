import unittest
from code.fundamentals import dot, l2_norm, cosine_similarity, matmul
from code.implementation import project, power_iteration, is_positive_definite_2x2

class TestLinearAlgebra(unittest.TestCase):
    def test_dot_cosine_and_edge_cases(self):
        self.assertAlmostEqual(cosine_similarity([1.0, 0.0], [0.0, 1.0]), 0.0)
        self.assertAlmostEqual(cosine_similarity([0.6, 0.8], [0.6, 0.8]), 1.0)
        for bad in [[0.0, 0.0], [float("nan"), 1.0], [float("inf"), 0.0]]:
            with self.assertRaises(ValueError):
                cosine_similarity(bad, [1.0, 0.0])

    def test_matmul_validation(self):
        self.assertEqual(matmul([[1, 2]], [[3], [4]]), [[11]])
        for bad_a, bad_b in [([], [[1]]), ([[1, 2]], [[3, 4]]), ([[1, 2], [3]], [[1], [2]])]:
            with self.assertRaises(ValueError):
                matmul(bad_a, bad_b)

    def test_power_iteration_and_pd(self):
        A = [[3.0, 1.0], [1.0, 3.0]]
        eig, _ = power_iteration(A)
        self.assertAlmostEqual(eig, 4.0, places=5)
        self.assertTrue(is_positive_definite_2x2(A))
        self.assertFalse(is_positive_definite_2x2([[1.0, 2.0], [2.0, 1.0]]))
        with self.assertRaises(ValueError):
            power_iteration([[1.0, 2.0]])

    def test_project(self):
        self.assertEqual(project([3.0, 4.0], [1.0, 0.0]), [3.0, 0.0])
        with self.assertRaises(ValueError):
            project([1.0, 2.0], [0.0, 0.0])
