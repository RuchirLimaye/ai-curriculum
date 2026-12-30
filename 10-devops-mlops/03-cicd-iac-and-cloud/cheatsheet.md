# 02 - CI/CD, IaC & Cloud: Cheatsheet

## CI stages for AI apps
`lint/typecheck -> unit tests (mock LLM) -> golden eval gate -> docker build (git SHA tag) -> Trivy + gitleaks -> push -> staging smoke -> canary prod`

## Security & IaC invariants
- Use **OIDC** (`id-token: write`) instead of static AWS/GCP/Azure keys in GitHub Secrets.
- Never deploy `:latest`; always tag with immutable git SHA.
- Never commit `terraform.tfstate` or `.env`.
- Block `0.0.0.0/0` ingress on SSH (`22`) and DB ports (`5432`, `6379`) via Checkov/OPA.

## Cloud quick map
- **K8s:** EKS (AWS) / GKE (GCP) / AKS (Azure)
- **Serverless containers:** App Runner / Cloud Run / Container Apps
- **Object storage:** S3 / GCS / Blob
- **Managed LLMs:** Bedrock / Vertex AI / Azure OpenAI
