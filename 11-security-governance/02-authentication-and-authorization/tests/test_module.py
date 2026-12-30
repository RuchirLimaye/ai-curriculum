import unittest
from code.fundamentals import authorize_rbac
from code.implementation import check_tenant_access
class TestAuthNAuthZ(unittest.TestCase):
    def test_rbac_and_tenant(self):
        self.assertTrue(authorize_rbac({"editor"}, {"editor": {"doc:write"}}, "doc:write"))
        self.assertFalse(check_tenant_access("t1", "t2"))
