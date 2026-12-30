import unittest
from code.fundamentals import redact_pii
from code.implementation import is_expired
class TestPrivacy(unittest.TestCase):
    def test_redact_and_ttl(self):
        self.assertEqual(redact_pii("mail alice@example.com"), "mail [EMAIL_REDACTED]")
        self.assertTrue(is_expired(100, 500, 300))
