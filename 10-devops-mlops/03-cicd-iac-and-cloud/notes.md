# 02 - CI/CD, IaC & Cloud: Notes

> **Prerequisites:** [01-docker](../02-docker/notes.md), [01-foundations/04-git-github](../../01-foundations/03-git-shell-and-tooling/git-github/notes.md).  
> **Companion assets:** [Cheatsheet](cheatsheet.md) · [Worksheet](worksheet.md) · [Solutions](solutions.md) · [Mini-project](mini-project/README.md)  
> **Leads to:** [P08 - Kubernetes Deployment](../../12-projects/P08-kubernetes-deployment/README.md), [P09 - MLOps & Observability](../../12-projects/P09-mlops-observability/README.md)

## Contents
1. CI/CD pipeline for AI systems
2. GitHub Actions, OIDC & secret hygiene
3. AI-specific CI gates (evals, scans, reproducible builds)
4. Infrastructure as Code (Terraform / OpenTofu, state, policy-as-code)
5. Cloud services mapping (AWS / GCP / Azure)
6. Serverless vs. containers vs. Kubernetes
7. FinOps & cloud security basics

---

## 1. CI/CD pipeline for AI systems [Must]

```mermaid
flowchart LR
    PR[Pull Request] --> L[Lint + Typecheck]
    L --> T[Unit + Mock-LLM Tests]
    T --> E[Eval Regression Gate<br/>golden set]
    E --> B[Build Docker Image<br/>git SHA tag]
    B --> S[Scan: Trivy + Gitleaks]
    S --> P[Push to Registry]
    P --> STG[Deploy Staging + Smoke]
    STG --> PRD[Canary Prod + Auto-Rollback]
```

- **Tagging:** Never deploy `:latest` in production; tag images with immutable `git-<sha>` (and semver for releases) so rollbacks are deterministic.
- **Release strategies:** **Canary** (route 5–10% traffic first, watch error/latency/eval metrics), **Blue-Green** (instant DNS/LB swap), and **Feature Flags** for prompt/model rollouts.

---

## 2. GitHub Actions, OIDC & secret hygiene [Must]
- **OIDC federation:** Configure GitHub Actions `id-token: write` to exchange a short-lived OIDC JWT for temporary AWS/GCP/Azure credentials—eliminating long-lived static cloud access keys in repo secrets.
- **Least privilege:** Give CI roles permissions only to push to ECR/GHCR/GAR and deploy to the target environment—never `AdministratorAccess`.
- **Environments:** Gate `production` deployments behind manual approval + protected branches.

---

## 3. AI-specific CI gates [Must]
- **Mock-first unit tests:** Fast, zero-cost tests on every PR using `MockTransport` / `fakeredis` / `sqlite`.
- **Golden eval gate:** Run deterministic retrieval/schema/citation checks on every prompt or RAG PR; fail the build if `pass_rate` or `Recall@k` drops below threshold.
- **Security scans:** `gitleaks` (leaked API keys), `pip-audit` (vulnerable Python packages), and `Trivy` (OS/container CVEs, failing on `CRITICAL`/`HIGH`).

---

## 4. Infrastructure as Code (IaC) [Should]
- **Terraform / OpenTofu:** Declarative cloud infra (`VPC`, `EKS/GKE/AKS`, `S3/GCS`, `RDS`, `IAM`).
- **Remote state + locking:** Store `.tfstate` in an encrypted remote backend (S3 + locking / GCS) — never commit `terraform.tfstate` (it can contain secrets!).
- **Drift & policy-as-code:** Run `terraform plan` in PRs; scan HCL with **Checkov** / **OPA Conftest** to block public S3 buckets, unencrypted DBs, or `0.0.0.0/0` SSH/DB security groups.

---

## 5. Cloud services mapping [Must]

| Need | AWS | GCP | Azure |
|---|---|---|---|
| GPU VMs | EC2 (`g5`/`p4`/`p5`) | Compute Engine | NC/ND VMs |
| Managed K8s | EKS | GKE | AKS |
| Serverless containers | Fargate / App Runner | Cloud Run | Container Apps |
| Object storage | S3 | GCS | Blob Storage |
| Managed Postgres | RDS / Aurora | Cloud SQL / AlloyDB | Azure Postgres |
| Managed LLMs | Bedrock | Vertex AI | Azure OpenAI |
| Secrets | Secrets Manager | Secret Manager | Key Vault |
| Registry | ECR | Artifact Registry | ACR |

---

## 6. Serverless vs. containers vs. Kubernetes
- **Cloud Run / App Runner / Container Apps:** Best for CPU APIs and spiky traffic with zero cluster ops.
- **Managed LLM APIs (Bedrock/Vertex/Azure):** Fastest path when you don't want to manage GPU pools.
- **Kubernetes (EKS/GKE/AKS):** Worth the ops cost once you run multiple microservices, custom GPU workloads (`vLLM`/vision), and queues together.

---

## 7. FinOps & cloud security basics
- Set **billing budgets & alerts** at 50%/80%/100% of monthly spend.
- Use **spot / preemptible GPUs** for batch ingestion and offline evals (never for single-replica prod without fallback).
- Keep databases and vector stores in **private subnets** with **VPC endpoints**, never exposed to `0.0.0.0/0`.

---

## Checklist
- [ ] Write a CI workflow with lint, tests, eval gate, image build, and Trivy/gitleaks scan
- [ ] Replace static cloud keys with OIDC federation
- [ ] Scan IaC configs for public buckets, `0.0.0.0/0` DB/SSH rules, and unencrypted storage
- [ ] Set up cloud billing alerts and cost-allocation tags
