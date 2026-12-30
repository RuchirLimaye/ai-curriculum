import unittest
from code.fundamentals import qos_compatible
from code.implementation import LifecycleNode
class TestROS2(unittest.TestCase):
    def test_qos_and_lifecycle(self):
        self.assertFalse(qos_compatible("BEST_EFFORT", "RELIABLE"))
        self.assertTrue(qos_compatible("RELIABLE", "BEST_EFFORT"))
        n = LifecycleNode(); n.configure(); n.activate()
        self.assertEqual(n.state, "active")
