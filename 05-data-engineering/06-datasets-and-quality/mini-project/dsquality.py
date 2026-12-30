"""dsquality: validate/version datasets, exact + near dedupe, leak-free grouped splits, drift, dataset card."""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field, ValidationError


class Example(BaseModel):
    id: str = Field(min_length=1)
    text: str = Field(min_length=1, max_length=20_000)
    label: str = Field(min_length=1)
    group: str = Field(min_length=1)
    split: Literal["train", "validation", "test"] | None = None
    synthetic: bool = False
    source: str = "unknown"


class EvalItem(BaseModel):
    id: str = Field(min_length=1)
    question: str = Field(min_length=1)
    reference_answer: str = Field(min_length=1)
    relevant_doc_ids: list[str] = Field(min_length=1)
    country: str
    language: str
    category: str
    difficulty: Literal["easy", "medium", "hard", "adversarial"]
    unanswerable: bool
    source: str


@dataclass
class ValidationReport:
    valid: list[dict]
    errors: list[dict]


def validate_jsonl(path: str | Path, model: type[BaseModel] = Example) -> ValidationReport:
    valid, errors = [], []
    with open(path, encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                obj = model.model_validate_json(line)
                valid.append(obj.model_dump())
            except (ValidationError, ValueError, json.JSONDecodeError) as e:
                errors.append({"line": lineno, "error": str(e)})
    counts = Counter(r["id"] for r in valid)
    dup = {i for i, n in counts.items() if n > 1}
    for r in valid:
        if r["id"] in dup:
            errors.append({"line": None, "id": r["id"], "error": "duplicate id"})
    return ValidationReport([r for r in valid if r["id"] not in dup], errors)


def normalise_text(text: str) -> str:
    return re.sub(r"[^\w\s]", "", re.sub(r"\s+", " ", text.lower())).strip()


def exact_dedup(rows: list[dict], *, text_key: str = "text", label_key: str = "label") -> tuple[list[dict], list[dict]]:
    seen: dict[str, dict] = {}
    dupes, kept = [], []
    for r in rows:
        fp = hashlib.sha256(normalise_text(r[text_key]).encode()).hexdigest()
        if fp not in seen:
            seen[fp] = r
            kept.append(r)
        else:
            prev = seen[fp]
            dupes.append({"kept_id": prev.get("id"), "duplicate_id": r.get("id"),
                          "conflict": prev.get(label_key) != r.get(label_key), "fingerprint": fp})
    return kept, dupes


def shingles(text: str, n: int = 5) -> set[tuple[str, ...]]:
    words = normalise_text(text).split()
    if len(words) < n:
        return {tuple(words)} if words else set()
    return {tuple(words[i:i + n]) for i in range(len(words) - n + 1)}


def jaccard(a: str, b: str, n: int = 5) -> float:
    x, y = shingles(a, n), shingles(b, n)
    return len(x & y) / len(x | y) if x | y else 1.0


def near_duplicate_pairs(rows: list[dict], threshold: float = 0.8, n: int = 5,
                         text_key: str = "text") -> list[dict]:
    out = []
    for i, a in enumerate(rows):
        for b in rows[i + 1:]:
            if normalise_text(a[text_key]) == normalise_text(b[text_key]):
                continue
            s = jaccard(a[text_key], b[text_key], n)
            if s >= threshold:
                out.append({"id_a": a.get("id"), "id_b": b.get("id"), "jaccard": round(s, 4),
                            "same_group": a.get("group") == b.get("group")})
    return out


def split_for_group(group: str, salt: str = "v1", train_pct: int = 80, val_pct: int = 10) -> str:
    if train_pct < 1 or val_pct < 0 or train_pct + val_pct >= 100:
        raise ValueError("need 0 < train_pct and train_pct + val_pct < 100")
    bucket = int(hashlib.sha256(f"{salt}:{group}".encode()).hexdigest()[:8], 16) % 100
    return "train" if bucket < train_pct else "validation" if bucket < train_pct + val_pct else "test"


def assign_group_splits(rows: list[dict], *, group_key: str = "group", salt: str = "v1") -> list[dict]:
    return [{**r, "split": split_for_group(str(r[group_key]), salt)} for r in rows]


def validate_split_isolation(rows: list[dict], group_key: str = "group") -> list[dict]:
    groups: dict[str, set[str]] = defaultdict(set)
    for r in rows:
        if r.get("split"):
            groups[str(r[group_key])].add(r["split"])
    return [{"group": g, "splits": sorted(s)} for g, s in groups.items() if len(s) > 1]


def quality_report(rows: list[dict], label_key: str = "label", group_key: str = "group") -> dict:
    labels = Counter(r[label_key] for r in rows)
    groups = Counter(r[group_key] for r in rows)
    texts = [r.get("text", "") for r in rows]
    lengths = sorted(map(len, texts))
    return {
        "rows": len(rows), "labels": dict(sorted(labels.items())), "groups": len(groups),
        "null_or_empty_text": sum(not t.strip() for t in texts),
        "length_chars": {"min": min(lengths, default=0), "median": lengths[len(lengths) // 2] if lengths else 0,
                         "max": max(lengths, default=0)},
        "duplicate_ids": len(rows) - len({r.get("id") for r in rows}),
        "synthetic_rows": sum(bool(r.get("synthetic")) for r in rows),
        "split_counts": dict(sorted(Counter(r.get("split", "unsplit") for r in rows).items())),
    }


def label_distribution_by_slice(rows: list[dict], slice_key: str, label_key: str = "label") -> dict[str, dict[str, int]]:
    out: dict[str, Counter] = defaultdict(Counter)
    for r in rows:
        out[str(r.get(slice_key, "<missing>"))][str(r[label_key])] += 1
    return {k: dict(v) for k, v in sorted(out.items())}


def psi(expected: dict[str, float], actual: dict[str, float], epsilon: float = 1e-4) -> float:
    keys = set(expected) | set(actual)
    se, sa = sum(expected.values()), sum(actual.values())
    return sum((max(actual.get(k, 0) / sa, epsilon) - max(expected.get(k, 0) / se, epsilon))
               * math.log(max(actual.get(k, 0) / sa, epsilon) / max(expected.get(k, 0) / se, epsilon)) for k in keys)


def random_split(rows: list[dict], test_pct: float = 0.2, seed: int = 0) -> list[dict]:
    import random
    rng = random.Random(seed)
    indices = list(range(len(rows)))
    rng.shuffle(indices)
    test = set(indices[:int(len(rows) * test_pct)])
    return [{**r, "split": "test" if i in test else "train"} for i, r in enumerate(rows)]


def main(argv: list[str] | None = None) -> int:
    import argparse
    p = argparse.ArgumentParser(prog="dsquality")
    sub = p.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate"); v.add_argument("path"); v.add_argument("--errors", default="rejects.jsonl")
    sub.add_parser("demo")
    a = p.parse_args(argv)
    if a.cmd == "validate":
        r = validate_jsonl(a.path)
        Path(a.errors).write_text("\n".join(json.dumps(e) for e in r.errors) + ("\n" if r.errors else ""))
        print(f"valid={len(r.valid)} rejected={len(r.errors)} errors={a.errors}")
        return 0 if not r.errors else 1
    if a.cmd == "demo":
        from pipeline import run_pipeline
        base = Path(__file__).parent
        print(json.dumps(run_pipeline(base / "raw.jsonl", base / "processed", base / "eval_v1.csv"), indent=2))
        return 0
    return 2
