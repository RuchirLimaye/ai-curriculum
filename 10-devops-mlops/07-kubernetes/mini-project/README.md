# Kubernetes AI Manifest Linter Mini-Project

**Module:** 07-devops-mlops / 05 Kubernetes | **Needs:** Python 3.12+ (zero external packages required; optional `pytest`, `pyyaml` in `requirements.txt`)

## Goal
Validate AI Kubernetes Deployment manifests offline without needing a live cluster: verify `runAsNonRoot`, `startupProbe`, `readinessProbe`, `livenessProbe`, `resources.limits`, immutable image tags, and GPU tolerations when `nvidia.com/gpu` is requested.

## Files
| File | Purpose |
|---|---|
| `deployment.example.yaml` | Reference GPU/API Kubernetes Deployment manifest |
| `k8s_lab/linter.py` | `lint_manifest_text` (checks probes, non-root, limits, immutable tag, GPU toleration) |
| `k8s_lab/__main__.py` | Runnable CLI demo (`python3 -m k8s_lab demo`) |
| `tests/test_k8s.py` | 4 unit tests (example manifest passes, missing probes/non-root, `:latest` tag, GPU without toleration) |

## Run
```bash
cd 07-devops-mlops/05-kubernetes/mini-project
python3 -m k8s_lab demo
python3 -m unittest discover -s tests -v
```
