from .fundamentals import authorize_rbac
from .implementation import check_tenant_access
if __name__ == "__main__":
    print({"rbac": authorize_rbac({"editor"}, {"editor": {"doc:write"}}, "doc:write"), "same_tenant": check_tenant_access("t1", "t1")})
