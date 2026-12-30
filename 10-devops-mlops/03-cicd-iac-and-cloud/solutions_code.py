"""Runnable reference solutions for 07-devops-mlops / 02-cicd-iac-cloud worksheet."""
from __future__ import annotations


def validate_ci_pipeline(stages: list[str]) -> list[str]:
    required = ("lint", "test", "eval_gate", "security_scan", "deploy")
    errors = [f"missing stage: {s}" for s in required if s not in stages]
    if not errors and stages.index("eval_gate") > stages.index("deploy"):
        errors.append("eval_gate must run before deploy")
    if not errors and stages.index("security_scan") > stages.index("deploy"):
        errors.append("security_scan must run before deploy")
    return errors


def check_iac_rules(resources: list[dict]) -> list[str]:
    violations: list[str] = []
    for res in resources:
        rtype = res.get("type")
        name = res.get("name", "unknown")
        if rtype == "bucket" and not res.get("encrypted", False):
            violations.append(f"bucket '{name}' is not encrypted")
        if rtype == "security_group":
            for rule in res.get("ingress", []):
                if rule.get("cidr") == "0.0.0.0/0" and rule.get("port") in (22, 5432, 6379):
                    violations.append(f"sg '{name}' exposes port {rule.get('port')} to 0.0.0.0/0")
    return violations


if __name__ == "__main__":
    assert validate_ci_pipeline(["lint", "test", "eval_gate", "security_scan", "deploy"]) == []
    assert validate_ci_pipeline(["lint", "deploy"])
    bad_iac = [
        {"type": "bucket", "name": "raw-docs", "encrypted": False},
        {"type": "security_group", "name": "db-sg", "ingress": [{"cidr": "0.0.0.0/0", "port": 5432}]},
    ]
    assert len(check_iac_rules(bad_iac)) == 2
    print("02-cicd-iac-cloud solutions_code.py: all assertions passed.")
