import unittest
from code.implementation import kmeans
class TestClustering(unittest.TestCase):
    def test_kmeans_separates_clusters(self):
        pts = [[0.0, 0.0], [0.2, 0.1], [10.0, 10.0], [10.1, 9.9]]
        _, assign = kmeans(pts, k=2)
        self.assertEqual(assign[0], assign[1])
        self.assertEqual(assign[2], assign[3])
        self.assertNotEqual(assign[0], assign[2])
