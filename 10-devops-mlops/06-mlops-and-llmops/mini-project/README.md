# Versioned Bundle Registry, Canary & Drift Mini-Project

**Module:** 07-devops-mlops / 04 MLOps & LLMOps | **Needs:** Python 3.12+ (zero external packages required; optional `pytest`, `mlflow`, `evidently` in `requirements.txt`)

## Goal
Manage atomic AI release bundles `(model, prompt_version, embedding_model, index_version)`, evaluate canary rollouts with automatic rollback, and compute Population Stability Index (PSI) drift signals.

## Files
| File | Purpose |
|---|---|
| `mlops_lab/registry.py` | `ReleaseBundle`, `BundleRegistry` (atomic promote + rollback), `evaluate_canary`, `population_stability_index` |
| `mlops_lab/__main__.py` | Runnable CLI demo (`python3 -m mlops_lab demo`) |
| `tests/test_mlops.py` | 4 unit tests (bundle promote/rollback, canary auto-rollback, PSI drift detection) |

## Run
```bash
cd 07-devops-mlops/04-mlops-llmops/mini-project
python3 -m mlops_lab demo
python3 -m unittest discover -s tests -v
```
