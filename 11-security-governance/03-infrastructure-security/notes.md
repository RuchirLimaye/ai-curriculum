# 03 - Infrastructure Security — Notes

## 1. Problem Statement
Harden containers, TLS transport, and secrets management.

## 2. Prerequisites
[10-devops-mlops/02-docker](../../10-devops-mlops/02-docker/notes.md)

## 3. Intuitive Explanation
Never bake secrets into Docker images or commit them to Git. Run containers as non-root with read-only root filesystems and drop Linux capabilities.

## 4. Formal Definition
- **Least-privilege container:** `USER nonroot`, `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`.

## 5. Mathematical Derivation
Secret scanning catches high-entropy/prefixed tokens (`sk-...`, `AKIA...`) in pre-commit and CI.

### Detailed Mechanics
1. **Defense in Depth:** Combine non-root containers, read-only rootfs, network policies, TLS 1.3, and automated secret scanning.

## 6. Worked Examples
A regex/prefix scanner flags `sk-proj-abc123...` before `git push`.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
Kubernetes Pod Security Standards, TLS 1.3 termination, secret rotation.

## 9. Limitations & Failure Modes
Secrets leaked in Docker build layers (`ARG`/`ENV`) persist in image history.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
CIS Docker & Kubernetes Benchmarks; NIST SP 800-190.
