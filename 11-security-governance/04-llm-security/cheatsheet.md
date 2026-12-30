# 01 - LLM Security & Responsible AI: Cheatsheet

## Non-negotiable trust boundaries
1. **Identity & ACLs** come from verified server auth tokens—never from LLM output or untrusted body fields.
2. **Pre-filter retrieval** by `tenant_id` before `top_k`.
3. **Isolate untrusted text** in `user` messages with escaped delimiters.
4. **Tools:** Strict allowlist + schema validation + role auth + human approval for writes + **SSRF block** on private/loopback/metadata IPs.
5. **Logs:** Redact `sk-...`, `Bearer ...`, emails, phones, and cards *before* writing.
6. **Weights & deps:** Prefer `.safetensors` over `.pkl`; run `gitleaks`, `pip-audit`, and `Trivy`.
