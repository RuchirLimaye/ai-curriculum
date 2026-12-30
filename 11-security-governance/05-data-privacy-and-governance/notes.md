# 05 - Data Privacy & Governance — Notes

## 1. Problem Statement
Protect PII, enforce data retention policies, and maintain tamper-evident audit logs.

## 2. Prerequisites
[05-data-engineering/05-document-processing](../../05-data-engineering/05-document-processing/notes.md)

## 3. Intuitive Explanation
Redact PII (emails, phones, SSNs) before sending text to external LLM APIs or storing logs. Enforce retention TTLs and log every data access.

## 4. Formal Definition
- **Data minimization:** Store and transmit only fields strictly required for the task.

## 5. Mathematical Derivation
Audit log entry: `(timestamp, actor_id, tenant_id, action, resource_id, outcome)`.

### Detailed Mechanics
1. **Privacy by Design:** Redact PII before persistence/LLM calls, enforce TTLs, and log every access to an append-only audit trail.

## 6. Worked Examples
Redacting `alice@example.com` -> `[EMAIL_REDACTED]` before logging.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
PII redaction pipelines, GDPR right-to-erasure, compliance audit trails.

## 9. Limitations & Failure Modes
Regex-only PII detection misses unstructured names/addresses; combine with NER where required.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
NIST Privacy Framework; GDPR Articles 5 & 17.
