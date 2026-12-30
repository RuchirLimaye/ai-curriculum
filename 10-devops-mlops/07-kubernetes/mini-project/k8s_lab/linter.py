from __future__ import annotations


def lint_manifest_text(yaml_text: str) -> list[str]:
    errors: list[str] = []
    if "runAsNonRoot: true" not in yaml_text:
        errors.append("missing securityContext 'runAsNonRoot: true'")
    if ":latest" in yaml_text:
        errors.append("mutable ':latest' image tag detected")
    for probe in ("startupProbe:", "readinessProbe:", "livenessProbe:"):
        if probe not in yaml_text:
            errors.append(f"missing {probe[:-1]}")
    if "limits:" not in yaml_text or "memory:" not in yaml_text:
        errors.append("missing resources.limits.memory")
    if "nvidia.com/gpu:" in yaml_text and "tolerations:" not in yaml_text:
        errors.append("GPU requested without matching tolerations")
    return errors
