from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class EvalCase:
    case_id: str
    input_text: str
    expected_label: str


@dataclass(frozen=True)
class EvalReport:
    total: int
    passed: int
    pass_rate: float
    failures: tuple[str, ...]

    def meets_threshold(self, min_pass_rate: float) -> bool:
        return self.pass_rate >= min_pass_rate


def run_eval(
    cases: list[EvalCase],
    predict_fn: Callable[[str], str],
) -> EvalReport:
    if not cases:
        return EvalReport(total=0, passed=0, pass_rate=0.0, failures=())

    passed = 0
    failures: list[str] = []
    for case in cases:
        got = predict_fn(case.input_text)
        if got == case.expected_label:
            passed += 1
        else:
            failures.append(f"{case.case_id}: expected {case.expected_label!r}, got {got!r}")

    return EvalReport(
        total=len(cases),
        passed=passed,
        pass_rate=passed / len(cases),
        failures=tuple(failures),
    )
