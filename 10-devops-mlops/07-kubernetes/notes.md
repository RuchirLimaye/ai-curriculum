# 05 - Kubernetes for AI Workloads: Notes

> **Prerequisites:** [01-docker](../02-docker/notes.md), [02-cicd-iac-cloud](../03-cicd-iac-and-cloud/notes.md).  
> **Companion assets:** [Cheatsheet](cheatsheet.md) · [Worksheet](worksheet.md) · [Solutions](solutions.md) · [Mini-project](mini-project/README.md)  
> **Leads to:** [P08 - Kubernetes Deployment](../../12-projects/P08-kubernetes-deployment/README.md)

## Contents
1. Core Kubernetes objects
2. Architecture & request routing
3. AI-on-Kubernetes: GPUs, slow model loads & autoscaling
4. Packaging & GitOps (Helm, Kustomize, Argo CD)
5. Security & reliability (RBAC, NetworkPolicy, PDB)
6. Debugging cheatsheet (`CrashLoopBackOff`, `Pending`, `OOMKilled`, `504`)

---

## 1. Core Kubernetes objects [Must]

| Object | Purpose |
|---|---|
| **Pod** | Smallest schedulable unit (1+ containers sharing network/storage) |
| **Deployment** | Stateless apps (`api`, `worker`) with rolling updates & `rollout undo` |
| **StatefulSet** | Stateful stores (`Qdrant`, `Postgres`) with stable DNS & `PVC` |
| **DaemonSet** | Per-node agents (log collector, NVIDIA `dcgm-exporter`) |
| **Job / CronJob** | Batch ingestion, re-indexing, scheduled evals |
| **Service / Ingress** | Stable ClusterIP DNS + HTTP/TLS routing (set long timeouts for SSE!) |
| **ConfigMap / Secret** | Non-sensitive config vs credentials (prefer External Secrets / Vault in prod) |
| **PVC** | PersistentVolumeClaim for DBs and cached model weights |
| **Probes** | `startupProbe` (slow model load), `readinessProbe` (traffic), `livenessProbe` (restart stuck pod) |
| **HPA / KEDA** | Horizontal Pod Autoscaler on CPU, RPS, queue depth, or GPU metrics |

---

## 2. Architecture

```mermaid
flowchart TB
    ING[Ingress / Gateway API] --> SVC[Service] --> P1[API Pod]
    subgraph N1[CPU Node Pool]
        P1
        P2[Ingest Worker Pod]
    end
    subgraph N2[GPU Node Pool - tainted]
        P3[vLLM Pod<br/>nvidia.com/gpu: 1]
    end
    P1 --> P3
```

---

## 3. AI-on-Kubernetes specifics [Must]
- **GPU scheduling:** Install NVIDIA GPU Operator / device plugin; request `resources.limits["nvidia.com/gpu"]: 1`, set `nodeSelector` + `tolerations` so CPU pods don't steal expensive GPU nodes.
- **Slow model startup:** A `15 GB` model takes minutes to load into VRAM. Without a **`startupProbe`** (`failureThreshold: 30, periodSeconds: 10`), the `livenessProbe` kills the pod mid-load in an endless `CrashLoopBackOff`!
- **Model weight caching:** Mount a `PVC` (or node-local cache) at `/root/.cache/huggingface` so pod restarts don't re-download 15–140 GB.
- **SSE streaming timeouts:** Increase Ingress proxy read timeouts (e.g., `proxy-read-timeout: "300"`) so long LLM streams aren't cut off at 60s with a `504`.

---

## 4. Packaging & GitOps [Should]
- **Helm / Kustomize:** Parameterize `values-dev.yaml` vs `values-prod.yaml` (replicas, GPU counts, resource limits).
- **Argo CD / Flux:** GitOps controller watches the manifests repo; CI updates the image SHA tag in Git, Argo CD syncs to the cluster declaratively.

---

## 5. Security & reliability [Must]
- **Pod security:** Run as non-root (`runAsNonRoot: true`), drop Linux capabilities, set `readOnlyRootFilesystem: true` where possible.
- **NetworkPolicy:** Restrict DB/vector DB pods so only `api` and `worker` namespaces/labels can connect.
- **Resource requests/limits + PDB:** Always set `requests` (for scheduler) and `limits` (prevent noisy-neighbor OOM), plus a `PodDisruptionBudget` (`minAvailable: 1`) for zero-downtime node upgrades.

---

## 6. Debugging cheatsheet

| Symptom | First command & likely cause |
|---|---|
| `ImagePullBackOff` | `kubectl describe pod` -> wrong image tag or missing `imagePullSecret` |
| `CrashLoopBackOff` | `kubectl logs --previous` -> app crash, missing env var, or `livenessProbe` killing slow model load |
| `Pending` | `kubectl describe pod` -> insufficient CPU/GPU, missing `toleration`, or unbound `PVC` |
| `OOMKilled` (`137`) | Raise memory limit or lower batch size / `max_num_seqs` |
| `502 / 504` via Ingress | Readiness probe failing, wrong Service `targetPort`, or Ingress 60s timeout cutting off SSE |

---

## Checklist
- [ ] Write a Deployment with `startupProbe`, `readinessProbe`, `livenessProbe`, `requests/limits`, and `runAsNonRoot`
- [ ] Configure GPU `limits` + `tolerations` and long Ingress timeouts for SSE
- [ ] Practice `kubectl get/describe/logs/rollout status/rollout undo` on `kind` or `minikube` when available
