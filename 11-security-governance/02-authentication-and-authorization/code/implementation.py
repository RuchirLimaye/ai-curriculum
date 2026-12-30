def check_tenant_access(token_tenant: str, resource_tenant: str) -> bool:
    if not token_tenant or not resource_tenant:
        return False
    return token_tenant == resource_tenant
