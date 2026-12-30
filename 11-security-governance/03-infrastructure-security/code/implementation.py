def validate_k8s_security_context(ctx: dict) -> list[str]:
    issues = []
    if not ctx.get("runAsNonRoot"):
        issues.append("runAsNonRoot must be True")
    if ctx.get("allowPrivilegeEscalation", True):
        issues.append("allowPrivilegeEscalation must be False")
    return issues
