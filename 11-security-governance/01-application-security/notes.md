# 01 - Application Security — Notes

## 1. Problem Statement
Prevent injection, SSRF, path traversal, and unsafe deserialization in AI APIs.

## 2. Prerequisites
[09-apis-backend/01-http-and-rest](../../09-apis-backend/01-http-and-rest/notes.md)

## 3. Intuitive Explanation
Never trust user-supplied URLs, file paths, or filenames. Block private/link-local IP ranges (`169.254.169.254`, `10.0.0.0/8`, `127.0.0.0/8`) before fetching external URLs to stop SSRF.

## 4. Formal Definition
- **SSRF Defense:** Resolve DNS, reject loopback/private/link-local/multicast IPs, disable redirects or re-validate on redirect.

## 5. Mathematical Derivation
Path traversal check: `resolved = (base / user_path).resolve()` must satisfy `resolved.is_relative_to(base.resolve())`.

### Detailed Mechanics
1. **SSRF & DNS Rebinding:** Check resolved IP *and* pin the connection to that validated IP so an attacker cannot swap DNS between check and fetch.

## 6. Worked Examples
`../../etc/passwd` resolves outside `/var/uploads` and is rejected.

## 7. Implementation
See [code/fundamentals.py](code/fundamentals.py), [code/implementation.py](code/implementation.py), and [tests/test_module.py](tests/test_module.py).

## 8. Engineering Applications
URL ingestion endpoints, file upload APIs, tool-calling web fetchers.

## 9. Limitations & Failure Modes
DNS rebinding (TOCTOU) if IP is checked before the HTTP client resolves DNS a second time.

## 10. Assessment Questions
See [worksheet.md](worksheet.md) and [assignments/assignment_01.md](assignments/assignment_01.md).

## 11. Advanced Reading
OWASP Top 10; OWASP SSRF Prevention Cheat Sheet.
