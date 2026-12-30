import unittest
from code.fundamentals import backproject_rgbd
from code.implementation import integrate_odometry
class TestRobPerc(unittest.TestCase):
    def test_rgbd_and_odom(self):
        self.assertEqual(backproject_rgbd(420, 240, 2.0, 500, 500, 320, 240), (0.4, 0.0, 2.0))
        self.assertEqual(integrate_odometry(0.0, 0.0, 0.0, 2.0, 0.0, 0.5), (1.0, 0.0, 0.0))
