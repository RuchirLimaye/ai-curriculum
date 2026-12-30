# Defensive AI Security Guardrails Mini-Project

**Module:** 08-security-governance / 01 LLM Security & Responsible AI | **Needs:** Python 3.12+ (zero external packages required; optional `pytest` in `requirements.txt`)

## Goal
Verify defensive AI security boundaries in pure Python:
- Server-enforced retrieval ACLs (cross-tenant access blocked even if requested)
- SSRF URL validation (blocks `file://`, `localhost`, loopback, RFC1918 private IPs, and cloud metadata `169.254.169.254`)
- Tool allowlist & Markdown exfiltration sanitization
- Secret & PII redaction before audit logging

## Files
| File | Purpose |
|---|---|
| `sec_lab/guardrails.py` | `SecurityGateway`: `retrieve_authorized`, `validate_fetch_url`, `sanitize_markdown_links`, `redact_for_logs`, `audit_event` |
| `sec_lab/__main__.py` | Runnable CLI demo (`python3 -m sec_lab demo`) |
| `tests/test_security.py` | 6 defensive tests (cross-tenant block, SSRF block, public HTTPS allow, secret/PII log redaction, markdown exfil strip, audit trail) |

## Run
```bash
cd 08-security-governance/01-llm-security-and-responsible-ai/mini-project
python3 -m sec_lab demo
python3 -m unittest discover -s tests -v
```
