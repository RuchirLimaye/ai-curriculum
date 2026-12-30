import unittest
from code.fundamentals import is_public_ip
from code.implementation import safe_join
class TestAppSec(unittest.TestCase):
    def test_ssrf_and_traversal(self):
        self.assertFalse(is_public_ip("169.254.169.254"))
        self.assertTrue(is_public_ip("8.8.8.8"))
        with self.assertRaises(ValueError):
            safe_join("/tmp/uploads", "../../etc/passwd")
