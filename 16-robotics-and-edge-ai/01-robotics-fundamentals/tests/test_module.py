import unittest, math
from code.fundamentals import forward_kinematics_2link
from code.implementation import se2_transform
class TestRobFund(unittest.TestCase):
    def test_fk_and_se2(self):
        x, y = forward_kinematics_2link(1.0, 1.0, 0.0, math.pi / 2)
        self.assertAlmostEqual(x, 1.0, places=6)
        self.assertAlmostEqual(y, 1.0, places=6)
        T = se2_transform(2.0, 3.0, 0.0)
        self.assertEqual(T[0][2], 2.0)
