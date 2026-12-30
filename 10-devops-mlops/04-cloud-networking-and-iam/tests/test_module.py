import unittest
from code.fundamentals import cidr_total_ips
from code.implementation import evaluate_iam
class TestCloudNetIAM(unittest.TestCase):
    def test_cidr_and_iam(self):
        self.assertEqual(cidr_total_ips(24), 256)
        self.assertFalse(evaluate_iam({"s3:GetObject"}, {"s3:GetObject"}, "s3:GetObject"))
        self.assertTrue(evaluate_iam({"s3:GetObject"}, set(), "s3:GetObject"))
