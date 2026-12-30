"""Runnable reference solutions for 07-devops-mlops / 05-kubernetes worksheet."""
from __future__ import annotations


def lint_k8s_deployment(spec: dict) -> list[str]:
    errors: list[str] = []
    if not spec.get("run_as_non_root", False):
        errors.append("missing securityContext.runAsNonRoot=true")
    if ":latest" in spec.get("image", ""):
        errors.append("mutable ':latest' image tag")
    for probe in ("startup_probe", "readiness_probe"):
        if not spec.get(probe):
            errors.append(f"missing {probe}")
    if not spec.get("memory_limit"):
        errors.append("missing resources.limits.memory")
    return errors


def check_gpu_pod(spec: dict) -> bool:
    if spec.get("gpu_limit", 0) > 0:
        return bool(spec.get("has_gpu_toleration", False))
    return True


if __name__ == "__main__":
    good = {
        "run_as_non_root": True,
        "image": "ghcr.io/org/api:sha-1234",
        "startup_probe": True,
        "readiness_probe": True,
        "memory_limit": "512Mi",
    }
    assert lint_k8s_deployment(good) == []
    assert len(lint_k8s_deployment({"image": "api:latest"})) == 5
    assert not check_gpu_pod({"gpu_limit": 1, "has_gpu_toleration": False})
    assert check_gpu_pod({"gpu_limit": 1, "has_gpu_toleration": True})
    print("05-kubernetes solutions_code.py: all assertions passed.")
