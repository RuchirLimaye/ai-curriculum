# 02 - CI/CD, IaC & Cloud: Solutions

Runnable reference solutions for Part B are in [solutions_code.py](solutions_code.py) (`python3 solutions_code.py`).

## Part A: Concepts
1. **Mock-first CI:** Fast, deterministic, zero token cost, and doesn't flake on upstream rate limits or network blips.
2. **OIDC vs static keys:** OIDC issues short-lived, scope-bound tokens per workflow run with no long-lived secret to leak or rotate.
3. **Terraform state:** `.tfstate` stores plaintext outputs/attributes (often DB passwords, keys, internal IPs). Store it in encrypted remote state with locking.
4. **Serverless vs K8s:** Choose Cloud Run / App Runner for simple stateless CPU APIs (calling hosted LLMs/managed DBs) with low ops overhead.
5. **Immutable tags:** `:latest` is mutable—rollbacks can't tell which commit was running. Git SHA tags guarantee reproducibility.

## Part B: Coding & Policy Checks
See [solutions_code.py](solutions_code.py).

## Part C: Debug these
1. **Committed `.tfstate`:** DB credentials/secrets may be exposed in Git history. Rotate exposed credentials immediately, move state to encrypted remote backend, and purge/rewrite history if needed.
2. **Broken `:latest` rollback:** Because `:latest` was overwritten, rolling back re-pulled the broken image. Use `app:sha-<commit>`.
3. **$800 CI eval bill:** Run deterministic/mock evals on every PR; gate live LLM-as-judge evals to `main` merges or nightly/release tags.

## Part D: Design
- **CI:** `ruff`/`mypy` -> `pytest` (mock LLM) -> deterministic eval gate -> `docker build` (`sha-$GITHUB_SHA`) -> `Trivy` + `gitleaks` -> OIDC push to ECR/GAR -> staging smoke -> canary prod deploy.
- **IaC:** Terraform modules for VPC (private subnets for RDS/Redis), S3/GCS (encrypted, public access blocked), and EKS/Cloud Run.

## Part E: Quick quiz
1. `id-token: write`.
2. `Trivy` and `gitleaks`.
3. `GKE` (Google Kubernetes Engine).
4. Infrastructure as Code (Terraform/K8s manifests) for security/compliance policy violations.
5. Spot / preemptible instances.
