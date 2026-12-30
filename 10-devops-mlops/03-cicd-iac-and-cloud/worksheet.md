# 02 - CI/CD, IaC & Cloud: Worksheet

Setup: Python 3.12+ (no external packages required). Reference code: [solutions_code.py](solutions_code.py). Attempt every section before opening [solutions.md](solutions.md).

## Part A: Concepts
1. Why should CI run **mock-LLM** unit tests and deterministic evals on every PR instead of hitting live paid LLM APIs?
2. Why is **OIDC federation** safer than storing a static `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` in GitHub Secrets?
3. Why should `terraform.tfstate` **never** be committed to Git?
4. When would you choose **Cloud Run / App Runner** over **EKS / GKE** for an AI API?
5. Why should production deployments use immutable `git-<sha>` tags instead of `:latest`?

## Part B: Coding & Policy Checks
1. Implement `validate_ci_pipeline(stages)` verifying that `lint`, `test`, `eval_gate`, and `security_scan` all run before `deploy`.
2. Implement `check_iac_rules(resources)` that flags unencrypted storage buckets or security groups allowing `0.0.0.0/0` on ports `22`, `5432`, or `6379`.

## Part C: Debug these
1. A teammate commits `terraform.tfstate` to GitHub after provisioning RDS Postgres. What is the immediate risk and remediation?
2. A canary deploy pushes `:latest` to prod, breaks JSON parsing, and `kubectl rollout undo` pulls `:latest` again—still broken! Why?
3. Your CI bill spikes by `$800` in a week because every PR commit triggers a full `100`-item GPT-4o eval. How do you fix this?

## Part D: Design
Design a GitHub Actions + Terraform deployment pipeline for a FastAPI RAG service on AWS/GCP (API + Postgres/pgvector + S3 + Redis) with zero static credentials, eval gates, and canary rollback.

## Part E: Quick quiz
1. GitHub Actions permission needed for OIDC cloud auth?
2. Two tools for scanning container images and leaked Git secrets?
3. Managed K8s service on GCP?
4. What does `Checkov` or `OPA Conftest` scan?
5. Best compute pricing model for fault-tolerant batch embedding jobs?
