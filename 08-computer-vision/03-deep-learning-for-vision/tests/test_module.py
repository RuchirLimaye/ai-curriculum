import unittest
from code.fundamentals import receptive_field
class TestDLVision(unittest.TestCase):
    def test_receptive_field(self):
        self.assertEqual(receptive_field([(3, 1), (3, 1)]), 5)
        self.assertEqual(receptive_field([(3, 2), (3, 1)]), 7)
