# 02 - AuthN/AuthZ — Worked Examples

`authorize_rbac({"editor"}, {"editor": {"doc:write"}}, "doc:write")` -> `True`; `check_tenant_access("t1", "t2")` -> `False`.
