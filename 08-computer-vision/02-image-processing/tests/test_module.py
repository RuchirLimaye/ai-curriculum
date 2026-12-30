import unittest
from code.fundamentals import project_pinhole
from code.implementation import apply_homography
class TestImgProc(unittest.TestCase):
    def test_pinhole_and_homography(self):
        self.assertEqual(project_pinhole(1.0, 0.5, 2.0, 500.0, 500.0, 320.0, 240.0), (570.0, 365.0))
        I = [[1.0, 0.0, 10.0], [0.0, 1.0, 20.0], [0.0, 0.0, 1.0]]
        self.assertEqual(apply_homography(I, 5.0, 7.0), (15.0, 27.0))
