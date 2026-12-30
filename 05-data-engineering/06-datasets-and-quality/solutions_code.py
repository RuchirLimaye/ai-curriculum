"""Reference solutions for worksheet 02-data/06 Parts B and C. Run: python solutions_code.py  (needs pydantic, scikit-learn)"""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
from collections import Counter, defaultdict
from typing import Literal

from pydantic import BaseModel, Field, ValidationError
from sklearn.metrics import cohen_kappa_score

# ---------------- Part B ----------------
# B1 kappa from a 2x2 table
yy, nn, yn, ny = 40, 35, 15, 10
n = yy + nn + yn + ny
p_o = (yy + nn) / n
p_yes_a, p_yes_b = (yy + yn) / n, (yy + ny) / n
p_e = p_yes_a * p_yes_b + (1 - p_yes_a) * (1 - p_yes_b)
kappa = (p_o - p_e) / (1 - p_e)
assert p_o == 0.75 and round(p_e, 3) == 0.5 and round(kappa, 3) == 0.5

# B2 LSH candidate probability
prob = {s: 1 - (1 - s**5) ** 20 for s in (0.8, 0.5, 0.3)}
assert round(prob[0.8], 4) == 0.9996 and round(prob[0.5], 3) == 0.47 and round(prob[0.3], 3) == 0.047

# B3 PSI
ref, cur = [0.70, 0.20, 0.10], [0.50, 0.35, 0.15]
psi = sum((a - e) * math.log(a / e) for a, e in zip(cur, ref))
assert round(psi, 3) == 0.172                     # moderate shift (0.1-0.25)


# B4 shingle Jaccard
def shingle_set(text: str, n: int) -> set[tuple[str, ...]]:
    w = text.lower().split()
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


a3, b3 = shingle_set("the cat sat on the mat", 3), shingle_set("the cat sat on a mat", 3)
assert len(a3 & b3) == 2 and len(a3 | b3) == 6 and round(len(a3 & b3) / len(a3 | b3), 3) == 0.333

# B5 CI for accuracy
p, n_test = 0.82, 400
half = 1.96 * math.sqrt(p * (1 - p) / n_test)
assert round(half, 3) == 0.038                     # 82% +/- 3.8 points -> [78.2%, 85.8%]


# ---------------- Part C ----------------
class Row(BaseModel):
    id: str = Field(min_length=1)
    text: str = Field(min_length=1, max_length=5000)
    label: Literal["positive", "negative", "neutral"]
    group: str = Field(min_length=1)


def validate_jsonl(lines: list[str]) -> tuple[list[Row], list[tuple[int, str]]]:
    rows, errors = [], []
    for i, line in enumerate(lines, 1):
        try:
            rows.append(Row.model_validate_json(line))
        except ValidationError as e:
            errors.append((i, "; ".join(f"{'.'.join(map(str, err['loc']))}: {err['msg']}" for err in e.errors())))
    return rows, errors


raw = [
    json.dumps({"id": "1", "text": "Great product, love it", "label": "positive", "group": "u1"}),
    json.dumps({"id": "2", "text": "great product,  love it", "label": "negative", "group": "u2"}),
    json.dumps({"id": "3", "text": "", "label": "positive", "group": "u3"}),
    json.dumps({"id": "4", "text": "Okay", "label": "meh", "group": "u4"}),
    "{not json",
    json.dumps({"id": "5", "text": "Terrible support", "label": "negative", "group": "u1"}),
]
rows, errors = validate_jsonl(raw)
assert [r.id for r in rows] == ["1", "2", "5"] and [e[0] for e in errors] == [3, 4, 5]
assert "text" in errors[0][1] and "label" in errors[1][1]


# C2 exact duplicates and label conflicts
def norm(t: str) -> str:
    return re.sub(r"\W+", " ", t.lower()).strip()


by_text: dict[str, list[Row]] = defaultdict(list)
for r in rows:
    by_text[hashlib.sha256(norm(r.text).encode()).hexdigest()].append(r)
dups = [g for g in by_text.values() if len(g) > 1]
conflicts = [g for g in dups if len({r.label for r in g}) > 1]
assert len(dups) == 1 and len(conflicts) == 1 and {r.id for r in conflicts[0]} == {"1", "2"}


# C3 MinHash
def minhash(shingles: set, k: int = 256, seed: int = 0) -> list[int]:
    rng = random.Random(seed)
    prime = (1 << 61) - 1
    params = [(rng.randrange(1, prime), rng.randrange(0, prime)) for _ in range(k)]
    hashes = [int(hashlib.md5(" ".join(s).encode()).hexdigest()[:15], 16) for s in shingles]
    return [min((a * h + b) % prime for h in hashes) for a, b in params]


