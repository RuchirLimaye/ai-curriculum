import unittest
from code.implementation import InMemoryDocRepo, DocumentService
class TestArch(unittest.TestCase):
    def test_dip_service(self):
        svc = DocumentService(InMemoryDocRepo())
        self.assertEqual(svc.ingest("d1", "  hello  "), "hello")
        self.assertEqual(svc.repo.get("d1"), "hello")
