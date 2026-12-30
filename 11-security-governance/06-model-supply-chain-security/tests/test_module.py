import unittest, hashlib
from code.fundamentals import is_safe_model_format
from code.implementation import verify_sha256
class TestSupplyChain(unittest.TestCase):
    def test_format_and_digest(self):
        self.assertFalse(is_safe_model_format("model.pkl"))
        self.assertTrue(is_safe_model_format("weights.safetensors"))
        digest = hashlib.sha256(b"weights").hexdigest()
        self.assertTrue(verify_sha256(b"weights", digest))