doc1 = " ".join(f"w{i}" for i in range(200))
doc2 = " ".join(f"w{i}" for i in range(40, 240))                     # true Jaccard of 5-grams ~ 0.66
s1, s2 = shingle_set(doc1, 5), shingle_set(doc2, 5)
true_j = len(s1 & s2) / len(s1 | s2)
m1, m2 = minhash(s1), minhash(s2)
est_j = sum(x == y for x, y in zip(m1, m2)) / len(m1)
assert abs(est_j - true_j) < 0.08


# C4 group-aware stratified split by hashing group ids
def split_of(group: str, salt: str = "v1", train: int = 80, val: int = 10) -> str:
    bucket = int(hashlib.sha256(f"{salt}:{group}".encode()).hexdigest()[:8], 16) % 100
    return "train" if bucket < train else "val" if bucket < train + val else "test"


rng = random.Random(1)
data = [(f"g{rng.randrange(300)}", rng.choice(["a", "b"])) for _ in range(3000)]
assign = defaultdict(set)
for g, _ in data:
    assign[g].add(split_of(g))
assert all(len(s) == 1 for s in assign.values())                      # no group in two splits
sizes = Counter(split_of(g) for g, _ in data)
assert 0.7 < sizes["train"] / len(data) < 0.9
# Stratification by label within the hash split is approximate; for exact stratification use
# sklearn.model_selection.StratifiedGroupKFold.


# C5 kappa
a = ["y"] * 40 + ["n"] * 35 + ["y"] * 15 + ["n"] * 10
b = ["y"] * 40 + ["n"] * 35 + ["n"] * 15 + ["y"] * 10


def cohen_kappa(x: list[str], y: list[str]) -> float:
    labels = sorted(set(x) | set(y))
    po = sum(i == j for i, j in zip(x, y)) / len(x)
    cx, cy = Counter(x), Counter(y)
    pe = sum(cx[lab] / len(x) * cy[lab] / len(y) for lab in labels)
    return (po - pe) / (1 - pe)


assert abs(cohen_kappa(a, b) - cohen_kappa_score(a, b)) < 1e-12 and round(cohen_kappa(a, b), 3) == 0.5


# C6 PSI
def psi_counts(expected: dict[str, int], actual: dict[str, int], eps: float = 1e-4) -> float:
    keys = set(expected) | set(actual)
    te, ta = sum(expected.values()), sum(actual.values())
    total = 0.0
    for k in keys:
        e = max(expected.get(k, 0) / te, eps)
        x = max(actual.get(k, 0) / ta, eps)
        total += (x - e) * math.log(x / e)
    return total


assert round(psi_counts({"en": 700, "hi": 200, "other": 100}, {"en": 500, "hi": 350, "other": 150}), 3) == 0.172
assert psi_counts({"en": 50, "hi": 50}, {"en": 50, "hi": 50}) == 0.0


# C7 SFT record check
def check_sft(rec: dict, max_chars: int = 16_000) -> list[str]:
    problems = []
    msgs = rec.get("messages")
    if not isinstance(msgs, list) or not msgs:
        return ["messages missing or empty"]
    roles = [m.get("role") for m in msgs]
    if any(r not in {"system", "user", "assistant"} for r in roles):
        problems.append("unknown role")
    if "system" in roles[1:]:
        problems.append("system message not first")
    body = [r for r in roles if r != "system"]
    if body[:1] != ["user"]:
        problems.append("conversation must start with user")
    if any(x == y for x, y in zip(body, body[1:])):
        problems.append("roles must alternate")
    if body[-1:] != ["assistant"]:
        problems.append("must end with assistant")
    if any(not str(m.get("content", "")).strip() for m in msgs):
        problems.append("empty content")
    if sum(len(str(m.get("content", ""))) for m in msgs) > max_chars:
        problems.append("too long")
    return problems


good = {"messages": [{"role": "system", "content": "Be brief."}, {"role": "user", "content": "Hi"},
                     {"role": "assistant", "content": "Hello!"}]}
bad = {"messages": [{"role": "user", "content": "Hi"}, {"role": "user", "content": " "}]}
assert check_sft(good) == []
assert check_sft(bad) == ["roles must alternate", "must end with assistant", "empty content"]

print(f"kappa={kappa:.3f} LSH probs={ {k: round(v, 3) for k, v in prob.items()} } PSI={psi:.3f} "
      f"MinHash est={est_j:.3f} true={true_j:.3f}")
print("worksheet 02-data/06 reference solutions: all asserts passed")
