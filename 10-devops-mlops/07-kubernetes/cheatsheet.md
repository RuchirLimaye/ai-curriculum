# 05 - Kubernetes: Cheatsheet

## Essential `kubectl`
```bash
kubectl get pods -A
kubectl describe pod <pod>            # check Pending / ImagePullBackOff / events
kubectl logs -f <pod> --previous      # crash logs before restart
kubectl rollout status deploy/api
kubectl rollout undo deploy/api       # instant rollback
```

## AI pod checklist
- `startupProbe` for slow model loads (so `livenessProbe` doesn't kill it early).
- `readinessProbe` on `/readyz` (traffic gate).
- `resources.requests` + `resources.limits` (including `nvidia.com/gpu: 1` + `tolerations`).
- `securityContext: runAsNonRoot: true`.
- Immutable `image: repo/app:sha-...` (never `:latest`).
- Ingress timeout `>= 300s` for SSE streaming endpoints.
