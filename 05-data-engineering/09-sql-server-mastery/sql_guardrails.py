"""Read-only SQL allow-list validator for Arcade A8 (Ask My Database)."""

from __future__ import annotations

import re

FORBIDDEN_KEYWORDS = frozenset(
    {
        "INSERT",
        "UPDATE",
        "DELETE",
        "MERGE",
        "DROP",
        "ALTER",
        "CREATE",
        "TRUNCATE",
        "EXEC",
        "EXECUTE",
        "GRANT",
        "REVOKE",
        "DENY",
        "BACKUP",
        "RESTORE",
        "SHUTDOWN",
        "DBCC",
        "OPENROWSET",
        "OPENDATASOURCE",
        "BULK",
        "INTO",
        "XP_CMDSHELL",
    }
)

_STRING_LITERAL_RE = re.compile(r"'(?:''|[^'])*'")
_WORD_RE = re.compile(r"\b[A-Z_][A-Z0-9_]*\b", re.IGNORECASE)


class SQLGuardrailError(ValueError):
    """Raised when a generated SQL query violates read-only guardrails."""


def _strip_string_literals(sql: str) -> str:
    """Replace single-quoted string literals with placeholders before scanning."""
    return _STRING_LITERAL_RE.sub("''", sql)


def validate_readonly_sql(sql: str) -> str:
    """Validate that `sql` is a single read-only SELECT or WITH...SELECT query.

    Returns the normalized SQL string (without trailing semicolon) if valid,
    or raises `SQLGuardrailError`.
    """
    if not isinstance(sql, str) or not sql.strip():
        raise SQLGuardrailError("Query must be a non-empty string.")

    cleaned = sql.strip()
    if cleaned.endswith(";"):
        cleaned = cleaned[:-1].rstrip()

    if not cleaned:
        raise SQLGuardrailError("Query must not be empty.")

    unquoted = _strip_string_literals(cleaned)

    if "--" in unquoted or "/*" in unquoted or "*/" in unquoted:
        raise SQLGuardrailError("SQL comments are not allowed in generated queries.")

    if ";" in unquoted:
        raise SQLGuardrailError("Stacked SQL statements are not allowed.")

    words = [w.upper() for w in _WORD_RE.findall(unquoted)]
    if not words:
        raise SQLGuardrailError("Query contains no SQL keywords.")

    if words[0] not in {"SELECT", "WITH"}:
        raise SQLGuardrailError(
            f"Only SELECT or WITH...SELECT queries are allowed, got '{words[0]}'."
        )

    if words[0] == "WITH" and "SELECT" not in words[1:]:
        raise SQLGuardrailError("CTE queries must contain a SELECT statement.")

    for word in words:
        if word in FORBIDDEN_KEYWORDS:
            raise SQLGuardrailError(f"Forbidden SQL keyword detected: '{word}'.")

    return cleaned
