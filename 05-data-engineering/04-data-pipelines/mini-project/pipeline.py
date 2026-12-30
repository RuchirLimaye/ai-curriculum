"""Example pipeline on minidag: ingest product reviews -> validate -> clean -> features + sentiment -> report.

python pipeline.py --day 2025-03-14            # first run: every task executes
python pipeline.py --day 2025-03-14            # second run: everything is served from cache
python pipeline.py --day 2025-03-15            # new partition: tasks run again
python pipeline.py --day 2025-03-14 --flaky    # simulated transient API failures -> retries
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

from minidag import DAG, PermanentError, StateStore

POSITIVE = {"great", "good", "love", "excellent", "fast", "happy", "perfect"}
NEGATIVE = {"bad", "slow", "broken", "terrible", "refund", "hate", "late"}


def build_dag(store: StateStore, flaky: bool = False, out_dir: Path = Path("out")) -> DAG:
    dag = DAG("reviews", store=store, max_workers=4)
    state = {"calls": 0}

    @dag.task()
    def extract(day: str) -> list[dict]:
        rng = random.Random(day)                       # deterministic per logical date
        words = sorted(POSITIVE | NEGATIVE | {"product", "delivery", "price", "box", "the", "was", "it"})
        rows = []
        for i in range(200):
            text = " ".join(rng.choice(words) for _ in range(rng.randint(3, 12)))
            rows.append({"id": f"{day}-{i}", "day": day, "rating": rng.choice([1, 2, 3, 4, 5, None]), "text": text})
        rows.append(dict(rows[0]))                     # duplicate delivered twice
        return rows

    @dag.task(deps=["extract"])
    def validate(extract: list[dict]) -> dict:
        if not extract:
            raise PermanentError("no rows extracted")  # retrying will not help
        ids = [r["id"] for r in extract]
        return {"rows": len(extract), "duplicates": len(ids) - len(set(ids)),
                "missing_rating": sum(r["rating"] is None for r in extract)}

    @dag.task(deps=["extract", "validate"])
    def clean(extract: list[dict], validate: dict) -> list[dict]:
        seen, out = set(), []
        for r in extract:
            if r["id"] in seen or r["rating"] is None:
                continue
            seen.add(r["id"])
            out.append({**r, "text": re.sub(r"\s+", " ", r["text"]).strip().lower()})
        dropped = len(extract) - len(out)
        if dropped > validate["duplicates"] + validate["missing_rating"]:   # reconciliation: nothing else may be lost
            raise PermanentError(f"lost {dropped} rows, expected at most duplicates + missing ratings")
        return out

    @dag.task(deps=["clean"])
    def features(clean: list[dict]) -> list[dict]:
        return [{"id": r["id"], "n_words": len(r["text"].split()), "rating": r["rating"]} for r in clean]

    @dag.task(deps=["clean"], retries=3, retry_base_s=0.05)
    def sentiment(clean: list[dict]) -> list[dict]:
        state["calls"] += 1
        if flaky and state["calls"] < 3:
            raise ConnectionError("sentiment API returned 503")   # transient: retried with backoff
        out = []
        for r in clean:
            toks = set(r["text"].split())
            score = len(toks & POSITIVE) - len(toks & NEGATIVE)
            out.append({"id": r["id"], "sentiment": "pos" if score > 0 else "neg" if score < 0 else "neu"})
        return out

    @dag.task(deps=["features", "sentiment"], cache=False)   # side effect: always write the report
    def report(features: list[dict], sentiment: list[dict], day: str) -> str:
        sent = {s["id"]: s["sentiment"] for s in sentiment}
        by = {}
        for f in features:
            by.setdefault(sent[f["id"]], []).append(f["rating"])
        summary = {k: {"n": len(v), "avg_rating": round(sum(v) / len(v), 2)} for k, v in sorted(by.items())}
        out_dir.mkdir(parents=True, exist_ok=True)
        path = out_dir / f"report-{day}.json"
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(summary, indent=2))
        tmp.replace(path)                                      # atomic publish
        return str(path)

    return dag


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--day", default="2025-03-14")
    p.add_argument("--state", default="minidag_state.db")
    p.add_argument("--flaky", action="store_true")
    p.add_argument("--force", action="store_true", help="ignore cache")
    a = p.parse_args(argv)
    dag = build_dag(StateStore(a.state), flaky=a.flaky)
    print("levels:", dag.levels())
    run = dag.run({"day": a.day}, force=a.force)
    print(run.summary())
    if run.ok:
        print(Path(run.results["report"].output).read_text())
    return 0 if run.ok else 1


if __name__ == "__main__":
    sys.exit(main())
