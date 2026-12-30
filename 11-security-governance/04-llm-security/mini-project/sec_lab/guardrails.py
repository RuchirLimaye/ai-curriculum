from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass, field
from typing import Sequence
from urllib.parse import urlparse

_API_KEY_RE = re.compile(r"\b(?:sk|pk|rk)-[A-Za-z0-9_-]{8,}\b")
_BEARER_RE = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._-]{8,}\b")
_EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
_MD_IMAGE_RE = re.compile(r"!\[([^\]]*)\]\((https?://[^)]+)\)")


def redact_for_logs(text: str) -> str:
    text = _API_KEY_RE.sub("[REDACTED_KEY]", text)
    text = _BEARER_RE.sub("Bearer [REDACTED_TOKEN]", text)
    text = _EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    return text


def validate_fetch_url(url: str, *, allowed_domains: Sequence[str] | None = None) -> tuple[bool, str]:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        return False, "blocked: only https:// URLs with hostname are allowed"
    host = parsed.hostname.lower()
    if host in ("localhost", "localhost.localdomain"):
        return False, "blocked: localhost is forbidden"
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast or ip.is_reserved:
            return False, f"blocked: non-public IP {host}"
    except ValueError:
        pass
    if allowed_domains is not None and not any(
        host == d.lower() or host.endswith("." + d.lower()) for d in allowed_domains
    ):
        return False, f"blocked: domain '{host}' not in allowlist"
    return True, "ok"


def sanitize_markdown_images(markdown_text: str) -> str:
    """Strip external markdown image beacons that could silently exfiltrate query params."""
    return _MD_IMAGE_RE.sub(r"[removed-external-image: \1]", markdown_text)


@dataclass(frozen=True)
class DocumentRecord:
    doc_id: str
    tenant_id: str
    acl_roles: tuple[str, ...]
    content: str


@dataclass
class SecurityGateway:
    audit_log: list[dict[str, str]] = field(default_factory=list)

    def retrieve_authorized(
        self,
        docs: Sequence[DocumentRecord],
        *,
        caller_tenant_id: str,
        caller_role: str,
    ) -> list[DocumentRecord]:
        authorized = [
            d
            for d in docs
            if d.tenant_id == caller_tenant_id and caller_role in d.acl_roles
        ]
        self.audit_log.append(
            {
                "action": "retrieve",
                "tenant_id": caller_tenant_id,
                "role": caller_role,
                "returned_count": str(len(authorized)),
            }
        )
        return authorized

    def log_message(self, actor: str, message: str) -> None:
        self.audit_log.append(
            {
                "action": "log",
                "actor": actor,
                "message": redact_for_logs(message),
            }
        )
