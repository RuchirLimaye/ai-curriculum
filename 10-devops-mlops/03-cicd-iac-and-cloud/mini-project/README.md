# CI/CD & IaC Policy Validator Mini-Project

**Module:** 07-devops-mlops / 02 CI/CD, IaC & Cloud | **Needs:** Python 3.12+ (zero external packages required; optional `pytest` in `requirements.txt`)

## Goal
Verify AI CI/CD pipelines and IaC configs offline before pushing: check that lint, mock-LLM unit tests, eval gates, Trivy/gitleaks scans, OIDC auth, and immutable image tags are present, and catch insecure IaC rules (unencrypted buckets, `0.0.0.0/0` DB/SSH ingress).

## Files
| File | Purpose |
|---|---|
| `ci.example.yml` | Sample GitHub Actions workflow with OIDC, eval gate, and Trivy scan |
| `cicd_lab/validator.py` | `validate_workflow_text`, `check_iac_policy` |
| `cicd_lab/__main__.py` | Runnable CLI demo (`python3 -m cicd_lab demo`) |
| `tests/test_cicd.py` | 4 unit tests (valid workflow, missing eval/Trivy/static-key checks, IaC violations) |

## Run
```bash
cd 07-devops-mlops/02-cicd-iac-cloud/mini-project
python3 -m cicd_lab demo
python3 -m unittest discover -s tests -v
```
