"""Configuration loading and result rendering."""

from __future__ import annotations

import json
import tomllib
from pathlib import Path
from typing import Any

from .models import CheckResult, Settings


def load_settings(path: str | Path) -> Settings:
    """Read a TOML file and validate it. Raises OSError, tomllib.TOMLDecodeError or ValidationError."""
    with open(path, "rb") as f:
        raw: dict[str, Any] = tomllib.load(f)
    return Settings.model_validate(raw)


def summarize(results: list[CheckResult]) -> dict[str, Any]:
    latencies = sorted(r.latency_ms for r in results)
    total = len(results)
    p95 = latencies[min(total - 1, int(0.95 * total))] if total else 0.0
    return {
        "total": total,
        "ok": sum(r.ok for r in results),
        "failed": sum(not r.ok for r in results),
        "p95_latency_ms": p95,
    }


def render_table(results: list[CheckResult]) -> str:
    width = max((len(r.name) for r in results), default=4)
    lines = [f"{'NAME':<{width}}  STATUS  CODE  MS      TRIES  DETAIL"]
    for r in results:
        status = "OK" if r.ok else "FAIL"
        code = str(r.status_code) if r.status_code is not None else "-"
        lines.append(
            f"{r.name:<{width}}  {status:<6}  {code:<4}  {r.latency_ms:<6.1f}  {r.attempts:<5}  {r.error or ''}"
        )
    s = summarize(results)
    lines.append(f"\n{s['ok']}/{s['total']} healthy, p95 latency {s['p95_latency_ms']:.1f} ms")
    return "\n".join(lines)


def render_json(results: list[CheckResult]) -> str:
    payload = {"summary": summarize(results), "results": [r.model_dump() for r in results]}
    return json.dumps(payload, indent=2)
