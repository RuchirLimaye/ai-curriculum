import unittest
from code.fundamentals import is_collision_2d
from code.implementation import check_path_collision_free
class TestPlanning(unittest.TestCase):
    def test_collision(self):
        self.assertTrue(is_collision_2d((4.0, 0.0), [(5.0, 0.0, 1.0)], 0.5))
        self.assertTrue(check_path_collision_free([(0,0), (2,2)], [(5,5,1.0)], 0.5))
