# 05 - Kubernetes: Worksheet

Setup: Python 3.12+ (no external packages required). Reference code: [solutions_code.py](solutions_code.py). Attempt every section before opening [solutions.md](solutions.md).

## Part A: Concepts
1. Why is a **`startupProbe`** critical for vLLM/vision pods that take 90+ seconds to load weights?
2. What is the difference between `readinessProbe` and `livenessProbe`?
3. Why should GPU node pools use **taints & tolerations**?
4. Why do SSE LLM streaming endpoints often fail with `504 Gateway Timeout` behind default Nginx Ingress settings?
5. How does **GitOps (Argo CD)** differ from running `kubectl apply` directly from CI?

## Part B: Coding & Manifest Validation
1. Implement `lint_k8s_deployment(manifest)` checking for `runAsNonRoot`, `startupProbe`, `readinessProbe`, `resources.limits`, and no `:latest` image tag.
2. Implement `check_gpu_pod(pod_spec)` verifying that any pod requesting `nvidia.com/gpu` also declares a GPU `toleration`.

## Part C: Debug these
1. A vLLM pod takes 120s to load weights, has `livenessProbe` with `initialDelaySeconds: 15`, and loops in `CrashLoopBackOff` forever. What happened?
2. Your new GPU pod stays `Pending` even though 3 GPU nodes are idle; `kubectl describe pod` says `node(s) had untolerated taint {nvidia.com/gpu: NoSchedule}`. What is missing?
3. Your API pod is `Running`, yet Ingress returns `502` because the Service `targetPort` is `80` while Uvicorn listens on `8000`. How do you verify and fix?

## Part D: Design
Design the Kubernetes deployment layout for [P08 - Kubernetes Deployment](../../12-projects/P08-kubernetes-deployment/README.md) (FastAPI + Qdrant StatefulSet + vLLM GPU pod + Ingress + HPA + Argo CD).

## Part E: Quick quiz
1. Kubernetes object for stateful apps like Qdrant or Postgres?
2. Probe that controls whether a Pod receives Service traffic?
3. Autoscaler that scales Pods based on queue length or custom metrics?
4. Command to revert a Deployment to its previous revision?
5. Pod status when container memory exceeds `resources.limits.memory`?
