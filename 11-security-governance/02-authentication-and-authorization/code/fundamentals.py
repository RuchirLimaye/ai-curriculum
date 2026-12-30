def authorize_rbac(user_roles: set[str], role_perms: dict[str, set[str]], required_perm: str) -> bool:
    return any(required_perm in role_perms.get(r, set()) for r in user_roles)
