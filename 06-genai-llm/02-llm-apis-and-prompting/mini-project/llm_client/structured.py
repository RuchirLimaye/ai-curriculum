from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, Sequence

from .client import LLMClient
from .models import LLMRequest, LLMResponse, Message, ValidationError

_CODE_FENCE_RE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL | re.IGNORECASE)


@dataclass(frozen=True)
class SchemaField:
    name: str
    expected_type: type
    required: bool = True
    choices: tuple[Any, ...] | None = None
    min_value: float | None = None
    max_value: float | None = None


def parse_json_payload(raw_text: str) -> dict[str, Any]:
    """Parse raw JSON or JSON wrapped in markdown code fences."""
    stripped = raw_text.strip()
    fence_match = _CODE_FENCE_RE.search(stripped)
    candidate = fence_match.group(1) if fence_match else stripped
    try:
        parsed = json.loads(candidate)
    except json.JSONDecodeError as exc:
        raise ValidationError(f"Invalid JSON: {exc.msg}") from exc
    if not isinstance(parsed, dict):
        raise ValidationError("Expected a JSON object at top level")
    return parsed


def validate_against_schema(
    payload: dict[str, Any],
    schema: Sequence[SchemaField],
) -> dict[str, Any]:
    errors: list[str] = []
    for field in schema:
        if field.name not in payload:
            if field.required:
                errors.append(f"Missing required field '{field.name}'")
            continue
        val = payload[field.name]
        # bool is a subclass of int in Python; reject bool when int/float is expected
        if field.expected_type in (int, float) and isinstance(val, bool):
            errors.append(f"Field '{field.name}' must be {field.expected_type.__name__}, got bool")
            continue
        if field.expected_type is float and isinstance(val, int):
            val = float(val)
            payload[field.name] = val
        elif not isinstance(val, field.expected_type):
            errors.append(
                f"Field '{field.name}' must be {field.expected_type.__name__}, got {type(val).__name__}"
            )
            continue
        if field.choices is not None and val not in field.choices:
            errors.append(f"Field '{field.name}'={val!r} not in allowed choices {field.choices!r}")
        if field.min_value is not None and val < field.min_value:
            errors.append(f"Field '{field.name}'={val} < min {field.min_value}")
        if field.max_value is not None and val > field.max_value:
            errors.append(f"Field '{field.name}'={val} > max {field.max_value}")

    if errors:
        raise ValidationError("; ".join(errors))
    return payload


def extract_structured(
    client: LLMClient,
    request: LLMRequest,
    schema: Sequence[SchemaField],
    *,
    max_repairs: int = 1,
) -> tuple[dict[str, Any], LLMResponse]:
    """Call LLM and validate JSON against schema, using a bounded repair loop on failure."""
    messages = list(request.messages)
    last_response: LLMResponse | None = None

    for repair_idx in range(max_repairs + 1):
        req = LLMRequest(
            messages=tuple(messages),
            model=request.model,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            timeout_s=request.timeout_s,
            prompt_version=request.prompt_version,
            trace_id=request.trace_id,
        )
        last_response = client.complete(req)
        try:
            parsed = parse_json_payload(last_response.content)
            validated = validate_against_schema(parsed, schema)
            return validated, last_response
        except ValidationError as exc:
            if repair_idx >= max_repairs:
                raise
            messages.append(Message(role="assistant", content=last_response.content))
            messages.append(
                Message(
                    role="user",
                    content=(
                        f"Your previous output failed validation: {exc}. "
                        "Return ONLY valid JSON matching the schema."
                    ),
                )
            )

    assert last_response is not None
    raise ValidationError("Exhausted repair attempts")
