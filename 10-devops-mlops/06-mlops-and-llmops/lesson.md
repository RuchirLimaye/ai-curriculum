# Quest 06: MLOps & LLMOps Lifecycle 🚀

> **Chapter:** DevOps, Cloud, MLOps & GPU Infrastructure · **XP:** 100 · **Time:** ~4 hours  
> **Prerequisites:** `10-devops-mlops/05-observability-and-cost`, `10-devops-mlops/03-cicd-iac-and-cloud`  
> **Sources:** `_sources/_converted/learnings/08_MLOps_and_Deployment.md` (§1–6, §10–13, Part 2 §3–5)

---

## 1. 🎯 The Hook: `Model = Code + Data + Weights`

In software engineering, `git checkout <sha>` reproduces yesterday's build. In ML and LLMOps, checking out code isn't enough—if the training dataset, feature transformation, prompt template, or embedding index changed, you get a completely different system. And when a new model ships, a bad rollout can corrupt recommendations or blow up latency before anyone notices.

Today you'll build a **versioned Model Registry with instant rollback**, a **Shadow Deployment evaluator**, a **Canary Rollout gate**, and a **PSI drift check** from scratch.

---

## 2. 🧸 Toy World: Deployment & Versioning Strategies

| Strategy | Traffic Served | Risk | Best For |
|---|---|---|---|
| **Shadow** | 100% Old (New runs silently) | Very Low | Testing new model/prompt on live traffic |
| **Canary** | 90–95% Old, 5–10% New | Medium | Gradual rollout with auto-rollback |
| **Blue-Green** | 100% switch after validation | Low | Zero-downtime cutover + instant rollback |
| **A/B Test** | Split by user/session | Medium | Measuring business KPIs (CTR, conversion) |

---

## 3. ✋ Unplugged: Rollback & Shadow Math by Hand

1. **Lineage Check:** `v1` trained on `(code=abc123, data=dvc:v3)` has `val_f1=0.88`. `v2` trained on `(code=def456, data=dvc:v5)` has `val_f1=0.91` offline, but in canary its `error_rate=0.04` exceeds `max_error_rate=0.02`. **Decision:** `rollback` to `v1` immediately.
2. **Shadow Mode:** 100 live requests hit `prod_fn` and `shadow_fn` in parallel. Users *only* see `prod_fn` outputs; `shadow_fn` divergences (`|prod - shadow| > tolerance`) and errors are logged for offline triage.

---

## 4. 🔨 Build It From Scratch (Track A)

See [src/scratch.py](src/scratch.py):
- `ModelRegistry` — tracks `(version, code_sha, data_version, metrics, stage)` with `register`, `promote`, `rollback`, and `active_production`.
- `shadow_route_eval(prod_fn, shadow_fn, inputs, tolerance=0.05)` — serves production outputs unchanged while measuring shadow divergence and shadow failure rate.
- `canary_rollout_decision(baseline_metrics, canary_metrics, max_error_rate=0.02, max_p99_ms=200.0)` — returns `"promote"` or `"rollback"` with reasons.
- `population_stability_index(expected, actual, bins=10, eps=1e-6)` — detects feature/prediction drift triggering retraining.

---

## 5. 🏭 Real-World Production Stack (Track B)

In production MLOps/LLMOps:
- **Data & Feature Lineage:** DVC / LakeFS / Delta Lake version datasets; an **Offline + Online Feature Store** (e.g., Feast with S3 + Redis) guarantees training-serving consistency.
- **Registry & Orchestration:** MLflow / Weights & Biases track hyperparameters, metrics, and artifacts (`Staging → Production`); Airflow / Kubeflow / Prefect orchestrate `Ingestion → Preprocessing → Training → Eval → Deploy`.
- **LLM Bundle Versioning:** Log `(model_id, prompt_version, chunker_version, embedding_model, index_alias)` on every trace so any regression can be bisected and rolled back in seconds.

---

## 6. 💥 Break It! (3 Failure Experiments)

1. **Training-Serving Skew:** Offline training uses `fillna(0)` while online inference uses `fillna(mean)`. Accuracy collapses silently—fix by sharing feature-store transforms.
2. **Unversioned Dataset Overwrite:** Re-run `train.py` after `train.csv` is overwritten in place. You can no longer reproduce `v1`—fix by pinning `data_version` in the registry.
3. **Feedback Loop Amplification:** A recommender only logs clicks on top-ranked items and retrains on them, starving new items. Fix with exploration/randomization and shadow evaluation.

---

## 7. 📐 The Math (MIT-Level Rigor)

- **Reproducibility Tuple:**
  $$M_k = \text{Train}\big(\text{Code}_{k},\ \text{Data}_{k},\ \text{Config}_{k}\big) \implies \text{Registry}(M_k) = (\text{weights}_k, \text{lineage}_k, \text{metrics}_k)$$
- **Population Stability Index (PSI) for Drift-Triggered Retraining:**
  $$\text{PSI} = \sum_{i=1}^{B} (q_i - p_i) \ln\left(\frac{q_i}{p_i}\right)$$
- **Latency & Cost Trade-off in Multi-Stage Pipelines:**
  $$\text{Candidate Gen (fast, cheap)} \to \text{Filter} \to \text{Ranker (accurate, costly)} \to \text{Re-rank}$$

---

## 8. 🗣️ Explain It Back

1. **Kid version (5 sentences max):** Explain **Shadow Deployment** vs **Canary Deployment** using a restaurant kitchen trying out a new chef's recipe.
2. **Interview version:** *"Why is `git commit` insufficient for ML reproducibility, and how do you safely roll out a new model or LLM prompt in production?"*

---

## 9. 🏆 Boss Fight

See [mini-project/README.md](mini-project/README.md) and [tests/test_quest.py](tests/test_quest.py) — simulate registering `v1` and `v2`, running `shadow_route_eval`, gating promotion with `canary_rollout_decision`, and rolling back when canary `p99` or `error_rate` breaches SLOs.

---

## 10. 🔁 Recall Cards

See [cards.csv](cards.csv) (10 Anki-ready Q/A cards).
