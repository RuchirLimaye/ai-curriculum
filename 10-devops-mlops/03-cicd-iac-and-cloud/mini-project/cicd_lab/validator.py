from __future__ import annotations

from typing import Sequence


def validate_workflow_text(yaml_text: str) -> list[str]:
    errors: list[str] = []
    lowered = yaml_text.lower()
    if "id-token: write" not in lowered:
        errors.append("missing OIDC permission 'id-token: write'")
    if "aws_secret_access_key" in lowered:
        errors.append("static AWS_SECRET_ACCESS_KEY detected; use OIDC instead")
    if ":latest" in lowered:
        errors.append("mutable ':latest' tag detected; use immutable git SHA tag")
    for required_step in ("pytest", "eval", "trivy"):
        if required_step not in lowered:
            errors.append(f"missing required CI step/tool: {required_step}")
    return errors


def check_iac_policy(resources: Sequence[dict]) -> list[str]:
    violations: list[str] = []
    for res in resources:
        rtype = res.get("type")
        name = res.get("name", "unnamed")
        if rtype == "bucket":
            if not res.get("encrypted", False):
                violations.append(f"bucket '{name}': encryption disabled")
            if res.get("public_access", False):
                violations.append(f"bucket '{name}': public access enabled")
        elif rtype == "security_group":
            for rule in res.get("ingress", []):
                if rule.get("cidr") == "0.0.0.0/0" and rule.get("port") in (22, 5432, 6379):
                    violations.append(f"sg '{name}': port {rule.get('port')} open to 0.0.0.0/0")
    return violations
