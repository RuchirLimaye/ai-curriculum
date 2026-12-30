"""Runnable reference solutions for 08-security-governance / 01-llm-security-and-responsible-ai worksheet."""
from __future__ import annotations

import ipaddress
import re
from urllib.parse import urlparse


def is_safe_public_https_url(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        return False
    host = parsed.hostname.lower()
    if host in ("localhost", "localhost.localdomain"):
        return False
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved:
            return False
    except ValueError:
        pass  # domain name (production should also resolve DNS and re-check resolved IPs)
    return True


def filter_authorized_docs(docs: list[dict], caller_tenant_id: str) -> list[dict]:
    return [d for d in docs if d.get("tenant_id") == caller_tenant_id]


def redact_for_audit_log(text: str) -> str:
    text = re.sub(r"\b(?:sk|pk|rk)-[A-Za-z0-9_-]{8,}\b", "[REDACTED_KEY]", text)
    text = re.sub(r"(?i)\bBearer\s+[A-Za-z0-9._-]{8,}\b", "Bearer [REDACTED]", text)
    text = re.sub(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b", "[REDACTED_EMAIL]", text)
    return text


if __name__ == "__main__":
    assert is_safe_public_https_url("https://docs.python.org/3/")
    assert not is_safe_public_https_url("http://169.254.169.254/latest/meta-data/")
    assert not is_safe_public_https_url("https://127.0.0.1:8000/admin")
    assert not is_safe_public_https_url("file:///etc/passwd")

    docs = [{"id": "1", "tenant_id": "acme"}, {"id": "2", "tenant_id": "victim"}]
    assert filter_authorized_docs(docs, "acme") == [{"id": "1", "tenant_id": "acme"}]

    cleaned = redact_for_audit_log("Bearer eyJhbGciOiJIUzI1NiJ9 email a@b.com key sk-1234567890")
    assert "eyJhbGciOiJIUzI1NiJ9" not in cleaned and "a@b.com" not in cleaned and "sk-1234567890" not in cleaned
    print("01-llm-security-and-responsible-ai solutions_code.py: all assertions passed.")
