"""Data models and validation (pydantic v2)."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator


class Target(BaseModel):
    """One URL to check."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    name: str = Field(min_length=1)
    url: HttpUrl
    expected_status: int = Field(200, ge=100, le=599)
    timeout_s: float = Field(5.0, gt=0, le=60)
    contains: str | None = None  # text that must appear in the response body


class Settings(BaseModel):
    """Whole configuration file."""

    model_config = ConfigDict(extra="forbid")

    concurrency: int = Field(10, ge=1, le=200)
    retries: int = Field(2, ge=0, le=10)
    backoff_s: float = Field(0.2, ge=0)
    targets: list[Target] = Field(min_length=1)

    @field_validator("targets")
    @classmethod
    def names_must_be_unique(cls, targets: list[Target]) -> list[Target]:
        names = [t.name for t in targets]
        duplicates = sorted({n for n in names if names.count(n) > 1})
        if duplicates:
            raise ValueError(f"duplicate target names: {', '.join(duplicates)}")
        return targets


class CheckResult(BaseModel):
    """Outcome of checking one target."""

    name: str
    url: str
    ok: bool
    status_code: int | None
    latency_ms: float
    attempts: int
    error: str | None = None
