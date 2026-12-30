# 05 - Kubernetes: Solutions

Runnable reference solutions for Part B are in [solutions_code.py](solutions_code.py) (`python3 solutions_code.py`).

## Part A: Concepts
1. **`startupProbe`:** Disables liveness/readiness checks until the model finishes loading; otherwise `livenessProbe` kills the container mid-load.
2. **`readiness` vs `liveness`:** `readinessProbe` removes the pod from Service endpoints when unready (no traffic); `livenessProbe` restarts the container when deadlocked.
3. **GPU taints/tolerations:** Keeps cheap CPU APIs/workers off expensive GPU nodes so only pods that tolerate the GPU taint schedule there.
4. **SSE `504`:** Default Ingress read timeouts (`60s`) cut off long streaming generations; raise `proxy-read-timeout` to `300s+`.
5. **GitOps:** Argo CD continuously reconciles cluster state from a Git repo (auditable, self-healing against drift), rather than imperative CI `kubectl apply`.

## Part B: Coding & Manifest Validation
See [solutions_code.py](solutions_code.py).

## Part C: Debug these
1. **120s load + 15s liveness:** Add a `startupProbe` (e.g., `periodSeconds: 10, failureThreshold: 24` = 240s budget) before liveness begins.
2. **Untolerated GPU taint:** Add `tolerations: [{key: "nvidia.com/gpu", operator: "Exists", effect: "NoSchedule"}]` to the pod spec.
3. **`502` port mismatch:** Run `kubectl describe svc` / `endpoints` and update `targetPort: 8000` to match container `containerPort: 8000`.

## Part D: Design
- CPU node pool: FastAPI (`Deployment`, HPA, `readinessProbe`), Redis/workers.
- StatefulSet: Qdrant with `PVC` + `NetworkPolicy`.
- GPU node pool (tainted): vLLM (`nvidia.com/gpu: 1`, `startupProbe`, `PVC` HF cache).
- Helm chart + Argo CD sync + Prometheus/DCGM alerts.

## Part E: Quick quiz
1. `StatefulSet`.
2. `readinessProbe`.
3. `HPA` / `KEDA`.
4. `kubectl rollout undo deployment/<name>`.
5. `OOMKilled`.
