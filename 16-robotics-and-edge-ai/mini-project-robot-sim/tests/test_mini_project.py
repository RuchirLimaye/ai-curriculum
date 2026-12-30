import unittest
from solution.sim import step_robot_sim
class TestRobSim(unittest.TestCase):
    def test_sim(self):
        out = step_robot_sim([(0,0), (1,1)], [(5,5,1.0)], 0.5, 8.0, 10.0)
        self.assertTrue(out["collision_free"])
        self.assertTrue(out["deadline_met"])
