"""The same pipeline expressed with Prefect, for comparison (not executed in tests).

pip install prefect && python prefect_version.py
"""
from __future__ import annotations

from datetime import timedelta

from prefect import flow, task
from prefect.tasks import task_input_hash

import pipeline as p


@task(cache_key_fn=task_input_hash, cache_expiration=timedelta(days=7))
def extract(day: str) -> list[dict]:
    dag = p.build_dag(p.StateStore(":memory:"))
    return dag.tasks["extract"].fn(day)


@task
def clean(rows: list[dict]) -> list[dict]:
    seen, out = set(), []
    for r in rows:
        if r["id"] not in seen and r["rating"] is not None:
            seen.add(r["id"])
            out.append({**r, "text": " ".join(r["text"].split()).lower()})
    return out


@task(retries=3, retry_delay_seconds=[1, 5, 30])
def sentiment(rows: list[dict]) -> list[dict]:
    out = []
    for r in rows:
        toks = set(r["text"].split())
        score = len(toks & p.POSITIVE) - len(toks & p.NEGATIVE)
        out.append({"id": r["id"], "sentiment": "pos" if score > 0 else "neg" if score < 0 else "neu"})
    return out


@flow(log_prints=True)
def reviews(day: str = "2025-03-14") -> dict:
    rows = clean(extract(day))
    s = sentiment(rows)
    counts: dict[str, int] = {}
    for x in s:
        counts[x["sentiment"]] = counts.get(x["sentiment"], 0) + 1
    print(counts)
    return counts


if __name__ == "__main__":
    reviews()
