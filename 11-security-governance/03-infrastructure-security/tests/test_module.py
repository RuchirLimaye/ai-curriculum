import unittest
from code.fundamentals import contains_secret
from code.implementation import validate_k8s_security_context
class TestInfraSec(unittest.TestCase):
    def test_secret_and_ctx(self):
        self.assertTrue(contains_secret("key=sk-1234567890abcdef"))
        self.assertEqual(validate_k8s_security_context({"runAsNonRoot": True, "allowPrivilegeEscalation": False}), [])
